from flask import Flask, request, jsonify, redirect
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required
)
import random
import string
import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

# -----------------------------
# LOAD ENV
# -----------------------------
print("Loading .env...")
load_dotenv()

app = Flask(__name__)
CORS(app)

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
jwt = JWTManager(app)

# -----------------------------
# GEMINI SETUP
# -----------------------------
print("Connecting to Gemini...")

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.0-flash"
)

print("Gemini connected successfully!")

# -----------------------------
# FILE STORAGE
# -----------------------------
USERS_FILE = "users.json"
URLS_FILE = "urls.json"

if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump([], f)

if not os.path.exists(URLS_FILE):
    with open(URLS_FILE, "w") as f:
        json.dump([], f)

print("Storage ready!")

# -----------------------------
# HELPERS
# -----------------------------
def random_code(length=6):
    return ''.join(
        random.choices(
            string.ascii_letters +
            string.digits,
            k=length
        )
    )


def load_users():
    with open(USERS_FILE, "r") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


def load_urls():
    with open(URLS_FILE, "r") as f:
        return json.load(f)


def save_urls(urls):
    with open(URLS_FILE, "w") as f:
        json.dump(urls, f, indent=2)



def ai_suggest_slug(url):
    prompt = f"""
    Suggest a short custom slug
    for this URL:

    {url}

    Return only slug.
    """

    try:
        response = model.generate_content(prompt)
        return (
            response.text
            .strip()
            .replace(" ", "-")
            .lower()
        )
    
    except Exception as e:
        print("Gemini slug error:", e)
    return random_code()

def ai_url_check(url):
    prompt = f"""
    Check if this URL looks
    suspicious or malicious.

    URL: {url}

    Answer in one short line.
    """

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print("Gemini safety error:", e)
    return "Could not analyze."


# -----------------------------
# ROUTES
# -----------------------------
@app.route("/")
def home():
    return "AI Smart URL Shortener Running!"


# -------- REGISTER ----------
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data["username"]
    password = data["password"]

    users = load_users()

    for user in users:
        if user["username"] == username:
            return jsonify({
                "error": "User already exists"
            })

    users.append({
        "username": username,
        "password": password
    })

    save_users(users)

    return jsonify({
        "message": "User registered"
    })


# -------- LOGIN ----------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data["username"]
    password = data["password"]

    users = load_users()

    for user in users:
        if (
            user["username"] == username
            and user["password"] == password
        ):
            token = create_access_token(
                identity=username
            )

            return jsonify({
                "access_token": token
            })

    return jsonify({
        "error": "Invalid credentials"
    })


# -------- SHORTEN ----------
@app.route("/shorten", methods=["POST"])
@jwt_required()
def shorten():
    data = request.json
    long_url = data["url"]

    slug = ai_suggest_slug(long_url)
    safety = ai_url_check(long_url)

    urls = load_urls()

    urls.append({
        "original_url": long_url,
        "short_code": slug,
        "clicks": 0
    })

    save_urls(urls)

    short_url = (
        "http://127.0.0.1:5000/"
        + slug
    )

    return jsonify({
        "short_url": short_url,
        "ai_safety": safety
    })


# -------- REDIRECT ----------
@app.route("/<slug>")
def go(slug):
    urls = load_urls()

    for url in urls:
        if url["short_code"] == slug:
            url["clicks"] += 1
            save_urls(urls)
            return redirect(
                url["original_url"]
            )

    return "URL not found"


# -------- ANALYTICS ----------
@app.route("/analytics")
@jwt_required()
def analytics():
    urls = load_urls()

    return jsonify(urls)


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    print("Starting Flask app...")
    app.run(debug=True)