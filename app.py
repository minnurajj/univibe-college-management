
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "univibe_secret_key_2026"

# Database connection
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create student table automatically
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            student_id TEXT UNIQUE NOT NULL,
            department TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Sample upcoming events
events = [
    {
        "name": "Annual Music Fest",
        "date": "20 January 2027",
        "description": "Enjoy live music, dance and amazing performances.",
        "icon": "🎵"
    },
    {
        "name": "Technology Fest",
        "date": "25 January 2027",
        "description": "Explore coding, innovation and technology.",
        "icon": "💻"
    },
    {
        "name": "College Sports Meet",
        "date": "2 February 2027",
        "description": "Show your talent in exciting sports competitions.",
        "icon": "🏆"
    }
]


# Homepage
@app.route("/")
def home():
    return render_template("index.html", events=events)


# Student registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        student_id = request.form["student_id"].strip()
        department = request.form["department"]
        password = request.form["password"]

        if not all([name, email, student_id, department, password]):
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        conn = get_db()

        try:
            conn.execute("""
                INSERT INTO students
                (name, email, student_id, department, password)
                VALUES (?, ?, ?, ?, ?)
            """, (name, email, student_id, department, hashed_password))

            conn.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Email or Student ID already exists.")
            return redirect(url_for("register"))

        finally:
            conn.close()

    return render_template("register.html")


# Student login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db()

        student = conn.execute(
            "SELECT * FROM students WHERE email = ?",
            (email,)
        ).fetchone()

        conn.close()

        if student and check_password_hash(student["password"], password):

            session["student_id"] = student["id"]
            session["student_name"] = student["name"]

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")
        return redirect(url_for("login"))

    return render_template("login.html")


# Student dashboard
@app.route("/dashboard")
def dashboard():

    if "student_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        name=session["student_name"]
    )


# Logout
@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
