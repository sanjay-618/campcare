from flask import Flask, render_template, request, redirect, url_for, session, flash
from pathlib import Path
import json, uuid
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

UPLOAD_DIR = BASE_DIR / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.secret_key = "campus-complaint-system-demo-secret"

USERS_FILE = DATA_DIR / "users.json"
COMPLAINTS_FILE = DATA_DIR / "complaints.json"
CATEGORIES_FILE = DATA_DIR / "categories.json"
FEEDBACK_FILE = DATA_DIR / "feedback.json"


def load_json(path, default):
    if not path.exists():
        path.write_text(json.dumps(default, indent=2), encoding="utf-8")
        return default

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def current_user():
    uid = session.get("user_id")

    if not uid:
        return None

    return next(
        (u for u in load_json(USERS_FILE, []) if u["id"] == uid),
        None
    )


def get_user_by_username(username):
    return next(
        (
            u for u in load_json(USERS_FILE, [])
            if u["username"] == username
        ),
        None
    )


@app.context_processor
def inject_globals():
    return {"current_user": current_user()}


@app.route("/")
def index():
    complaints = load_json(COMPLAINTS_FILE, [])

    stats = {
        "total": len(complaints),
        "resolved": sum(
            c.get("status") == "Resolved"
            for c in complaints
        ),
        "in_progress": sum(
            c.get("status") == "In Progress"
            for c in complaints
        ),
        "pending": sum(
            c.get("status") == "Pending"
            for c in complaints
        ),
    }

    return render_template("index.html", stats=stats)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        user = get_user_by_username(username)

        if not user or user.get("password") != password:
            flash(
                "Invalid username or password.",
                "danger"
            )
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]

        flash(
            f"Welcome back, {user.get('name', 'User')}!",
            "success"
        )

        role = user.get("role")

        if role == "student":
            return redirect(url_for("student_dashboard"))

        if role == "staff":
            return redirect(url_for("staff_dashboard"))

        return redirect(url_for("admin_panel"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():

    categories = load_json(
        CATEGORIES_FILE,
        []
    )

    if request.method == "POST":

        name = request.form.get(
            "name", ""
        ).strip()

        username = request.form.get(
            "username", ""
        ).strip().lower()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm = request.form.get(
            "confirm_password", ""
        )

        register_no = request.form.get(
            "register_no", ""
        ).strip()

        department = request.form.get(
            "department", ""
        ).strip()

        year = request.form.get(
            "year", ""
        ).strip()

        if not all([
            name,
            username,
            email,
            password,
            register_no,
            department,
            year
        ]):
            flash(
                "Please fill in all required fields.",
                "danger"
            )

            return render_template(
                "register.html",
                categories=categories
            )

        if password != confirm:
            flash(
                "Passwords do not match.",
                "danger"
            )

            return render_template(
                "register.html",
                categories=categories
            )

        users = load_json(
            USERS_FILE,
            []
        )

        if any(
            u["username"] == username
            for u in users
        ):
            flash(
                "Username already exists.",
                "danger"
            )

            return render_template(
                "register.html",
                categories=categories
            )

        users.append({
            "id": str(uuid.uuid4()),
            "name": name,
            "username": username,
            "email": email,
            "password": password,
            "role": "student",
            "register_no": register_no,
            "department": department,
            "year": year
        })

        save_json(
            USERS_FILE,
            users
        )

        flash(
            "Registration successful. Please sign in.",
            "success"
        )

        return redirect(url_for("login"))

    return render_template(
        "register.html",
        categories=categories
    )


@app.route("/submit", methods=["GET", "POST"])
def submit_complaint():

    user = current_user()

    if not user or user.get("role") != "student":
        flash(
            "Please sign in as a student first.",
            "danger"
        )

        return redirect(url_for("login"))

    categories = load_json(
        CATEGORIES_FILE,
        []
    )

    if request.method == "POST":

        title = request.form.get(
            "title", ""
        ).strip()

        category = request.form.get(
            "category", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        location = request.form.get(
            "location", ""
        ).strip()

        priority = request.form.get(
            "priority",
            "Medium"
        ).strip()

        if not all([
            title,
            category,
            description,
            location
        ]):
            flash(
                "Please fill in all required fields.",
                "danger"
            )

            return render_template(
                "submit_complaint.html",
                categories=categories
            )

        complaints = load_json(
            COMPLAINTS_FILE,
            []
        )

        complaint_id = (
            "CMP-"
            + datetime.now().strftime("%Y%m%d")
            + "-"
            + str(uuid.uuid4())[:6].upper()
        )

        complaints.append({
            "id": complaint_id,
            "title": title,
            "category": category,
            "description": description,
            "location": location,
            "priority": priority,
            "status": "Pending",
            "student_id": user["id"],
            "student_name": user["name"],
            "created_at": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),
            "updated_at": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),
            "staff_note": ""
        })

        save_json(
            COMPLAINTS_FILE,
            complaints
        )

        flash(
            f"Complaint submitted successfully: {complaint_id}",
            "success"
        )

        return redirect(
            url_for("student_dashboard")
        )

    return render_template(
        "submit_complaint.html",
        categories=categories
    )


@app.route("/student")
def student_dashboard():

    user = current_user()

    if not user or user.get("role") != "student":
        return redirect(url_for("login"))

    complaints = [
        c
        for c in load_json(
            COMPLAINTS_FILE,
            []
        )
        if c.get("student_id") == user["id"]
    ]

    return render_template(
        "student_dashboard.html",
        complaints=complaints
    )


# =========================================================
# FEEDBACK FEATURE
# =========================================================

@app.route("/feedback", methods=["GET", "POST"])
def feedback():

    user = current_user()

    # Only logged-in students can submit feedback
    if not user or user.get("role") != "student":
        flash(
            "Please sign in as a student first.",
            "danger"
        )

        return redirect(url_for("login"))

    # Handle feedback submission
    if request.method == "POST":

        rating = request.form.get(
            "rating",
            ""
        ).strip()

        message = request.form.get(
            "message",
            ""
        ).strip()

        complaint_id = request.form.get(
            "complaint_id",
            ""
        ).strip().upper()

        # Validate rating
        try:
            rating = int(rating)
        except (ValueError, TypeError):
            rating = 0

        if rating < 1 or rating > 5:
            flash(
                "Please select a rating between 1 and 5.",
                "danger"
            )

            return render_template(
                "feedback.html"
            )

        # Validate message
        if not message:
            flash(
                "Please enter your feedback.",
                "danger"
            )

            return render_template(
                "feedback.html"
            )

        # If complaint ID is provided,
        # verify that it belongs to this student.
        if complaint_id:

            complaints = load_json(
                COMPLAINTS_FILE,
                []
            )

            complaint = next(
                (
                    c for c in complaints
                    if c.get("id", "").upper()
                    == complaint_id
                ),
                None
            )

            if not complaint:
                flash(
                    "Complaint ID not found.",
                    "danger"
                )

                return render_template(
                    "feedback.html"
                )

            if complaint.get("student_id") != user["id"]:
                flash(
                    "You can only give feedback for your own complaint.",
                    "danger"
                )

                return render_template(
                    "feedback.html"
                )

        # Load existing feedback
        feedback_list = load_json(
            FEEDBACK_FILE,
            []
        )

        # Create feedback entry
        feedback_id = (
            "FDB-"
            + datetime.now().strftime("%Y%m%d")
            + "-"
            + str(uuid.uuid4())[:6].upper()
        )

        feedback_list.append({
            "id": feedback_id,
            "student_id": user["id"],
            "student_name": user["name"],
            "rating": rating,
            "message": message,
            "complaint_id": complaint_id,
            "created_at": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            )
        })

        # Save feedback
        save_json(
            FEEDBACK_FILE,
            feedback_list
        )

        flash(
            "Thank you! Your feedback has been submitted successfully.",
            "success"
        )

        return redirect(
            url_for("student_dashboard")
        )

    return render_template(
        "feedback.html"
    )


