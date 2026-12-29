
from flask import Flask, jsonify, send_from_directory, request, session
from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)

app.secret_key = "change-this-to-a-long-random-secret"

FRONTEND_FOLDER = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "frontend")
)


# ==============================
# FRONTEND PAGES
# ==============================

@app.route("/")
def home():
    return send_from_directory(FRONTEND_FOLDER, "index.html")


@app.route("/style.css")
def css():
    return send_from_directory(FRONTEND_FOLDER, "style.css")


@app.route("/script.js")
def javascript():
    return send_from_directory(FRONTEND_FOLDER, "script.js")


@app.route("/register.html")
def register_page():
    return send_from_directory(FRONTEND_FOLDER, "register.html")


@app.route("/register.js")
def register_javascript():
    return send_from_directory(FRONTEND_FOLDER, "register.js")


@app.route("/login.html")
def login_page():
    return send_from_directory(FRONTEND_FOLDER, "login.html")


@app.route("/login.js")
def login_javascript():
    return send_from_directory(FRONTEND_FOLDER, "login.js")


@app.route("/dashboard.html")
def dashboard_page():
    return send_from_directory(FRONTEND_FOLDER, "dashboard.html")


# Student Dashboard CSS
@app.route("/dashboard.css")
def dashboard_css():
    return send_from_directory(FRONTEND_FOLDER, "dashboard.css")


@app.route("/dashboard.js")
def dashboard_javascript():
    return send_from_directory(FRONTEND_FOLDER, "dashboard.js")


# ==============================
# INTERNSHIP FRONTEND PAGES
# ==============================

@app.route("/internships")
def internships_page():
    return send_from_directory(FRONTEND_FOLDER, "internships.html")


@app.route("/internships.js")
def internships_javascript():
    return send_from_directory(FRONTEND_FOLDER, "internships.js")


@app.route("/internships.css")
def internships_css():
    return send_from_directory(FRONTEND_FOLDER, "internships.css")


# ==============================
# GET ALL INTERNSHIPS API
# ==============================

@app.route("/api/internships")
def get_internships():

    connection = get_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, title, company, location,
                   skills_required, stipend, duration,
                   description
            FROM internships
        """)

        internships = cursor.fetchall()

        return jsonify(internships)

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==============================
# GET INDIVIDUAL INTERNSHIP
# ==============================

@app.route("/api/internships/<int:internship_id>")
def internship_details(internship_id):

    connection = get_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM internships WHERE id = %s",
            (internship_id,)
        )

        internship = cursor.fetchone()

        if internship is None:
            return jsonify({"error": "Internship not found"}), 404

        return jsonify(internship)

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==============================
# RECOMMENDED INTERNSHIPS API
# ==============================

@app.route("/api/recommended-internships")
def recommended_internships():

    if "student_id" not in session:
        return jsonify({
            "success": False,
            "message": "Please login first."
        }), 401

    connection = get_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT skills
            FROM students
            WHERE id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if student is None:
            return jsonify({
                "success": False,
                "message": "Student not found."
            }), 404

        student_skills = {
            skill.strip().lower()
            for skill in (student["skills"] or "").replace(";", ",").split(",")
            if skill.strip()
        }

        cursor.execute("""
            SELECT id, title, company, location,
                   skills_required, stipend, duration,
                   description
            FROM internships
        """)

        internships = cursor.fetchall()

        recommendations = []

        for internship in internships:

            required_skills = {
                skill.strip().lower()
                for skill in (
                    internship["skills_required"] or ""
                ).replace(";", ",").split(",")
                if skill.strip()
            }

            matched_skills = student_skills.intersection(
                required_skills
            )

            if required_skills:
                percentage = round(
                    len(matched_skills) /
                    len(required_skills) * 100
                )
            else:
                percentage = 0

            internship["matched_skills"] = sorted(matched_skills)
            internship["matching_percentage"] = percentage

            recommendations.append(internship)

        recommendations.sort(
            key=lambda item: item["matching_percentage"],
            reverse=True
        )

        return jsonify({
            "success": True,
            "internships": recommendations
        })

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==============================
# STUDENT REGISTRATION
# ==============================

@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    college = data.get("college", "").strip()

    if not name or not email or not password:
        return jsonify({
            "success": False,
            "message": "Please fill all required fields."
        }), 400

    if len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 8 characters."
        }), 400

    connection = get_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM students WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            return jsonify({
                "success": False,
                "message": "Email already registered."
            }), 409

        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO students (name, email, password, college)
            VALUES (%s, %s, %s, %s)
        """, (name, email, hashed_password, college))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Registration successful! Please login."
        }), 201

    except Exception as error:
        connection.rollback()

        return jsonify({
            "success": False,
            "message": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==============================
# STUDENT LOGIN
# ==============================

@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Enter email and password."
        }), 400

    connection = get_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM students WHERE email = %s",
            (email,)
        )

        student = cursor.fetchone()

        if student and check_password_hash(
            student["password"], password
        ):

            session["student_id"] = student["id"]
            session["student_name"] = student["name"]

            return jsonify({
                "success": True,
                "message": "Login successful!",
                "name": student["name"]
            })

        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==============================
