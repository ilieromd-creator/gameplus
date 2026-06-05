import requests

s = requests.Session()

# Get the login page to fetch CSRF token if needed, or just bypass it if we can
r = s.get('http://127.0.0.1:5005/auth/login')
# We need CSRF token. Let's just use the app context to simulate a request.
