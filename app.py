from flask import Flask, render_template, url_for, abort, session, redirect, request, flash
from datetime import datetime
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from jinja2 import TemplateNotFound

# Upload configuration
STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')
UPLOAD_FOLDER = os.path.join(STATIC_DIR, 'uploads')
UPLOAD_IMAGES = os.path.join(UPLOAD_FOLDER, 'images')
UPLOAD_VIDEOS = os.path.join(UPLOAD_FOLDER, 'videos')

ALLOWED_IMAGE_EXT = {"png", "jpg", "jpeg", "gif", "svg"}
ALLOWED_VIDEO_EXT = {"mp4", "webm", "ogg", "mov"}

POSTS_FILE = os.path.join(os.path.dirname(__file__), "posts.json")

os.makedirs(UPLOAD_IMAGES, exist_ok=True)
os.makedirs(UPLOAD_VIDEOS, exist_ok=True)

app = Flask(__name__)

# Secret key — IMPORTANT: change in production
app.secret_key = os.environ.get("FLASK_SECRET", "change-me-dev-secret")

# JSON file database
USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")


def load_users():
    """Load all users."""
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                app.logger.error(f'users.json contains non-dict data: {type(data)}')
                return {}
            return data
    except json.JSONDecodeError as e:
        app.logger.error(f'Failed to parse users.json: {e}')
        return {}
    except Exception as e:
        app.logger.error(f'Error loading users.json: {e}')
        return {}


def save_users(users: dict):
    """Save all users."""
    os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=2)
    except Exception as e:
        app.logger.error(f'Error saving users.json: {e}')


def get_current_username():
    return session.get("username")


@app.context_processor
def inject_globals():
    return {
        "current_year": datetime.utcnow().year,
        "current_user": get_current_username(),
    }

# -----------------------
# BLOG DATA (sample)
# -----------------------
DEFAULT_POSTS = [
    {
        "id": 1,
        "title": "Perfect Vanilla Sponge Cake",
        "author": "Alice Baker",
        "date": "2025-11-01",
        "excerpt": "A light and fluffy vanilla sponge that's perfect for any celebration.",
        "image": "images/cake1.svg",
        "content": [
            "This vanilla sponge cake recipe produces a tender, airy crumb every time.",
            "Use high-quality vanilla and room-temperature ingredients for the best texture.",
            "Try layering with whipped cream and fresh berries for a bright finish."
        ]
    },
    {
        "id": 2,
        "title": "Decadent Chocolate Layer Cake",
        "author": "Ben Chocolatier",
        "date": "2025-10-18",
        "excerpt": "Rich chocolate layers with silky chocolate ganache.",
        "image": "images/cake2.svg",
        "content": [
            "This chocolate layer cake uses Dutch-process cocoa for deep flavor.",
            "The ganache is smooth and glossy — pour it while slightly warm.",
            "Add coffee to the batter to amplify the chocolate notes."
        ]
    },
    {
        "id": 3,
        "title": "Lemon Drizzle Traybake",
        "author": "Cara Citrus",
        "date": "2025-09-30",
        "excerpt": "A zesty traybake with a sticky lemon drizzle — easy and bright.",
        "image": "images/cake3.svg",
        "content": [
            "This traybake is fast to make and keeps well for several days.",
            "The drizzle soaks in for a moist crumb and tangy finish.",
            "Serve with a dollop of mascarpone or a scoop of vanilla ice cream."
        ]
    }
]


