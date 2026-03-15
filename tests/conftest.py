import pytest
import os
import sys
import sqlite3
import tempfile

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(TEST_DIR, '../portfolio_lib'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import app as app_module
from app import app
import models

# 3. 初始化 SQL
INIT_SQL = """
CREATE TABLE IF NOT EXISTS projects ( id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT NOT NULL, link TEXT );
CREATE TABLE IF NOT EXISTS messages ( id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL, content TEXT NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP );
CREATE TABLE IF NOT EXISTS users ( id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL );
CREATE TABLE IF NOT EXISTS blog_posts ( id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, content TEXT NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP, user_id INTEGER NOT NULL, FOREIGN KEY (user_id) REFERENCES users(id) );
"""


@pytest.fixture(scope='session')
def test_client():
    db_fd, db_path = tempfile.mkstemp()

    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SECRET_KEY'] = 'test_secret_key'

    original_models_get_db = models.get_db_connection
    original_app_get_db = app_module.get_db_connection

    def mock_get_db_connection():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    models.get_db_connection = mock_get_db_connection


    app_module.get_db_connection = mock_get_db_connection

    with app.app_context():
        conn = mock_get_db_connection()
        conn.executescript(INIT_SQL)
        conn.close()
        models.UserDAO.create_admin()

    with app.test_client() as client:
        yield client

    models.get_db_connection = original_models_get_db
    app_module.get_db_connection = original_app_get_db

    try:
        os.close(db_fd)
        os.unlink(db_path)
    except PermissionError:
        pass


@pytest.fixture(autouse=True)
def cleanup(test_client):
    test_client.delete_cookie('session')
    yield


@pytest.fixture
def login_admin(test_client):
    test_client.post('/login', data={'username': 'admin', 'password': '123456'}, follow_redirects=True)
    return test_client


@pytest.fixture
def login_user(test_client):
    test_client.post('/register', data={'username': 'testuser', 'password': 'password123'}, follow_redirects=True)
    test_client.post('/login', data={'username': 'testuser', 'password': 'password123'}, follow_redirects=True)
    return test_client