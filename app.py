from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from pymongo import MongoClient
import random
import os
from datetime import datetime
from bson import ObjectId
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Get SECRET_KEY from environment variable
app.secret_key = os.getenv("SECRET_KEY")
if not app.secret_key:
    raise ValueError("SECRET_KEY environment variable is not set!")

# === MongoDB ===
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise ValueError("MONGO_URI environment variable is not set!")

client = MongoClient(MONGO_URI)
db = client["saudi_nlp_reviews"]
raw = db["health_app_reviews"]
annotated = db["health_app_reviews_annotated"]

# === Flask-Login ===
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


class User(UserMixin):
    pass


@login_manager.user_loader
def load_user(user_id):
    return User() if user_id == "shared_user" else None


# === Routes ===

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Get credentials from environment variables
        LOGIN_USERNAME = os.getenv("LOGIN_USERNAME", "annotator")
        LOGIN_PASSWORD = os.getenv("LOGIN_PASSWORD", "saudi2025")

        if username == LOGIN_USERNAME and password == LOGIN_PASSWORD:
            user = User()
            user.id = "shared_user"
            login_user(user)
            flash("تم تسجيل الدخول بنجاح! الآن اكتب اسمك وابدأ العمل", "success")
            return redirect(url_for("index"))
        else:
            flash("اسم المستخدم أو كلمة المرور غير صحيحة", "danger")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("تم تسجيل الخروج", "info")
    return redirect(url_for("login"))


@app.route("/")
@login_required
def index():
    return render_template("index.html")


@app.route("/get-review")
@login_required
def get_review():
    # Get all annotated IDs to exclude them
    annotated_ids = set(str(doc["original_id"]) for doc in annotated.find({}, {"original_id": 1}))

    # Find reviews that haven't been annotated yet
    pipeline = [
        {"$match": {"annotated": {"$ne": True}}},
        {"$sample": {"size": 50}}
    ]
    candidates = list(raw.aggregate(pipeline))

    # Filter out any that are already in annotated collection
    candidates = [r for r in candidates if str(r["_id"]) not in annotated_ids]

    if not candidates:
        return jsonify({"status": "finished", "message": "All reviews are annotated!"})

    review = random.choice(candidates)
    return jsonify({
        "id": str(review["_id"]),
        "text": review.get("cleaned_content", "")
    })


@app.route("/submit", methods=["POST"])
@login_required
def submit():
    data = request.json
    review_id = data["id"]
    text_content = data.get("text", "").strip()
    sentiment = data["sentiment"]
    dialect = data["dialect"]
    topic = data["topic"]
    annotator = data.get("annotator", "anonymous").strip() or "anonymous"

    # Prevent empty text from being saved
    if not text_content:
        return jsonify({
            "status": "error",
            "message": "Cannot save empty review. Please load a new review."
        })

    # Check if this review was already annotated (race condition protection)
    existing = annotated.find_one({"original_id": review_id})
    if existing:
        return jsonify({
            "status": "error",
            "message": "This review was already annotated by another user!"
        })

    # Insert the annotation
    annotated.insert_one({
        "original_id": review_id,
        "cleaned_content": text_content,
        "sentiment": sentiment,
        "dialect": dialect,
        "topic": topic,
        "annotator": annotator,
        "annotated_at": datetime.utcnow()
    })

    # Mark as annotated in the raw collection
    raw.update_one(
        {"_id": ObjectId(review_id)},
        {"$set": {"annotated": True}}
    )

    return jsonify({"status": "success"})


@app.route("/get-count")
@login_required
def get_count():
    annotator = request.args.get("annotator", "anonymous")
    count = annotated.count_documents({"annotator": annotator})
    return jsonify({"count": count})


@app.route("/get-progress")
@login_required
def get_progress():
    total_reviews = raw.count_documents({})
    annotated_reviews = raw.count_documents({"annotated": True})
    remaining = total_reviews - annotated_reviews
    percentage = (annotated_reviews / total_reviews * 100) if total_reviews > 0 else 0
    return jsonify({
        "total": total_reviews,
        "annotated": annotated_reviews,
        "remaining": remaining,
        "percentage": round(percentage, 1)
    })


if __name__ == "__main__":
    # Get port from environment variable (Render.com sets this automatically)
    port = int(os.getenv("PORT", 5000))
    print("=" * 60)
    print("🔒 Annotation Platform - Secure Mode")
    print("=" * 60)
    print(f"Server running on http://127.0.0.1:{port}/login")
    print("Login credentials are loaded from environment variables")
    print("=" * 60)
    app.run(host="0.0.0.0", port=port, debug=False)