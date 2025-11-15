from app import app
import json, os

USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
POSTS_FILE = os.path.join(os.path.dirname(__file__), 'posts.json')

with open(USERS_FILE, 'w', encoding='utf-8') as f:
    f.write('{}')
with open(POSTS_FILE, 'w', encoding='utf-8') as f:
    f.write('[]')

c = app.test_client()
c.post('/register', data={'username': 'test', 'password': 'pass1234', 'name': 'Test'})
c.post('/login', data={'username': 'test', 'password': 'pass1234'}, follow_redirects=True)
r = c.post('/create-post', data={'title': 'Test', 'excerpt': 'x', 'content': 'body'}, follow_redirects=True)
print('Create post:', r.status_code)

routes_to_test = ['/', '/blog', '/post/1', '/dashboard', '/create-post']
for route in routes_to_test:
    try:
        r = c.get(route)
        print(f'{route}: {r.status_code}')
    except Exception as e:
        import traceback
        print(f'ERROR on {route}:')
        traceback.print_exc()
