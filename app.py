from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

# Connect to MySQL
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",          # your MySQL username
        password="1234",  # your MySQL password
        database="event_registration"
    )

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form['name']
    email = request.form['email']
    event_name = request.form['event']

    db = get_db()
    cursor = db.cursor()

    # Step 1: Insert user (if not exists)
    cursor.execute("SELECT id FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()

    if user:
        user_id = user[0]
    else:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, "1234")  # default password
        )
        db.commit()
        user_id = cursor.lastrowid

    # Step 2: Get event id
    cursor.execute("SELECT id FROM events WHERE title=%s", (event_name,))
    event = cursor.fetchone()

    if event:
        event_id = event[0]

        # Step 3: Register user to event
        cursor.execute(
            "INSERT INTO registrations (user_id, event_id) VALUES (%s, %s)",
            (user_id, event_id)
        )
        db.commit()

    cursor.close()
    db.close()

    return render_template('success.html', name=name)


@app.route('/view')
def view():
    db = get_db()
    cursor = db.cursor(dictionary=True)  # dictionary=True makes column names accessible
    query = """
    SELECT r.id AS reg_id, u.name AS user_name, u.email, e.title AS event_name, r.registered_at
    FROM registrations r
    JOIN users u ON r.user_id = u.id
    JOIN events e ON r.event_id = e.id
    ORDER BY r.registered_at DESC
    """
    cursor.execute(query)
    registrations = cursor.fetchall()
    cursor.close()
    db.close()
    
    return render_template('view.html', registrations=registrations)
    
if __name__ == '__main__':
    app.run(debug=True)