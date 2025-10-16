from flask import Flask, render_template, request, redirect, url_for
import pymysql
from config import DB_CONFIG

app = Flask(__name__)

def get_connection():
    return pymysql.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database=DB_CONFIG['database'],
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
def index():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks ORDER BY date DESC")
    tasks = cur.fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)

@app.route('/add', methods=["POST"])
def add():
    task = request.form['task']
    date = request.form['date']
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (task, date, status) VALUES (%s, %s, %s)", (task, date, 'Pending'))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/status/<int:id>')
def status(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT status FROM tasks WHERE id=%s", (id,))
    result = cur.fetchone()
    new_status = 'Done' if result['status'] == 'Pending' else 'Pending'
    cur.execute("UPDATE tasks SET status=%s WHERE id=%s", (new_status, id))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)
