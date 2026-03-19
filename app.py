from flask import Flask
from database import init_db
from routes.auth import auth_bp
from routes.reservations import reservations_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = 'pale-restaurant-secret-key-2026'

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(reservations_bp, url_prefix='/reservations')

if __name__ == '__main__':
    init_db()
    print("Server running at http://127.0.0.1:5000")
    app.run(debug=True)
# ```

# ---

# ### Your final folder structure should look like this:
# ```
# restaurant-api/
# ├── app.py              ✅
# ├── database.py         ✅
# ├── auth_utils.py       ✅
# ├── restaurant.db       ✅
# └── routes/
#     ├── __init__.py     ✅
#     ├── auth.py         ✅
#     └── reservations.py ✅