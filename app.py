from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "secret_key"

USERNAME = "admin"
PASSWORD = "12345"


def get_db_connection():
    conn = sqlite3.connect('students.db')
    conn.row_factory = sqlite3.Row
    return conn

# === ДОБАВЛЕНО: АВТОМАТИЧЕСКОЕ СОЗДАНИЕ ТАБЛИЦЫ ===
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            attendance TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Запускаем инициализацию базы данных сразу при старте приложения
init_db()
# =================================================

# 1. СТРАНИЦА ЛОГИНА
@app.route('/')
def login_page():
    if 'user' in session:
        return redirect(url_for('journal'))
    return render_template('login.html')


# 2. ОБРАБОТКА ВХОДА
@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    if username == USERNAME and password == PASSWORD:
        session['user'] = username
        return redirect(url_for('journal'))

    return "Неверный логин или пароль. <a href='/'>Назад</a>"


# 3. ЖУРНАЛ (ГЛАВНАЯ)
@app.route('/journal')
def journal():
    if 'user' not in session:
        return redirect(url_for('login_page'))

    conn = get_db_connection()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template('index.html', students=students)


# 4. ДОБАВЛЕНИЕ
@app.route('/add', methods=['POST'])
def add_student():
    if 'user' not in session:
        return redirect(url_for('login_page'))

    name = request.form.get('name')
    attendance = request.form.get('status')

    if name and attendance:
        conn = get_db_connection()
        conn.execute("INSERT INTO students (name, attendance) VALUES (?, ?)", (name, attendance))
        conn.commit()
        conn.close()

    return redirect(url_for('journal'))


# 5. СТРАНИЦА РЕДАКТИРОВАНИЯ
@app.route('/edit/<int:id>')
def edit_page(id):
    if 'user' not in session:
        return redirect(url_for('login_page'))

    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (id,)).fetchone()
    conn.close()

    if student:
        return render_template('edit.html', student=student)
    return redirect(url_for('journal'))


# 6. СОХРАНЕНИЕ ИЗМЕНЕНИЙ
@app.route('/update/<int:id>', methods=['POST'])
def update_student(id):
    if 'user' not in session:
        return redirect(url_for('login_page'))

    name = request.form.get('name')
    attendance = request.form.get('status')

    conn = get_db_connection()
    conn.execute("UPDATE students SET name = ?, attendance = ? WHERE id = ?", (name, attendance, id))
    conn.commit()
    conn.close()
    return redirect(url_for('journal'))


# 7. УДАЛЕНИЕ
@app.route('/delete/<int:id>')
def delete_student(id):
    if 'user' not in session:
        return redirect(url_for('login_page'))

    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('journal'))


# 8. ВЫХОД
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login_page'))


if __name__ == '__main__':
    app.run(debug=True)