# STUDENT PROFILE
# ==============================

@app.route("/api/profile")
def profile():

    if "student_id" not in session:
        return jsonify({
            "logged_in": False,
            "message": "Please login first."
        }), 401

    connection = get_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, name, email, college, skills
            FROM students
            WHERE id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if student is None:
            session.clear()

            return jsonify({
                "logged_in": False,
                "message": "Student not found."
            }), 404

        return jsonify({
            "logged_in": True,
            "student": student,
            "student_id": student["id"],
            "name": student["name"]
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==============================
# UPDATE STUDENT SKILLS
# ==============================

@app.route("/api/update-skills", methods=["POST"])
def update_skills():

    if "student_id" not in session:
        return jsonify({
            "success": False,
            "message": "Please login first."
        }), 401

    data = request.get_json(silent=True) or {}
    skills = data.get("skills", "").strip()

    connection = get_connection()

    if connection is None:
        return jsonify({
            "success": False,
            "message": "Database connection failed."
        }), 500

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE students
            SET skills = %s
            WHERE id = %s
        """, (skills, session["student_id"]))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Skills updated successfully!"
        })

    except Exception as error:
        connection.rollback()

        return jsonify({
            "success": False,
            "message": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==============================
# STUDENT LOGOUT
# ==============================

@app.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logged out successfully."
    })


# ==============================
# APPLY FOR AN INTERNSHIP
# ==============================

@app.route("/api/apply/<int:internship_id>", methods=["POST"])
def apply_internship(internship_id):

    if "student_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    student_id = session["student_id"]

    connection = get_connection()

    if connection is None:
        return jsonify({"message": "Database connection failed"}), 500

    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT id FROM internships WHERE id = %s",
            (internship_id,)
        )

        internship = cursor.fetchone()

        if not internship:
            return jsonify({"message": "Internship not found"}), 404

        cursor.execute("""
            SELECT id FROM applications
            WHERE student_id = %s AND internship_id = %s
        """, (student_id, internship_id))

        existing = cursor.fetchone()

        if existing:
            return jsonify({
                "message": "You have already applied for this internship"
            }), 409

        cursor.execute("""
            INSERT INTO applications
            (student_id, internship_id, status)
            VALUES (%s, %s, 'Pending')
        """, (student_id, internship_id))

        connection.commit()

        return jsonify({
            "message": "Application submitted successfully!"
        }), 201

    except Exception as error:
        connection.rollback()
        print("Application error:", error)

        return jsonify({
            "message": "Something went wrong"
        }), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# MY APPLICATIONS PAGE
# ==============================

@app.route("/my-applications")
def my_applications_page():
    return send_from_directory(FRONTEND_FOLDER, "my-applications.html")


@app.route("/my-applications.js")
def my_applications_js():
    return send_from_directory(FRONTEND_FOLDER, "my-applications.js")


@app.route("/api/my-applications")
def get_my_applications():

    if "student_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    student_id = session["student_id"]

    connection = get_connection()

    if connection is None:
        return jsonify({"message": "Database connection failed"}), 500

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                applications.id,
                internships.title,
                internships.company,
                internships.location,
                applications.status,
                applications.applied_date
            FROM applications
            JOIN internships
                ON applications.internship_id = internships.id
            WHERE applications.student_id = %s
            ORDER BY applications.applied_date DESC
        """, (student_id,))

        applications = cursor.fetchall()

        return jsonify({"applications": applications})

    except Exception as error:
        print("My Applications Error:", error)
        return jsonify({"message": "Unable to load applications"}), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# ADMIN LOGIN
# ==============================

@app.route("/admin-login")
def admin_login_page():
    return send_from_directory(FRONTEND_FOLDER, "admin-login.html")


@app.route("/admin-login.js")
def admin_login_js():
    return send_from_directory(FRONTEND_FOLDER, "admin-login.js")


@app.route("/api/admin-login", methods=["POST"])
def admin_login():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    connection = get_connection()

    if connection is None:
        return jsonify({"message": "Database connection failed"}), 500

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM admins WHERE username = %s",
            (username,)
        )

        admin = cursor.fetchone()

        if admin and check_password_hash(admin["password"], password):

            session["admin_id"] = admin["id"]
            session["admin_username"] = admin["username"]

            return jsonify({
                "message": "Admin login successful!"
            }), 200

        return jsonify({
            "message": "Invalid username or password"
        }), 401

    except Exception as error:
        print("Admin login error:", error)
        return jsonify({"message": "Something went wrong"}), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# ADMIN DASHBOARD
