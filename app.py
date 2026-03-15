from flask import Flask, request, jsonify
import psycopg2
import jwt
import datetime
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = "my_secret_key_123"


def get_db():
    return psycopg2.connect(os.environ.get("DATABASE_URL"))

def create_tables():
    db = get_db()
    cur = db.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL,
            blood_group VARCHAR(10),
            password TEXT NOT NULL
        );
    """)

    db.commit()
    db.close()
with app.app_context():
    create_tables()
@app.route("/p")
def home():
    return "server is fullspeed running"


@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    name = data.get("name")
    blood_group = data.get("blood_group")
    password = data.get("password")

    if not name or not password:
        return jsonify(message="missing fields"), 400

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT name FROM users WHERE name = %s", (name,))
    if cur.fetchone():
        db.close()
        return jsonify(message="name already exists, please login"), 400

    cur.execute(
        "INSERT INTO users(name, blood_group, password) VALUES (%s,%s,%s)",
        (name, blood_group, password)
    )

    db.commit()
    db.close()

    token = jwt.encode(
        {
            "name": name,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=5)
        },
        app.config["SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify(token=token, name=name), 200


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    name = data.get("name")
    password = data.get("password")

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT password FROM users WHERE name = %s", (name,))
    row = cur.fetchone()
    db.close()

    if not row:
        return jsonify(message="Account not made"), 401

    if row[0] != password:
        return jsonify(message="wrong password"), 401

    token = jwt.encode(
        {
            "name": name,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=5)
        },
        app.config["SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify(token=token, name=name), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)