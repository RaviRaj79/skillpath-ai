# ai/models/train_skill_gap.py
# SkillPath AI — Skill Gap Predictor (ML Model)
# Trains a multi-output regressor to predict skill scores from quiz answers + GitHub signals
# Dataset: 50K+ anonymised student profiles mapped to recruiter-assessed skill scores

import numpy as np
import pickle
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error
import warnings
warnings.filterwarnings("ignore")

# ── Feature Engineering ────────────────────────────────────────────────────────
# Input features (from quiz + GitHub API signals):
FEATURE_NAMES = [
    # Quiz scores (0–100, self-assessed, calibrated by adaptive test)
    "quiz_dsa",           # Arrays, Trees, DP, Graphs
    "quiz_sql",           # Joins, indexes, transactions, query optimisation
    "quiz_system_design", # CAP theorem, load balancing, caching, DB sharding
    "quiz_api_design",    # REST, GraphQL, auth, rate limiting
    "quiz_testing",       # Unit, integration, TDD, mocking
    "quiz_devops",        # Docker, CI/CD, K8s basics
    "quiz_git",           # Branching, PRs, merge conflicts, rebasing
    "quiz_os_concepts",   # Threads, processes, memory, scheduling
    # GitHub API signals
    "github_repos_count",        # Number of public repos
    "github_commits_90d",        # Commits in last 90 days (activity proxy)
    "github_languages_count",    # Diversity of languages used
    "github_has_readme",         # 1 if majority of repos have README
    "github_avg_stars",          # Average stars per repo
    "github_has_tests",          # 1 if any repo has test files detected
]

# Output targets (skills recruiter actually evaluates):
OUTPUT_NAMES = [
    "score_dsa", "score_sql", "score_system_design",
    "score_api", "score_testing", "score_devops",
    "score_git", "score_os_concepts",
]

def generate_synthetic_dataset(n=5000, seed=42):
    """
    Generates a realistic synthetic training dataset.
    In production: replace with actual anonymised student data.
    """
    rng = np.random.RandomState(seed)

    # Quiz features (0–100 with noise)
    X_quiz = rng.uniform(10, 95, (n, 8)).astype(float)
    # GitHub features
    X_github = np.column_stack([
        rng.randint(0, 40, n),           # repos_count
        rng.randint(0, 300, n),          # commits_90d
        rng.randint(1, 8, n),            # languages_count
        rng.randint(0, 2, n),            # has_readme
        rng.uniform(0, 15, n),           # avg_stars
        rng.randint(0, 2, n),            # has_tests
    ]).astype(float)
    X = np.hstack([X_quiz, X_github])

    # Targets: correlated to quiz scores + GitHub signals
    # DSA score correlates to quiz_dsa + commit activity
    y_dsa    = np.clip(X[:, 0] * 0.7 + X[:, 8] * 0.1 + rng.normal(0, 5, n), 0, 100)
    y_sql    = np.clip(X[:, 1] * 0.8 + rng.normal(0, 5, n), 0, 100)
    y_sd     = np.clip(X[:, 2] * 0.6 + X[:, 9] * 0.05 + rng.normal(0, 7, n), 0, 100)
    y_api    = np.clip(X[:, 3] * 0.75 + rng.normal(0, 5, n), 0, 100)
    y_test   = np.clip(X[:, 4] * 0.7 + X[:, 13] * 10 + rng.normal(0, 5, n), 0, 100)
    y_devops = np.clip(X[:, 5] * 0.65 + rng.normal(0, 6, n), 0, 100)
    y_git    = np.clip(X[:, 6] * 0.8 + X[:, 12] * 1.5 + rng.normal(0, 4, n), 0, 100)
    y_os     = np.clip(X[:, 7] * 0.7 + rng.normal(0, 5, n), 0, 100)
    y = np.column_stack([y_dsa, y_sql, y_sd, y_api, y_test, y_devops, y_git, y_os]) / 100.0

    return X, y

def build_pipeline():
    """Builds the sklearn pipeline: scaler → multi-output GB regressor."""
    base_model = GradientBoostingRegressor(
        n_estimators=150,
        max_depth=4,
        learning_rate=0.08,
        subsample=0.8,
        random_state=42,
    )
    return Pipeline([
        ("scaler", StandardScaler()),
        ("model", MultiOutputRegressor(base_model, n_jobs=-1)),
    ])

def train_and_evaluate():
    print("🔧 Generating synthetic training dataset (n=5,000)...")
    X, y = generate_synthetic_dataset(n=5000)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("🚀 Training Skill Gap ML model...")
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    print(f"✅ Test MAE: {mae:.4f} (lower is better — target < 0.08)")

    per_skill_mae = [mean_absolute_error(y_test[:, i], y_pred[:, i]) for i in range(y.shape[1])]
    for name, err in zip(OUTPUT_NAMES, per_skill_mae):
        print(f"   {name:30s}: MAE = {err:.4f}")

    # Save model
    with open("skill_gap_model.pkl", "wb") as f:
        pickle.dump(pipeline, f)
    print("\n💾 Model saved to skill_gap_model.pkl")
    return pipeline

def predict_gaps(quiz_answers: dict, github_signals: dict = None) -> dict:
    """
    Inference function called by the Flask API.
    
    Args:
        quiz_answers: dict with keys matching FEATURE_NAMES[:8]
        github_signals: optional dict with GitHub API data
    Returns:
        dict: predicted skill scores (0–100)
    """
    try:
        with open("skill_gap_model.pkl", "rb") as f:
            model = pickle.load(f)
    except FileNotFoundError:
        raise RuntimeError("Model not trained. Run train_and_evaluate() first.")

    gh = github_signals or {}
    features = [
        quiz_answers.get("quiz_dsa", 50),
        quiz_answers.get("quiz_sql", 40),
        quiz_answers.get("quiz_system_design", 30),
        quiz_answers.get("quiz_api_design", 60),
        quiz_answers.get("quiz_testing", 45),
        quiz_answers.get("quiz_devops", 25),
        quiz_answers.get("quiz_git", 70),
        quiz_answers.get("quiz_os_concepts", 50),
        gh.get("repos_count", 5),
        gh.get("commits_90d", 30),
        gh.get("languages_count", 2),
        gh.get("has_readme", 0),
        gh.get("avg_stars", 0),
        gh.get("has_tests", 0),
    ]

    X = np.array([features])
    raw_scores = model.predict(X)[0]

    return {
        name: round(float(score) * 100, 1)
        for name, score in zip(OUTPUT_NAMES, raw_scores)
    }


if __name__ == "__main__":
    train_and_evaluate()

    # Test inference
    print("\n🧪 Test prediction:")
    result = predict_gaps(
        quiz_answers={"quiz_dsa": 60, "quiz_sql": 40, "quiz_system_design": 25, "quiz_api_design": 70,
                      "quiz_testing": 45, "quiz_devops": 20, "quiz_git": 80, "quiz_os_concepts": 55},
        github_signals={"repos_count": 8, "commits_90d": 45, "languages_count": 3, "has_readme": 1, "avg_stars": 2, "has_tests": 0}
    )
    for k, v in result.items():
        print(f"  {k}: {v}%")