# ==============================

@app.route("/admin-dashboard")
def admin_dashboard():

    if "admin_id" not in session:
        return jsonify({"message": "Please login as admin first"}), 401

    return send_from_directory(FRONTEND_FOLDER, "admin-dashboard.html")


@app.route("/admin-dashboard.js")
def admin_dashboard_js():

    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(FRONTEND_FOLDER, "admin-dashboard.js")


@app.route("/api/admin-logout", methods=["POST"])
def admin_logout():

    session.pop("admin_id", None)
    session.pop("admin_username", None)

    return jsonify({
        "message": "Admin logged out successfully"
    })


@app.route("/admin-dashboard.css")
def admin_dashboard_css():
    return send_from_directory(FRONTEND_FOLDER, "admin-dashboard.css")


# ==============================
# ADMIN STUDENTS
# ==============================

@app.route("/admin-students")
def admin_students_page():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(FRONTEND_FOLDER, "admin-students.html")


@app.route("/admin-students.css")
def admin_students_css():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(FRONTEND_FOLDER, "admin-students.css")


@app.route("/admin-students.js")
def admin_students_js():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(FRONTEND_FOLDER, "admin-students.js")


@app.route("/api/admin/students")
def get_all_students():
    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, name, email, college, skills
            FROM students
            ORDER BY id DESC
        """)

        students = cursor.fetchall()

        return jsonify({
            "students": students,
            "total": len(students)
        })

    except Exception as e:
        print("Error loading students:", e)
        return jsonify({"message": "Unable to load students"}), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# ADMIN INTERNSHIPS
# ==============================

@app.route("/admin-internships")
def admin_internships_page():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(FRONTEND_FOLDER, "admin-internships.html")


@app.route("/admin-internships.css")
def admin_internships_css():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(FRONTEND_FOLDER, "admin-internships.css")


@app.route("/admin-internships.js")
def admin_internships_js():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(FRONTEND_FOLDER, "admin-internships.js")


@app.route("/api/admin/internships", methods=["GET"])
def admin_get_internships():
    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, title, company, location, skills_required,
                   stipend, duration, description
            FROM internships
            ORDER BY id DESC
        """)

        internships = cursor.fetchall()

        return jsonify({"internships": internships})

    except Exception as e:
        print("Error loading internships:", e)
        return jsonify({"message": "Unable to load internships"}), 500

    finally:
        cursor.close()
        connection.close()


