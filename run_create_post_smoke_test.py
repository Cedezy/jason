# Smoke test: register, login, create post with file upload via Flask test client
from app import app
import json, os
from io import BytesIO

USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
POSTS_FILE = os.path.join(os.path.dirname(__file__), 'posts.json')

# Clean state
with open(USERS_FILE, 'w', encoding='utf-8') as f:
    f.write('{}')
with open(POSTS_FILE, 'w', encoding='utf-8') as f:
    f.write('[]')

client = app.test_client()

# Register
r = client.post('/register', data={'username': 'author1', 'password': 'pass1234', 'name': 'Author One'}, follow_redirects=True)
print('register', r.status_code)

# Login
r = client.post('/login', data={'username': 'author1', 'password': 'pass1234'}, follow_redirects=True)
print('login', r.status_code)

# Create a tiny PNG-like file (not a real valid image but for save) - use minimal PNG header
png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100
file_storage = (BytesIO(png_bytes), 'test.png')

data = {
    'title': 'Uploaded Post',
    'excerpt': 'post created via test',
    'content': 'Hello from test upload'
}

r = client.post('/create-post', data={**data, 'media': file_storage}, content_type='multipart/form-data', follow_redirects=True)
print('create-post', r.status_code)

# Check posts.json
with open(POSTS_FILE, 'r', encoding='utf-8') as f:
    posts = json.load(f)
print('posts count', len(posts))
if posts:
    print('latest media:', posts[-1].get('media'))

print('done')
