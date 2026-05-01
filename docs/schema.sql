CREATE TABLE IF NOT EXISTS student_profiles (
    id SERIAL PRIMARY KEY,
    github_username VARCHAR(255),
    target_role VARCHAR(100) NOT NULL DEFAULT 'SDE-1',
    interview_readiness INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS generated_projects (
    id SERIAL PRIMARY KEY,
    student_profile_id INTEGER REFERENCES student_profiles(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    difficulty VARCHAR(50) NOT NULL,
    estimated_days INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS employer_matches (
    id SERIAL PRIMARY KEY,
    student_profile_id INTEGER REFERENCES student_profiles(id) ON DELETE CASCADE,
    company VARCHAR(255) NOT NULL,
    role VARCHAR(100) NOT NULL,
    fit_score INTEGER NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE DATABASE n8n;
