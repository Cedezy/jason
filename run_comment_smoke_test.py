# Smoke test: register, login, create a post, add a comment
from app import app
import json, os
from io import BytesIO

USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
POSTS_FILE = os.path.join(os.path.dirname(__file__), 'posts.json')

# Reset data to known state
with open(USERS_FILE, 'w', encoding='utf-8') as f:
    f.write('{}')
with open(POSTS_FILE, 'w', encoding='utf-8') as f:
    f.write('[]')

client = app.test_client()

# Register and login
client.post('/register', data={'username': 'commenter', 'password': 'pass1234', 'name': 'Commenter One'})
client.post('/login', data={'username': 'commenter', 'password': 'pass1234'}, follow_redirects=True)

# Create a post
r = client.post('/create-post', data={'title': 'Commentable Post', 'excerpt': 'x', 'content': 'post body'}, follow_redirects=True)
print('create-post', r.status_code)

# Load posts to get id
with open(POSTS_FILE, 'r', encoding='utf-8') as f:
    posts = json.load(f)
print('posts count', len(posts))
post_id = posts[-1]['id']

# Add a comment
r = client.post(f'/post/{post_id}/comment', data={'comment': 'Great post!'}, follow_redirects=True)
print('post comment', r.status_code)

# Verify comment saved
with open(POSTS_FILE, 'r', encoding='utf-8') as f:
    posts = json.load(f)
print('comments on post:', len(posts[-1].get('comments', [])))
print('latest comment:', posts[-1].get('comments', [])[-1])
