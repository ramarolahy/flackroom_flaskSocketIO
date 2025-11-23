# Flackroom
+ By: Mbinintsoa 'Ram' Ramarolahy

# Website description
Flack is a chatroom where users can have live chatting, open and join channels, start private
channels between other users.


# Website Structure
```markdown
project1-ramarolahy
|    
├── app
|   |
|   ├── home
|   |   ├── __init__.py
|   |   └── views.py
|   ├── static
|   |   ├── css
|   |   |   └── styles.css
|   |   ├── img
|   |   |   ├── flack-logo.svg
|   |   |   ├── logo-flask.svg
|   |   |   └── user.svg
|   |   └── js
|   |      └── app.js
|   ├── templates
|   |   ├── home
|   |   |   └── flackroom.html
|   |   ├── includes
|   |   |   └── head.html
|   |   └── base.html
|   └── __init__.py
|
├── instance/
├── .gitignore
├── config.py
├── README.md
├── requirements.txt
└── run.py
```

<h3>Packages used</h3>
See requirements.txt

<h3>Recent Improvements</h3>
This project has been enhanced with the following improvements:

**Security Enhancements:**
- ✅ Added input sanitization to prevent XSS attacks
- ✅ Moved SECRET_KEY to environment variables (see .env.example)
- ✅ Added validation for all socket event handlers

**Code Quality:**
- ✅ Fixed timestamp bug - timestamps now generate per message instead of at startup
- ✅ Added comprehensive error handling for all socket events
- ✅ Refactored JavaScript to eliminate code duplication
- ✅ Replaced magic numbers with named constants
- ✅ Added detailed comments explaining global state limitations

**Production Readiness Notes:**
- ⚠️ Global state (in-memory storage) is NOT suitable for production
- 📝 For production, migrate to Redis + database (PostgreSQL/MongoDB)
- 📝 See comments in run.py for detailed migration guidance

<h3>Setup Instructions</h3>

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment (optional):**
   ```bash
   cp .env.example .env
   # Edit .env and set your SECRET_KEY
   ```

3. **Run the application:**
   ```bash
   python run.py
   ```

<h3>Other notes</h3>
+ Local storage is used to store flackername and channels joined by the user, so using two different browsers for testing
is ideal (eg Chrome and Opera)
+ As authentication is not enabled, please make sure to use the same username.



