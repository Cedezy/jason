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

# Register
print('1. Registering user...')
r = c.post('/register', data={'username': 'testuser', 'password': 'pass1234', 'name': 'Test User'})
print(f'   Register response: {r.status_code}')

# Check users.json
with open(USERS_FILE, 'r', encoding='utf-8') as f:
    users = json.load(f)
print(f'   Users in file: {list(users.keys())}')

# Login first time
print('2. Login first time...')
r = c.post('/login', data={'username': 'testuser', 'password': 'pass1234'}, follow_redirects=True)
print(f'   Login response: {r.status_code}')

# Logout
print('3. Logout...')
r = c.get('/logout', follow_redirects=True)
print(f'   Logout response: {r.status_code}')

# Check users.json still has the user
with open(USERS_FILE, 'r', encoding='utf-8') as f:
    users = json.load(f)
print(f'   Users still in file: {list(users.keys())}')

# Login second time
print('4. Login second time...')
r = c.post('/login', data={'username': 'testuser', 'password': 'pass1234'}, follow_redirects=True)
print(f'   Login response: {r.status_code}')

# Check for error message in response
if 'Unknown username' in r.data.decode():
    print('   ERROR: "Unknown username" found in response!')
elif 'Logged in successfully' in r.data.decode():
    print('   SUCCESS: "Logged in successfully" found')
else:
    print('   Response snippet:', r.data.decode()[:200])