# =========================================================
# COMPLAINT TRACKING
# =========================================================

@app.route("/track")
def track_complaint():

    user = current_user()

    if not user:
        return redirect(url_for("login"))

    q = request.args.get(
        "id",
        ""
    ).strip().upper()

    complaints = load_json(
        COMPLAINTS_FILE,
        []
    )

    result = (
        next(
            (
                c for c in complaints
                if c["id"].upper() == q
            ),
            None
        )
        if q
        else None
    )

    if (
        result
        and user.get("role") == "student"
        and result.get("student_id") != user["id"]
    ):
        result = None

    return render_template(
        "track_complaint.html",
        complaint=result,
        query=q
    )


# =========================================================
# STAFF DASHBOARD
# =========================================================

@app.route("/staff")
def staff_dashboard():

    user = current_user()

    if not user or user.get("role") not in (
        "staff",
        "admin"
    ):
        return redirect(url_for("login"))

    complaints = load_json(
        COMPLAINTS_FILE,
        []
    )

    return render_template(
        "staff_dashboard.html",
        complaints=complaints
    )


@app.route(
    "/staff/update/<complaint_id>",
    methods=["POST"]
)
def update_complaint(complaint_id):

    user = current_user()

    if not user or user.get("role") not in (
        "staff",
        "admin"
    ):
        return redirect(url_for("login"))

    complaints = load_json(
        COMPLAINTS_FILE,
        []
    )

    complaint = next(
        (
            c for c in complaints
            if c["id"] == complaint_id
        ),
        None
    )

    if complaint:

        complaint["status"] = request.form.get(
            "status",
            "Pending"
        )

        complaint["staff_note"] = request.form.get(
            "staff_note",
            ""
        ).strip()

        complaint["updated_at"] = datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )

        save_json(
            COMPLAINTS_FILE,
            complaints
        )

        flash(
            "Complaint updated successfully.",
            "success"
        )

    return redirect(
        url_for("staff_dashboard")
    )


# =========================================================
# ADMIN PANEL
# =========================================================

@app.route("/admin")
def admin_panel():

    user = current_user()

    if not user or user.get("role") != "admin":
        return redirect(url_for("login"))

    users = load_json(
        USERS_FILE,
        []
    )

    complaints = load_json(
        COMPLAINTS_FILE,
        []
    )

    return render_template(
        "admin_panel.html",
        users=users,
        complaints=complaints
    )


if __name__ == "__main__":
    app.run(debug=True)
