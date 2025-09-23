from flask import Flask, request, render_template_string, redirect, url_for
import sqlite3

app = Flask(__name__)

# Initialize DB
def init_db():
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS marks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    score INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# Add marks (multiple scores at once)
@app.route("/add", methods=["POST"])
def add_marks():
    name = request.form["name"]
    scores = request.form["scores"].split(",")  # split by comma
    scores = [int(s.strip()) for s in scores if s.strip().isdigit()]
    
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    for score in scores:
        c.execute("INSERT INTO marks (name, score) VALUES (?, ?)", (name, score))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

# Delete a student and their marks
@app.route("/delete/<name>", methods=["GET"])
def delete_student(name):
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    c.execute("DELETE FROM marks WHERE name = ?", (name,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

# Show results with average
@app.route("/")
def index():
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    c.execute("SELECT name, AVG(score) FROM marks GROUP BY name")
    rows = c.fetchall()
    conn.close()

    template = """
    <h1>Student Marks</h1>
    <form method="post" action="/add">
        Name: <input type="text" name="name" required>
        Scores (comma separated): <input type="text" name="scores" required>
        <input type="submit" value="Add">
    </form>
    <h2>Average Scores</h2>
    <ul>
    {% for row in rows %}
        <li>{{ row[0] }}: {{ "%.2f"|format(row[1]) }}
            <a href="{{ url_for('delete_student', name=row[0]) }}">[Delete]</a>
        </li>
    {% endfor %}
    </ul>
    """
    return render_template_string(template, rows=rows)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
