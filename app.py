import os
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)


def conn():
    return psycopg2.connect(
        host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def init_db():
    with conn() as c, c.cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT NOT NULL)")
        cur.execute("SELECT COUNT(*) FROM items")
        if cur.fetchone()[0] == 0:
            cur.executemany("INSERT INTO items(name) VALUES (%s)",
                            [(n,) for n in ["apple", "banana", "cherry", "date", "elderberry"]])


def get_items():
    with conn() as c, c.cursor() as cur:
        cur.execute("SELECT id, name FROM items ORDER BY id")
        return cur.fetchall()


@app.route("/health")
def health():
    return "ok"


@app.route("/api/data")
def data():
    return jsonify([{"id": i, "name": n} for i, n in get_items()])


@app.route("/api/items/count")
def count():
    return str(len(get_items()))


@app.route("/")
def index():
    items = get_items()
    lis = "".join(f"<li>{n}</li>" for _, n in items)
    return f'<h1>Items: <span id="count">{len(items)}</span></h1><ul>{lis}</ul>'


init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
