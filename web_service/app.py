# web_service/app.py
from flask import Flask
from web_service.routes import faculty_bp

app = Flask(__name__)
app.secret_key = "development_secret_key" # Needed for flash messages

# Register the faculty routes
app.register_blueprint(faculty_bp)

if __name__ == "__main__":
    app.run(port=5000, debug=True)