def load_posts():
    if not os.path.exists(POSTS_FILE):
        return DEFAULT_POSTS.copy()
    try:
        with open(POSTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return DEFAULT_POSTS.copy()


def save_posts(posts_list):
    with open(POSTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(posts_list, f, indent=2)


# Load existing posts (fallback to defaults)
posts = load_posts()

# Initialize logger with basic configuration
import logging
logging.basicConfig(level=logging.INFO)
app.logger.setLevel(logging.INFO)

# -----------------------
# ROUTES
# -----------------------

@app.route("/")
def index():
    featured = posts[:3]
    return render_template("index.html", featured=featured)


@app.route("/blog")
def blog():
    return render_template("blog.html", posts=posts)


@app.route("/post/<int:post_id>")
def post(post_id: int):
    post_item = next((p for p in posts if p["id"] == post_id), None)
    if not post_item:
        abort(404)

    # Try an explicit post template (post1.html...) and fall back to a generic post.html
    template_name = f"post{post_id}.html"
    try:
        return render_template(template_name, post=post_item)
    except TemplateNotFound:
        return render_template('post.html', post=post_item)


# -----------------------
# AUTHENTICATION
# -----------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        users = load_users()
        user = users.get(username)

        # Debug: log available users (without passwords)
        app.logger.info(f'Login attempt for "{username}". Available users: {list(users.keys())}')

        if not user:
            flash(f'Unknown username: {username} (available: {", ".join(users.keys()) or "none"})', 'danger')
            return redirect(url_for('login'))

        if not check_password_hash(user.get('password', ''), password):
            flash('Incorrect password', 'danger')
            return redirect(url_for('login'))

        session['username'] = username
        flash('Logged in successfully', 'success')

        next_url = request.args.get('next') or url_for('dashboard')
        return redirect(next_url)

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        name = request.form.get('name', '') or username

        if not username or not password:
            flash('Please complete all fields', 'warning')
            return redirect(url_for('register'))

        users = load_users()

        if username in users:
            flash('Username already exists', 'warning')
            return redirect(url_for('register'))

        users[username] = {
            'password': generate_password_hash(password),
            'name': name
        }

        save_users(users)
        flash('Registration successful — you may now log in', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


# -----------------------
# LOGIN REQUIRED DECORATOR
# -----------------------

def login_required(fn):
    from functools import wraps

    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not get_current_username():
            return redirect(url_for('login', next=request.path))
        return fn(*args, **kwargs)
    return wrapper


# -----------------------
# USER DASHBOARD
# -----------------------

@app.route('/dashboard')
@login_required
def dashboard():
    username = get_current_username()
    users = load_users()
    profile = users.get(username, {})
    return render_template('dashboard.html', profile=profile)


def allowed_file(filename):
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_IMAGE_EXT or ext in ALLOWED_VIDEO_EXT


def save_uploaded_file(file_storage):
    """Save uploaded file to uploads folder and return path relative to static/ (e.g. uploads/images/xxx)."""
    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    if ext in ALLOWED_IMAGE_EXT:
        dest_dir = UPLOAD_IMAGES
        rel_dir = 'uploads/images'
    elif ext in ALLOWED_VIDEO_EXT:
        dest_dir = UPLOAD_VIDEOS
        rel_dir = 'uploads/videos'
    else:
        return None

    # Avoid overwriting: add timestamp
    base, dot, _ = filename.partition('.')
    safe_name = f"{base}_{int(datetime.utcnow().timestamp())}.{ext}"
    dest_path = os.path.join(dest_dir, safe_name)
    file_storage.save(dest_path)
    return f"{rel_dir}/{safe_name}"


@app.route('/create-post', methods=['GET', 'POST'])
@login_required
def create_post():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        excerpt = request.form.get('excerpt', '').strip()
        content = request.form.get('content', '').strip()
        media = request.files.get('media')

        if not title or not content:
            flash('Title and content are required', 'warning')
            return redirect(url_for('create_post'))

        media_path = None
        if media and media.filename:
            if not allowed_file(media.filename):
                flash('Unsupported file type', 'warning')
                return redirect(url_for('create_post'))
            media_path = save_uploaded_file(media)

        # Build new post
        next_id = max((p.get('id', 0) for p in posts), default=0) + 1
        users = load_users()
        username = get_current_username()
        author = users.get(username, {}).get('name', username)
        new_post = {
            'id': next_id,
            'title': title,
            'author': author,
            'date': datetime.utcnow().strftime('%Y-%m-%d'),
            'excerpt': excerpt,
            # legacy templates expect 'image' field; use 'image' for image-type uploads and 'media' otherwise
            'image': media_path if media_path and any(media_path.endswith(ext) for ext in ('.svg', '.png', '.jpg', '.jpeg', '.gif')) else None,
            'media': media_path,
            'content': [content],
            'comments': []
        }
        posts.append(new_post)
        save_posts(posts)
        flash('Post created', 'success')
        return redirect(url_for('post', post_id=next_id))

    return render_template('create_post.html')


@app.route('/post/<int:post_id>/comment', methods=['POST'])
@login_required
def post_comment(post_id: int):
    text = request.form.get('comment', '').strip()
    if not text:
        flash('Comment cannot be empty', 'warning')
        return redirect(url_for('post', post_id=post_id))

    username = get_current_username()
    users = load_users()
    author = users.get(username, {}).get('name', username)

    for p in posts:
        if p.get('id') == post_id:
            comments = p.setdefault('comments', [])
            comments.append({
                'author': author,
                'username': username,
                'text': text,
                'date': datetime.utcnow().strftime('%Y-%m-%d %H:%M')
            })
            save_posts(posts)
            flash('Comment added', 'success')
            return redirect(url_for('post', post_id=post_id))

    abort(404)


# -----------------------
# RUN SERVER
# -----------------------


@app.route('/_debug/users')
def debug_users():
    """Debug endpoint to show stored users (for troubleshooting only)."""
    users = load_users()
    return {
        'users_count': len(users),
        'usernames': list(users.keys()),
        'users_file': USERS_FILE,
        'file_exists': os.path.exists(USERS_FILE)
    }


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
