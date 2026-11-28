import os

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)

ITEMS = []


def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "devops_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
    )
    return conn


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL
        );
        """
    )
    conn.commit()
    cur.close()
    conn.close()


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "devops-demo"}), 200


@app.get("/db-check")
def db_check():
    try:
        init_db()
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.fetchone()
        cur.close()
        conn.close()
        return jsonify({"database": "connected"}), 200
    except Exception as exc:
        return jsonify({"database": "error", "detail": str(exc)}), 500


@app.post("/items")
def create_item():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()

    if not name:
        return jsonify({"error": "El campo 'name' es obligatorio"}), 400

    new_id = len(ITEMS) + 1
    item = {"id": new_id, "name": name}
    ITEMS.append(item)

    if os.getenv("USE_DB", "false").lower() == "true":
        try:
            init_db()
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO items (name) VALUES (%s) RETURNING id;", (name,))
            inserted_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            item["id"] = inserted_id
        except Exception as exc:
            return jsonify({"error": "Error en BD", "detail": str(exc)}), 500

    return jsonify(item), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)