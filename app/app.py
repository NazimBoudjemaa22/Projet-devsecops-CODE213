
import os

import psycopg
from flask import Flask, render_template, request

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "db"),
    "dbname": os.getenv("POSTGRES_DB", "labdb"),
    "user": os.getenv("POSTGRES_USER", "appuser"),
    "password": os.getenv("POSTGRES_PASSWORD", "1234456789"),
}


def store_flag():
    flag = os.getenv("FLAG", "")

    if not flag:
        return

    with psycopg.connect(**DB_CONFIG) as conn:
        conn.execute(
            """
            INSERT INTO lab_secrets (secret_name, secret_value)
            VALUES (%s, %s)
            ON CONFLICT (secret_name)
            DO UPDATE SET secret_value = EXCLUDED.secret_value
            """,
            ("main", flag),
        )


@app.route("/health")
def health():
    try:
        with psycopg.connect(**DB_CONFIG, connect_timeout=3) as conn:
            conn.execute("SELECT 1")
        return {"status": "ok"}, 200
    except psycopg.Error:
        return {"status": "database unavailable"}, 503


@app.route("/")
def index():
    return render_template("login.html", message="", flag="")


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    try:
        with psycopg.connect(**DB_CONFIG) as conn:
            query = (
                "SELECT id, username FROM users "
                f"WHERE username = '{username}' "
                f"AND password = '{password}'"
            )
            user = conn.execute(query).fetchone()

            if user:
                result = conn.execute(
                    "SELECT secret_value FROM lab_secrets "
                    "WHERE secret_name = %s",
                    ("main",),
                ).fetchone()

                flag = result[0] if result else ""
                return render_template(
                    "login.html",
                    message="Connexion réussie !",
                    flag=flag,
                )

        return render_template(
            "login.html",
            message="Identifiants incorrects.",
            flag="",
        )

    except psycopg.Error:
        app.logger.exception("Database error")
        return render_template(
            "login.html",
            message="Erreur de connexion à la base de données.",
            flag="",
        ), 503


if __name__ == "__main__":
    store_flag()
    app.run(host="0.0.0.0", port=8080)
