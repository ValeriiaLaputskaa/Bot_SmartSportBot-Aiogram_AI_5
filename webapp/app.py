import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify  # <--- ДОДАНО jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

#  шлях до папки, де лежить app.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# поєднання шляху до папки з іменем файлу бази
DB_PATH = os.path.join(BASE_DIR, 'tasks.db')
app = Flask(__name__)
app.secret_key = 'super_secret_key_for_lab'

# налаштування FLASK-LOGIN
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


# модель корисувача
class User(UserMixin):
    def __init__(self, id, username, password):
        self.id = id
        self.username = username
        self.password = password


@login_manager.user_loader
def load_user(user_id):
    with sqlite3.connect('tasks.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user_data = cursor.fetchone()
        if user_data:
            return User(id=user_data[0], username=user_data[1], password=user_data[2])
    return None


# бд
def init_db():
    with sqlite3.connect('tasks.db') as conn:
        cursor = conn.cursor()
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS tasks
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           title
                           TEXT
                           NOT
                           NULL
                       )
                       ''')
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS users
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           username
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           password
                           TEXT
                           NOT
                           NULL
                       )
                       ''')
        conn.commit()


init_db()


# WEB СТОРІНКИ (HTML)

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/form')
def form():
    user_name = request.args.get('username')
    return render_template('form.html', name=user_name)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)
        try:
            with sqlite3.connect('tasks.db') as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_pw))
                conn.commit()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return "Користувач існує!"
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        with sqlite3.connect('tasks.db') as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            user_data = cursor.fetchone()
            if user_data and check_password_hash(user_data[2], password):
                user_obj = User(id=user_data[0], username=user_data[1], password=user_data[2])
                login_user(user_obj)
                return redirect(url_for('tasks'))
            else:
                return "Помилка входу"
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/tasks', methods=['GET', 'POST'])
def tasks():
    if request.method == 'POST':
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        task_content = request.form.get('content')
        if task_content:
            with sqlite3.connect('tasks.db') as conn:
                cursor = conn.cursor()
                cursor.execute('INSERT INTO tasks (title) VALUES (?)', (task_content,))
                conn.commit()
        return redirect('/tasks')

    with sqlite3.connect('tasks.db') as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks')
        all_tasks = cursor.fetchall()
    return render_template('tasks.html', tasks=all_tasks)


@app.route('/delete/<int:id>')
@login_required
def delete(id):
    with sqlite3.connect('tasks.db') as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tasks WHERE id = ?', (id,))
        conn.commit()
    return redirect('/tasks')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    with sqlite3.connect('tasks.db') as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (id,))
        task = cursor.fetchone()
    if request.method == 'POST':
        new_content = request.form.get('content')
        with sqlite3.connect('tasks.db') as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE tasks SET title = ? WHERE id = ?', (new_content, id))
            conn.commit()
        return redirect('/tasks')
    return render_template('edit.html', task=task)


#  RESTful API

# 1. GET: Отримати всі завдання (JSON)
@app.route('/api/tasks', methods=['GET'])
def api_get_tasks():
    with sqlite3.connect('tasks.db') as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks')
        rows = cursor.fetchall()
        # Перетворюємо дані з бази в список словників
        tasks_list = [{'id': row['id'], 'title': row['title']} for row in rows]
    return jsonify(tasks_list)


# 2. POST: Створити завдання через API
@app.route('/api/tasks', methods=['POST'])
def api_create_task():
    data = request.get_json()  # Очікуємо JSON, а не форму
    if not data or 'title' not in data:
        return jsonify({'error': 'Title is required'}), 400

    with sqlite3.connect('tasks.db') as conn:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO tasks (title) VALUES (?)', (data['title'],))
        conn.commit()
        new_id = cursor.lastrowid

    return jsonify({'message': 'Task created', 'id': new_id, 'title': data['title']}), 201


# 3. PUT: Оновити завдання через API
@app.route('/api/tasks/<int:id>', methods=['PUT'])
def api_update_task(id):
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({'error': 'Title is required'}), 400

    with sqlite3.connect('tasks.db') as conn:
        cursor = conn.cursor()
        cursor.execute('UPDATE tasks SET title = ? WHERE id = ?', (data['title'], id))
        if cursor.rowcount == 0:
            return jsonify({'error': 'Task not found'}), 404
        conn.commit()

    return jsonify({'message': 'Task updated successfully'})


# 4. DELETE: Видалити завдання через API
@app.route('/api/tasks/<int:id>', methods=['DELETE'])
def api_delete_task(id):
    with sqlite3.connect('tasks.db') as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tasks WHERE id = ?', (id,))
        if cursor.rowcount == 0:
            return jsonify({'error': 'Task not found'}), 404
        conn.commit()

    return jsonify({'message': 'Task deleted successfully'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)