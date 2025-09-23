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
    scores = request.form["scores"].split(",")  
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
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Marks</title>
        <style>
            body { font-family: Arial, sans-serif; background-color: #f4f6f8; margin: 0; padding: 20px; }
            h1 { text-align: center; color: #333; }
            form { max-width: 400px; margin: 20px auto; padding: 20px; background: #fff; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
            input[type="text"], input[type="number"] { width: 100%; padding: 10px; margin: 10px 0; border-radius: 5px; border: 1px solid #ccc; }
            input[type="submit"] { padding: 10px 20px; border: none; border-radius: 5px; background-color: #007bff; color: #fff; cursor: pointer; }
            input[type="submit"]:hover { background-color: #0056b3; }
            ul { max-width: 400px; margin: 20px auto; padding: 0; list-style: none; }
            li { background: #fff; margin: 5px 0; padding: 10px 15px; border-radius: 5px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
            a { text-decoration: none; color: #dc3545; font-weight: bold; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <h1>Student Marks</h1>
        <form method="post" action="/add">
            <label>Name:</label>
            <input type="text" name="name" required>
            <label>Scores (comma separated):</label>
            <input type="text" name="scores" required>
            <input type="submit" value="Add Marks">
        </form>
        <ul>
        {% for row in rows %}
            <li>{{ row[0] }}: {{ "%.2f"|format(row[1]) }}
                <a href="{{ url_for('delete_student', name=row[0]) }}">Delete</a>
            </li>
        {% endfor %}
        </ul>
    </body>
    </html>
    """
    return render_template_string(template, rows=rows)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