@app.route("/api/admin/internships", methods=["POST"])
def admin_add_internship():
    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    company = data.get("company", "").strip()
    location = data.get("location", "").strip()
    skills = data.get("skills_required", "").strip()
    stipend = data.get("stipend", "").strip()
    duration = data.get("duration", "").strip()
    description = data.get("description", "").strip()

    if not all([title, company, location, skills, stipend, duration, description]):
        return jsonify({"message": "Please fill in all fields"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO internships
            (title, company, location, skills_required,
             stipend, duration, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (title, company, location, skills, stipend, duration, description))

        connection.commit()

        return jsonify({"message": "Internship added successfully"})

    except Exception as e:
        connection.rollback()
        print("Error adding internship:", e)
        return jsonify({"message": "Unable to add internship"}), 500

    finally:
        cursor.close()
        connection.close()


@app.route("/api/admin/internships/<int:internship_id>", methods=["PUT"])
def admin_update_internship(internship_id):
    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    company = data.get("company", "").strip()
    location = data.get("location", "").strip()
    skills = data.get("skills_required", "").strip()
    stipend = data.get("stipend", "").strip()
    duration = data.get("duration", "").strip()
    description = data.get("description", "").strip()

    if not all([title, company, location, skills, stipend, duration, description]):
        return jsonify({"message": "Please fill in all fields"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE internships
            SET title=%s, company=%s, location=%s,
                skills_required=%s, stipend=%s,
                duration=%s, description=%s
            WHERE id=%s
        """, (
            title, company, location, skills,
            stipend, duration, description, internship_id
        ))

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"message": "Internship not found"}), 404

        return jsonify({"message": "Internship updated successfully"})

    except Exception as e:
        connection.rollback()
        print("Error updating internship:", e)
        return jsonify({"message": "Unable to update internship"}), 500

    finally:
        cursor.close()
        connection.close()


@app.route("/api/admin/internships/<int:internship_id>", methods=["DELETE"])
def admin_delete_internship(internship_id):
    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM internships WHERE id=%s",
            (internship_id,)
        )

        if cursor.rowcount == 0:
            return jsonify({"message": "Internship not found"}), 404

        connection.commit()

        return jsonify({"message": "Internship deleted successfully"})

    except Exception as e:
        connection.rollback()
        print("Error deleting internship:", e)

        return jsonify({
            "message": "Unable to delete internship. Check whether students have applied for it."
        }), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# ADMIN APPLICATIONS
# ==============================

@app.route("/admin-applications")
def admin_applications_page():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(
        FRONTEND_FOLDER,
        "admin-applications.html"
    )


@app.route("/admin-applications.css")
def admin_applications_css():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(
        FRONTEND_FOLDER,
        "admin-applications.css"
    )


@app.route("/admin-applications.js")
def admin_applications_js():
    if "admin_id" not in session:
        return "Unauthorized", 401

    return send_from_directory(
        FRONTEND_FOLDER,
        "admin-applications.js"
    )


@app.route("/api/admin/applications", methods=["GET"])
def admin_get_applications():
    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                a.id,
                s.name AS student_name,
                s.email,
                i.title AS internship_title,
                i.company,
                a.status,
                a.applied_date
            FROM applications a
            JOIN students s ON a.student_id = s.id
            JOIN internships i ON a.internship_id = i.id
            ORDER BY a.applied_date DESC
        """)

        applications = cursor.fetchall()

        return jsonify({
            "applications": applications,
            "total": len(applications)
        })

    except Exception as e:
        print("Error loading applications:", e)
        return jsonify({
            "message": "Unable to load applications"
        }), 500

    finally:
        cursor.close()
        connection.close()


@app.route("/api/admin/applications/<int:application_id>", methods=["PUT"])
def admin_update_application_status(application_id):

    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    status = data.get("status", "").strip()

    allowed_statuses = [
        "Pending",
        "Shortlisted",
        "Rejected",
        "Accepted"
    ]

    if status not in allowed_statuses:
        return jsonify({"message": "Invalid application status"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT id FROM applications WHERE id = %s",
            (application_id,)
        )

        application = cursor.fetchone()

        if not application:
            return jsonify({"message": "Application not found"}), 404

        cursor.execute("""
            UPDATE applications
            SET status = %s
            WHERE id = %s
        """, (status, application_id))

        connection.commit()

        return jsonify({
            "message": "Application status updated successfully"
        })

    except Exception as e:
        connection.rollback()
        print("Error updating application status:", e)

        return jsonify({
            "message": "Unable to update application status"
        }), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# ADMIN DASHBOARD STATISTICS
# ==============================

@app.route("/api/admin/statistics", methods=["GET"])
def admin_dashboard_statistics():

    if "admin_id" not in session:
        return jsonify({"message": "Unauthorized"}), 401

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM internships")
        total_internships = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM applications")
        total_applications = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM applications
            WHERE status = 'Accepted'
        """)
        accepted_applications = cursor.fetchone()[0]

        return jsonify({
            "total_students": total_students,
            "total_internships": total_internships,
            "total_applications": total_applications,
            "accepted_applications": accepted_applications
        })

    except Exception as e:
        print("Error loading dashboard statistics:", e)

        return jsonify({
            "message": "Unable to load dashboard statistics"
        }), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# STUDENT DASHBOARD STATISTICS
# ==============================

@app.route("/api/student/statistics", methods=["GET"])
def student_application_statistics():

    if "student_id" not in session:
        return jsonify({"message": "Please login first"}), 401

    student_id = session["student_id"]

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
                SUM(CASE WHEN status = 'Accepted' THEN 1 ELSE 0 END) AS accepted,
                SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END) AS rejected
            FROM applications
            WHERE student_id = %s
        """, (student_id,))

        result = cursor.fetchone()

        return jsonify({
            "total_applications": result[0] or 0,
            "pending_applications": result[1] or 0,
            "accepted_applications": result[2] or 0,
            "rejected_applications": result[3] or 0
        })

    except Exception as e:
        print("Error loading student statistics:", e)

        return jsonify({
            "message": "Unable to load application statistics"
        }), 500

    finally:
        cursor.close()
        connection.close()


# ==============================
# RUN FLASK APPLICATION
# ==============================

if __name__ == "__main__":
    app.run(debug=True)
