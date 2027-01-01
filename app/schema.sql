
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lab_secrets (
    id SERIAL PRIMARY KEY,
    secret_name VARCHAR(50) UNIQUE NOT NULL,
    secret_value TEXT NOT NULL
);

INSERT INTO users (username, password)
VALUES ('student', 'lab-demo-123')
ON CONFLICT (username) DO NOTHING;
