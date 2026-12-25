from flask import Flask, request, jsonify, render_template
import sqlite3
from pathlib import Path


app = Flask(__name__)

DB = Path(__file__).resolve().parent / "notes.db"


# =====================================
# DATABASE INITIALIZATION
# =====================================

def init_db():

    with sqlite3.connect(DB) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP
            )
        """)


init_db()


# =====================================
# HOME PAGE
# =====================================

@app.route("/", methods=["GET"])
def home():

    return render_template("index.html")


# =====================================
# GET ALL NOTES
# =====================================

@app.route("/notes", methods=["GET"])
def get_notes():

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        notes = conn.execute("""
            SELECT *
            FROM notes
            ORDER BY created_at DESC, id DESC
        """).fetchall()

    return jsonify([
        dict(note) for note in notes
    ])


# =====================================
# CREATE A NEW NOTE
# =====================================

@app.route("/notes", methods=["POST"])
def save_note():

    data = request.get_json(silent=True)

    text = (
        data.get("text")
        if isinstance(data, dict)
        else None
    )

    # Server-side validation
    if not isinstance(text, str) or not text.strip():

        return jsonify({
            "error": "Note cannot be empty"
        }), 400

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        cursor = conn.execute(
            "INSERT INTO notes (text) VALUES (?)",
            (text.strip(),)
        )

        note = conn.execute(
            "SELECT * FROM notes WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()

    return jsonify(dict(note)), 201


# =====================================
# UPDATE AN EXISTING NOTE
# =====================================

@app.route("/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id):

    data = request.get_json(silent=True)

    text = (
        data.get("text")
        if isinstance(data, dict)
        else None
    )

    # Server-side validation
    if not isinstance(text, str) or not text.strip():

        return jsonify({
            "error": "Note cannot be empty"
        }), 400

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        cursor = conn.execute(
            """
            UPDATE notes
            SET text = ?
            WHERE id = ?
            """,
            (text.strip(), note_id)
        )

        # Check whether note exists
        if cursor.rowcount == 0:

            return jsonify({
                "error": "Note not found"
            }), 404

        # Retrieve updated note
        note = conn.execute(
            "SELECT * FROM notes WHERE id = ?",
            (note_id,)
        ).fetchone()

    return jsonify(dict(note)), 200


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    app.run()