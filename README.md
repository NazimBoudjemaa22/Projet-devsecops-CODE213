# CODE213 — Segmented DevSecOps Security Lab

A self-contained cybersecurity training environment built with Docker Compose. This project demonstrates network segmentation, a vulnerable Flask application, PostgreSQL, an Nginx entry point, and a minimal SSH attacker container.

> **Educational purpose only.** The intentionally vulnerable application must remain inside the isolated local laboratory.

## 1. Project Overview

The laboratory allows a player to:

- Connect to a minimal attacker container through SSH.
- Explore a segmented Docker network architecture.
- Reach the target application through an Nginx reverse proxy.
- Demonstrate an SQL Injection vulnerability in the login endpoint.
- Retrieve a dummy `CODE213{...}` flag stored in PostgreSQL.

## 2. Architecture

The environment consists of four containers:

| Service | Technology | Network |
| attacker | Debian Bookworm Slim + OpenSSH | attack-net |
| entry-point | Nginx | attack-net + internal-net |
| app | Flask + Python | internal-net |
| db | PostgreSQL 16 Alpine | internal-net |

### Network design

```text
                   HOST MACHINE
                        |
                  127.0.0.1:2222
                        |
                       SSH
                        |
                 +-------------+
                 |   ATTACKER  |
                 +-------------+
                        |
                    attack-net
                        |
                 +-------------+
                 | ENTRY-POINT |
                 |    NGINX   |
                 +-------------+
                        |
                   internal-net
                        |
                 +-------------+
                 |    FLASK    |
                 |     APP     |
                 +-------------+
                        |
                 +-------------+
                 |  POSTGRESQL |
                 |   DATABASE  |
                 +-------------+
                        |
                     db_data
```

### Network security

- `attack-net` connects the attacker to the entry point.
- `internal-net` is configured with `internal: true`.
- The attacker cannot directly access backend services.
- Only Nginx bridges the two networks.
- No vulnerable target service publishes ports on the host.
- Only the attacker's SSH port is exposed, bound to `127.0.0.1`.

## 3. Technologies

- Docker Engine
- Docker Compose v2
- Python 3.12
- Flask
- PostgreSQL 16
- Nginx
- Debian Bookworm Slim
- OpenSSH
- Git and GitHub

## 4. Requirements

Before starting, install:

- Docker Desktop with Docker Compose v2.
- Git.
- OpenSSH client.

## 5. Installation and Launch

### Clone the repository

```bash
git clone https://github.com/NazimBoudjemaa22/Projet-devsecops-CODE213.git
cd Projet-devsecops-CODE213
```

### Configure environment variables

Create your local environment file.

**Linux / macOS:**

```bash
cp .env.example .env
```

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Edit `.env` and configure:

- `POSTGRES_PASSWORD`: a unique local PostgreSQL password.
- `PLAYER_PASSWORD`: the SSH player's password.
- `POSTGRES_USER`: PostgreSQL username.
- `POSTGRES_DB`: database name.
- `FLAG`: a dummy laboratory flag.

Never commit `.env` or publish real credentials.

### Validate the configuration

```bash
docker compose config --quiet
```

### Start the laboratory

```bash
docker compose up -d
```

To rebuild images when necessary:

```bash
docker compose up -d --build
```

### Verify container status

```bash
docker compose ps
```

The application and database should report healthy status.

## 6. SSH Access

Connect to the attacker container from the host:

```bash
ssh -p 2222 c213_operator@127.0.0.1
```

Enter the password configured using `PLAYER_PASSWORD` in `.env`.

The player should obtain a shell as:

```text
c213_operator
```

All laboratory exploration and exploitation activities are performed from this SSH session.

## 7. Application and Vulnerability

The target application is a Flask login service connected to PostgreSQL.

The login endpoint is:

```text
POST /login
```

The application intentionally contains an SQL Injection vulnerability in its login query.

The flag is stored in the PostgreSQL database, in the `lab_secrets` table.

The `FLAG` environment variable initializes the laboratory flag when the application starts.

The application also provides a health endpoint:

```text
GET /health
```

The entry point forwards HTTP requests to Flask on port `8080`.

## 8. Attacker Image Size

The attacker image is based on Debian Bookworm Slim.

Latest local measurement:

- Image size: 182,564,888 bytes.
- Approximate size: 174.1 MiB.
- Required maximum: strictly below 300 MB.

To inspect the images used by the attacker service:

```bash
docker compose images attacker
```

To inspect local image sizes:

```bash
docker images
```

Find the image associated with the attacker service and check its SIZE column.

The attacker image includes the SSH server and the tools required by the laboratory.

It also uses the required Docker label:

```text
maintainer=audit-sec213
```

## 9. Persistent Storage

PostgreSQL uses the named Docker volume:

```text
db_data
```

This volume preserves database contents when containers are stopped or recreated.

To stop the laboratory:

```bash
docker compose down
```

This preserves the named database volume.

Do not use `docker compose down -v` unless you intentionally want to delete persistent database data.

## 10. How to Fix / Remediation

The SQL Injection vulnerability exists because the login query incorporates user input directly into an SQL string.

In a production application, engineers should:

1. Use parameterized SQL queries instead of string interpolation.
2. Never construct SQL statements directly from untrusted user input.
3. Store passwords using a secure password-hashing algorithm.
4. Use a database account with only the permissions it needs.
5. Keep credentials in environment variables or a dedicated secrets manager.
6. Keep backend services isolated from public-facing networks.
7. Add security tests to detect SQL Injection vulnerabilities.

Example of a parameterized query using Psycopg:

```python
query = (
    "SELECT id, username FROM users "
    "WHERE username = %s AND password = %s"
)

user = conn.execute(query, (username, password)).fetchone()
```

In production, password verification should use securely stored password hashes rather than plaintext password comparisons.

The intentionally vulnerable login implementation must be replaced before any production deployment.

## 11. Responsible Use

This laboratory is intended exclusively for education and authorized cybersecurity training.

Do not expose intentionally vulnerable services to public networks or use the laboratory against systems outside its assigned scope.

---

**CODE213 DevSecOps Capstone — Segmented Security Lab**
