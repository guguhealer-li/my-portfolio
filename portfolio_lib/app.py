# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from .models import ProjectDAO, MessageDAO, UserDAO, BlogPostDAO, get_db_connection, User
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash
from .database import create_db, add_sample_projects

app = Flask(__name__)
app.config["SECRET_KEY"] = "g8sdfj3k24jsdkfj2039sf"  # Make sure to change this in production!
csrf = CSRFProtect(app)

create_db()
add_sample_projects()
UserDAO.create_admin()


@app.context_processor
def inject_now():
    return {'now': datetime.now(timezone.utc)}


# ----------------------------
# Flask-Login Configuration
# ----------------------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if row:
        return User(row["id"], row["username"], row["password_hash"])
    return None


# ----------------------------
# Routes
# ----------------------------

@app.route("/")
def home():
    about_me_snippet = """
    <h1>Yuhui Li</h1>
    <p><em>Former Test Manager at Huawei | MSc Computing @ Cardiff University</em></p>
    <p>With 3+ years of experience in server hardware validation and test automation, I’ve led quality assurance for complex telecom-grade systems at Huawei. Now focusing on software engineering, systems programming, and web development — aiming to become a versatile engineer who bridges testing rigor with development agility.</p>
    """
    return render_template("home.html", title="Home", your_about_me_snippet=about_me_snippet)


@app.route("/projects")
def projects():
    all_projects = ProjectDAO.get_all()
    return render_template("projects.html", projects=all_projects, title="Projects")


@app.route("/add_project", methods=["GET", "POST"])
@login_required
def add_project():
    if current_user.username != "admin":
        flash("Access Denied: Root privileges required to initialize new repositories.", "danger")
        return redirect(url_for("projects"))

    if request.method == "POST":
        ProjectDAO.create(
            title=request.form["title"],
            description=request.form["description"],
            link=request.form.get("link", "")
        )
        flash('Project added successfully!', 'success')
        return redirect(url_for("projects"))
    return render_template("add_project.html", title="Add Project")


@app.route("/edit_project/<int:pid>", methods=["GET", "POST"])
@login_required
def edit_project(pid):
    if current_user.username != "admin":
        flash("Access Denied: You do not have permission to write to this file.", "danger")
        return redirect(url_for("projects"))

    project = ProjectDAO.get_by_id(pid)
    if not project:
        return "Project not found", 404

    if request.method == "POST":
        ProjectDAO.update(
            pid=pid,
            title=request.form["title"],
            description=request.form["description"],
            link=request.form.get("link", "")
        )
        flash('Project updated successfully!', 'success')
        return redirect(url_for("projects"))

    return render_template("edit_project.html", title="Edit Project", project=project)


@app.route("/delete_project/<int:pid>")
@login_required
def delete_project(pid):
    if current_user.username != "admin":
        flash("Access Denied: sudo rm -rf command failed. Are you root?", "danger")
        return redirect(url_for("projects"))

    ProjectDAO.delete(pid)
    flash('Project deleted!', 'warning')
    return redirect(url_for("projects"))


@app.route("/skills")
def skills():
    return render_template("skills.html", title="Skills")


@app.route("/cv")
def cv():
    return render_template("cv.html", title="CV")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        MessageDAO.create(
            name=request.form["name"],
            email=request.form["email"],
            content=request.form["content"]
        )
        return render_template("contact.html", title="Contact Me", success=True)
    return render_template("contact.html", title="Contact Me")


@app.route("/messages")
@login_required
def messages():
    if current_user.username != "admin":
        flash("Access Denied: Only root can view message logs.", "danger")
        return redirect(url_for("home"))

    all_messages = MessageDAO.get_all()
    return render_template("messages.html", messages=all_messages, title="Messages")


# Blog list page
@app.route("/blog")
def blog():
    posts = BlogPostDAO.get_all()
    return render_template("blog.html", posts=posts, title="Blog")


@app.route("/blog/<int:post_id>")
def post_detail(post_id):
    from models import UserDAO  # Ensure UserDAO is accessible
    post = BlogPostDAO.get_by_id(post_id)
    if not post:
        abort(404)
    author = UserDAO.get_by_id(post.user_id)
    return render_template("post_detail.html", post=post, author=author, title=post.title)


# Create new post
@app.route("/blog/new", methods=["GET", "POST"])
@login_required
def new_post():
    if request.method == "POST":
        title = request.form["title"].strip()
        content = request.form["content"].strip()
        if not title or not content:
            flash("Title and content cannot be empty.", "danger")
            return render_template("edit_post.html", post=None, title="New Post")
        BlogPostDAO.create(title, content, current_user.id)
        flash("Post published!", "success")
        return redirect(url_for("blog"))
    return render_template("edit_post.html", post=None, title="New Post")


# Edit own post
@app.route("/blog/edit/<int:post_id>", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    post = BlogPostDAO.get_by_id(post_id)
    if not post or post.user_id != current_user.id:
        flash("Post not found or access denied.", "danger")
        return redirect(url_for("blog"))

    if request.method == "POST":
        title = request.form["title"].strip()
        content = request.form["content"].strip()
        if not title or not content:
            flash("Title and content cannot be empty.", "danger")
            return render_template("edit_post.html", post=post, title="Edit Post")
        BlogPostDAO.update(post_id, title, content, current_user.id)
        flash("Post updated!", "success")
        return redirect(url_for("blog"))

    return render_template("edit_post.html", post=post, title="Edit Post")


# Delete own post
@app.route("/blog/delete/<int:post_id>")
@login_required
def delete_post(post_id):
    post = BlogPostDAO.get_by_id(post_id)

    if not post:
        flash("Post not found.", "danger")
        return redirect(url_for("blog"))

    if current_user.username == "admin":
        BlogPostDAO.delete_as_admin(post_id)
        flash("Post deleted by Admin (sudo rm).", "warning")

    elif post.user_id == current_user.id:
        BlogPostDAO.delete(post_id, current_user.id)
        flash("Post deleted.", "warning")

    else:
        flash("Access Denied: You are not root.", "danger")
        return redirect(url_for("blog"))

    return redirect(url_for("blog"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = UserDAO.get_by_username(request.form["username"])
        if user and user.check_password(request.form["password"]):
            login_user(user)
            return redirect(url_for("home"))
        return render_template("login.html", error="Invalid username or password", title="Login")
    return render_template("login.html", title="Login")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        if not username or not password:
            flash("Username and password are required.", "danger")
            return render_template("register.html", title="Register")

        # Check if user exists
        with get_db_connection() as conn:
            existing = conn.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
            if existing:
                flash("Username already taken.", "danger")
                return render_template("register.html", title="Register")

        # Hash password and save
        hashed = generate_password_hash(password)
        UserDAO.create_user(username, hashed)

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", title="Register")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))


@app.route("/admin")
@login_required
def admin():
    if current_user.username != "admin":
        flash("Access Denied: Root privileges required.", "danger")
        return redirect(url_for("home"))

    return render_template("admin.html", title="Admin Dashboard")

# Initialize database (only when running locally)
# if __name__ == "__main__":
#     from database import create_db, add_sample_projects
#     create_db()
#     add_sample_projects()
#     UserDAO.create_admin()
#     app.run(debug=True)
