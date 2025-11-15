# Simple smoke test for auth flows using Flask test client
from app import app
import json, os

# Ensure we start from a clean users.json for the smoke test
USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
with open(USERS_FILE, 'w', encoding='utf-8') as f:
    f.write('{}')

client = app.test_client()

def check_get(path):
    r = client.get(path)
    print(f'GET {path} ->', r.status_code)
    return r

def check_post(path, data, follow=False):
    r = client.post(path, data=data, follow_redirects=follow)
    print(f'POST {path} ->', r.status_code)
    return r

print('\nStarting auth smoke test')
check_get('/')
check_get('/login')
check_get('/register')

username = 'smoketest'
password = 'Secret123!'

# Register (expect redirect to login)
r = client.post('/register', data={'username': username, 'password': password, 'name': 'Smoke Tester'}, follow_redirects=False)
print('Register redirect?', r.status_code in (301,302))

# Confirm user file now contains the new user
with open(USERS_FILE, 'r', encoding='utf-8') as f:
    users = json.load(f)
print('User saved?', username in users)

# Login
r = client.post('/login', data={'username': username, 'password': password}, follow_redirects=True)
print('Login final status (after redirects):', r.status_code)
print('\nSnippet of page after login:')
print(r.data.decode()[:400])

# Access dashboard
r = client.get('/dashboard')
print('\nGET /dashboard ->', r.status_code)
print('Dashboard page snippet:')
print(r.data.decode()[:400])

print('\nAuth smoke test complete')
