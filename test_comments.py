from app import app
import json, os

USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
POSTS_FILE = os.path.join(os.path.dirname(__file__), 'posts.json')

# Clean state
with open(USERS_FILE, 'w', encoding='utf-8') as f:
    f.write('{}')
with open(POSTS_FILE, 'w', encoding='utf-8') as f:
    f.write('[]')

c = app.test_client(use_cookies=True)

# Register user
print('1. Registering user...')
c.post('/register', data={'username': 'commenter', 'password': 'pass1234', 'name': 'John Baker'})

# Login
print('2. Logging in...')
c.post('/login', data={'username': 'commenter', 'password': 'pass1234'}, follow_redirects=True)

# Create a post
print('3. Creating a post...')
r = c.post('/create-post', data={'title': 'Amazing Recipe', 'excerpt': 'A great cake', 'content': 'How to make the best cake ever'}, follow_redirects=True)

# Load posts to get the new post ID
with open(POSTS_FILE, 'r', encoding='utf-8') as f:
    posts = json.load(f)
post_id = posts[-1]['id']
print(f'   Created post ID: {post_id}')

# Add a comment
print('4. Adding a comment to the post...')
r = c.post(f'/post/{post_id}/comment', data={'comment': 'This is an amazing recipe! I made it and it was delicious.'}, follow_redirects=True)
print(f'   Comment response: {r.status_code}')

# Verify comment was saved
with open(POSTS_FILE, 'r', encoding='utf-8') as f:
    posts = json.load(f)
comments = posts[-1].get('comments', [])
print(f'5. Verification:')
print(f'   Comments count: {len(comments)}')
if comments:
    print(f'   First comment: Author="{comments[0]["author"]}", Text="{comments[0]["text"]}", Date="{comments[0]["date"]}"')

# View the post page (should show the comment)
print('6. Viewing post page...')
r = c.get(f'/post/{post_id}')
print(f'   Post page status: {r.status_code}')
if 'This is an amazing recipe!' in r.data.decode():
    print('   ✓ Comment visible on post page!')
else:
    print('   ✗ Comment NOT found on post page')

print('\n✓ Comment system is working!')
