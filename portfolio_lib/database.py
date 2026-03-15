# database.py
import sqlite3


def create_db():
    conn = sqlite3.connect("portfolio.db")
    cur = conn.cursor()
    cur.execute(
        """ CREATE TABLE IF NOT EXISTS projects ( id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT NOT NULL, link TEXT ) """)
    cur.execute(
        """ CREATE TABLE IF NOT EXISTS messages ( id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL, content TEXT NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP ) """)
    cur.execute(
        """ CREATE TABLE IF NOT EXISTS users ( id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL ) """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS blog_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()


def add_sample_projects():
    conn = sqlite3.connect("portfolio.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM projects")

    projects = [
        ("One-Click Test Script Generator",
         "Developed a one-click test script generator for server thermal validation modules, dramatically improving test coverage, consistency, and reducing manual errors.",
         ""),
        ("XXX Telecom Platform Support",
         "Contributed to Huawei’s XXX platform by enabling cross-product build environments, automated compilation, regression testing, and code integration to support high-availability system delivery.",
         ""),
        ("Personal Portfolio Website",
         "Built a responsive personal portfolio website from scratch with user authentication, dynamic content rendering, and clean UI — demonstrating foundational full-stack development skills and software engineering discipline.",
         "")
    ]
    cur.executemany(
        "INSERT INTO projects (title, description, link) VALUES (?, ?, ?)",
        projects
    )
    conn.commit()
    conn.close()
