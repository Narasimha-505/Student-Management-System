from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("students.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                course TEXT NOT NULL,
                year TEXT NOT NULL
            )
        """)

@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    with get_db() as conn:
        if q:
            students = conn.execute(
                "SELECT * FROM students WHERE name LIKE ? OR email LIKE ? OR course LIKE ? ORDER BY id DESC",
                (f"%{q}%", f"%{q}%", f"%{q}%")
            ).fetchall()
        else:
            students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return render_template("index.html", students=students, q=q)

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data = [request.form.get(k, "").strip() for k in ("name", "email", "course", "year")]
        if not all(data):
            flash("Please complete all fields.", "error")
            return render_template("form.html", student=None)
        with get_db() as conn:
            conn.execute("INSERT INTO students (name, email, course, year) VALUES (?, ?, ?, ?)", data)
        flash("Student added successfully.", "success")
        return redirect(url_for("index"))
    return render_template("form.html", student=None)

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    with get_db() as conn:
        student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        if student is None:
            return "Student not found", 404
        if request.method == "POST":
            data = [request.form.get(k, "").strip() for k in ("name", "email", "course", "year")]
            if not all(data):
                flash("Please complete all fields.", "error")
                return render_template("form.html", student=student)
            conn.execute(
                "UPDATE students SET name=?, email=?, course=?, year=? WHERE id=?",
                (*data, student_id)
            )
            flash("Student updated successfully.", "success")
            return redirect(url_for("index"))
    return render_template("form.html", student=student)

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db() as conn:
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    flash("Student record deleted.", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
