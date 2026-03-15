# models.py
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3
from datetime import datetime

class Project:
    def __init__(self, id, title, description, link):
        self.id = id
        self.title = title
        self.description = description
        self.link = link

class Message:
    def __init__(self, id, name, email, content, created_at):
        self.id = id
        self.name = name
        self.email = email
        self.content = content
        self.created_at = created_at

        if isinstance(created_at, str):
            try:
                self.created_at = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                self.created_at = datetime.now()
        else:
            self.created_at = created_at

class User(UserMixin):
    def __init__(self, id, username, password):
        self.id = id
        self.username = username
        self.password = password

    def check_password(self, password):
        return check_password_hash(self.password, password)

class BlogPost:
    def __init__(self, id, title, content, created_at, user_id):
        self.id = id
        self.title = title
        self.content = content
        self.created_at = created_at
        self.user_id = user_id

# --------------------------
# Database Helper
# --------------------------

def get_db_connection():
    conn = sqlite3.connect("portfolio.db")
    conn.row_factory = sqlite3.Row
    return conn

# --------------------------
# DAOs ( try...finally conn.close())
# --------------------------

class BlogPostDAO:
    @staticmethod
    def create(title, content, user_id):
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO blog_posts (title, content, user_id) VALUES (?, ?, ?)', (title, content, user_id))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    @staticmethod
    def get_all():
        conn = get_db_connection()
        try:
            posts = conn.execute('SELECT * FROM blog_posts ORDER BY created_at DESC').fetchall()
            return [BlogPost(**row) for row in posts]
        finally:
            conn.close()

    @staticmethod
    def get_by_id(post_id):
        conn = get_db_connection()
        try:
            row = conn.execute('SELECT * FROM blog_posts WHERE id = ?', (post_id,)).fetchone()
            return BlogPost(**row) if row else None
        finally:
            conn.close()

    @staticmethod
    def update(post_id, title, content, user_id):
        conn = get_db_connection()
        try:
            conn.execute('UPDATE blog_posts SET title = ?, content = ? WHERE id = ? AND user_id = ?', (title, content, post_id, user_id))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def delete_as_admin(post_id):
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM blog_posts WHERE id = ?', (post_id,))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def delete(post_id, user_id):
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM blog_posts WHERE id = ? AND user_id = ?', (post_id, user_id))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_by_user(user_id):
        conn = get_db_connection()
        try:
            posts = conn.execute('SELECT * FROM blog_posts WHERE user_id = ? ORDER BY created_at DESC', (user_id,)).fetchall()
            return [BlogPost(**row) for row in posts]
        finally:
            conn.close()


class ProjectDAO:
    @staticmethod
    def get_all():
        conn = get_db_connection()
        try:
            rows = conn.execute("SELECT * FROM projects").fetchall()
            return [Project(row['id'], row['title'], row['description'], row['link']) for row in rows]
        finally:
            conn.close()

    @staticmethod
    def get_by_id(pid):
        conn = get_db_connection()
        try:
            row = conn.execute("SELECT * FROM projects WHERE id = ?", (pid,)).fetchone()
            if row:
                return Project(row['id'], row['title'], row['description'], row['link'])
            return None
        finally:
            conn.close()

    @staticmethod
    def create(title, description, link):
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO projects (title, description, link) VALUES (?, ?, ?)", (title, description, link))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def update(pid, title, description, link):
        conn = get_db_connection()
        try:
            conn.execute("UPDATE projects SET title=?, description=?, link=? WHERE id=?", (title, description, link, pid))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def delete(pid):
        conn = get_db_connection()
        try:
            conn.execute("DELETE FROM projects WHERE id = ?", (pid,))
            conn.commit()
        finally:
            conn.close()


class MessageDAO:
    @staticmethod
    def get_all():
        conn = get_db_connection()
        try:
            rows = conn.execute("SELECT * FROM messages ORDER BY created_at DESC").fetchall()
            return [Message(row['id'], row['name'], row['email'], row['content'], row['created_at']) for row in rows]
        finally:
            conn.close()

    @staticmethod
    def create(name, email, content):
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO messages (name, email, content) VALUES (?, ?, ?)", (name, email, content))
            conn.commit()
        finally:
            conn.close()


class UserDAO:
    @staticmethod
    def get_by_username(username):
        conn = get_db_connection()
        try:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
            if row:
                return User(row['id'], row['username'], row['password_hash'])
            return None
        finally:
            conn.close()

    @staticmethod
    def get_by_id(user_id):
        conn = get_db_connection()
        try:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            if row:
                return User(row['id'], row['username'], row['password_hash'])
            return None
        finally:
            conn.close()

    @staticmethod
    def create_admin():
        conn = get_db_connection()
        try:
            hashed = generate_password_hash("123456")
            conn.execute("INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)", ("admin", hashed))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def create_user(username, password_hash):
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating user: {e}")
            return False
        finally:
            conn.close()