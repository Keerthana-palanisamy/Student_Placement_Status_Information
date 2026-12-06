from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

import sqlite3
import os

from predict import predict_placement


# ==================================================
# APP CONFIGURATION
# ==================================================

app = Flask(__name__)

app.secret_key = "student-placement-ai-secret-key"


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATABASE_DIR = os.path.join(
    BASE_DIR,
    "database"
)

DATABASE = os.path.join(
    DATABASE_DIR,
    "placement.db"
)


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_db():

    os.makedirs(
        DATABASE_DIR,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE
    )

    connection.row_factory = sqlite3.Row

    return connection


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

def init_db():

    connection = get_db()

    cursor = connection.cursor()


    # -----------------------------
    # USERS TABLE
    # -----------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE NOT NULL,

            password TEXT NOT NULL

        )
    """)


    # -----------------------------
    # STUDENTS TABLE
    # -----------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            register_no TEXT UNIQUE NOT NULL,

            email TEXT,

            phone TEXT,

            department TEXT,

            gender TEXT,

            age INTEGER,

            cgpa REAL,

            tenth_percentage REAL,

            twelfth_percentage REAL,

            arrears INTEGER,

            programming_skill TEXT,

            communication_skill TEXT,

            internship TEXT,

            certification TEXT,

            projects INTEGER,

            aptitude_score REAL,

            resume_score REAL,

            placement_status TEXT,

            applied_company TEXT,

            interview_status TEXT,

            offer_package REAL,

            joining_status TEXT,

            prediction REAL

        )
    """)


    connection.commit()

    connection.close()


# ==================================================
# LOGIN
# ==================================================

@app.route(
    "/",
    methods=["GET", "POST"]
)
def login():

    if session.get("username"):

        return redirect(
            url_for("dashboard")
        )


    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        ).strip()


        if not username or not password:

            flash(
                "Please enter username and password.",
                "danger"
            )

            return redirect(
                url_for("login")
            )


        connection = get_db()

        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        connection.close()


        if user and check_password_hash(
            user["password"],
            password
        ):

            session["username"] = username

            flash(
                "Login Successful!",
                "success"
            )

            return redirect(
                url_for("dashboard")
            )


        flash(
            "Invalid username or password.",
            "danger"
        )


    return render_template(
        "login.html"
    )


# ==================================================
# REGISTER
# ==================================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if session.get("username"):

        return redirect(
            url_for("dashboard")
        )


    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        ).strip()

        confirm_password = request.form.get(
            "confirm_password",
            ""
        ).strip()


        if not username or not password:

            flash(
                "Please fill all fields.",
                "danger"
            )

            return render_template(
                "register.html"
            )


        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "danger"
            )

            return render_template(
                "register.html"
            )


        connection = get_db()


        existing_user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()


        if existing_user:

            connection.close()

            flash(
                "Username already exists.",
                "warning"
            )

            return render_template(
                "register.html"
            )


        hashed_password = generate_password_hash(
            password
        )


        connection.execute(
            """
            INSERT INTO users
            (
                username,
                password
            )
            VALUES (?, ?)
            """,
            (
                username,
                hashed_password
            )
        )


        connection.commit()

        connection.close()


        flash(
            "Registration successful. Please login.",
            "success"
        )

        return redirect(
            url_for("login")
        )


    return render_template(
        "register.html"
    )


# ==================================================
# LOGOUT
# ==================================================

@app.route("/logout")
def logout():

    session.clear()

    flash(
        "Logged out successfully.",
        "success"
    )

    return redirect(
        url_for("login")
    )


# ==================================================
# DASHBOARD
# ==================================================

@app.route("/dashboard")
def dashboard():

    if not session.get("username"):

        return redirect(
            url_for("login")
        )


    connection = get_db()


    total_students = connection.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]


    placed_students = connection.execute(
        """
        SELECT COUNT(*)
        FROM students
        WHERE placement_status = 'Placed'
        """
    ).fetchone()[0]


    not_placed_students = (
        total_students - placed_students
    )


    high_probability = connection.execute(
        """
        SELECT COUNT(*)
        FROM students
        WHERE prediction >= 70
        """
    ).fetchone()[0]


    recent_students = connection.execute(
        """
        SELECT *
        FROM students
        ORDER BY id DESC
        LIMIT 5
        """
    ).fetchall()


    connection.close()


    return render_template(
        "dashboard.html",

        total_students=total_students,

        placed_students=placed_students,

        not_placed_students=not_placed_students,

        high_probability=high_probability,

        recent_students=recent_students
    )


# ==================================================
# ADD STUDENT
# ==================================================

@app.route(
    "/add_student",
    methods=["GET", "POST"]
)
def add_student():

    if not session.get("username"):

        return redirect(
            url_for("login")
        )


    if request.method == "POST":

        name = request.form.get(
            "name"
        )

        register_no = request.form.get(
            "register_no"
        )

        email = request.form.get(
            "email"
        )

        phone = request.form.get(
            "phone"
        )

        department = request.form.get(
            "department"
        )

        gender = request.form.get(
            "gender"
        )

        age = request.form.get(
            "age"
        ) or 0

        cgpa = request.form.get(
            "cgpa"
        ) or 0

        tenth_percentage = request.form.get(
            "tenth_percentage"
        ) or 0

        twelfth_percentage = request.form.get(
            "twelfth_percentage"
        ) or 0

        arrears = request.form.get(
            "arrears"
        ) or 0

        programming_skill = request.form.get(
            "programming_skill"
        )

        communication_skill = request.form.get(
            "communication_skill"
        )

        internship = request.form.get(
            "internship"
        )

        certification = request.form.get(
            "certification"
        )

        projects = request.form.get(
            "projects"
        ) or 0

        aptitude_score = request.form.get(
            "aptitude_score"
        ) or 0

        resume_score = request.form.get(
            "resume_score"
        ) or 0

        placement_status = request.form.get(
            "placement_status"
        ) or "Not Placed"

        applied_company = request.form.get(
            "applied_company"
        )

        interview_status = request.form.get(
            "interview_status"
        )

        offer_package = request.form.get(
            "offer_package"
        ) or 0

        joining_status = request.form.get(
            "joining_status"
        )


        # ----------------------------------
        # ML PREDICTION
        # ----------------------------------

        try:

            prediction_status, prediction_percentage = predict_placement(
                cgpa,
                tenth_percentage,
                twelfth_percentage,
                arrears,
                projects,
                aptitude_score,
                resume_score
            )

        except Exception:

            prediction_status = "Prediction Unavailable"

            prediction_percentage = 0


        # ----------------------------------
        # DATABASE
        # ----------------------------------

        connection = get_db()


        try:

            connection.execute(
                """
                INSERT INTO students
                (
                    name,
                    register_no,
                    email,
                    phone,
                    department,
                    gender,
                    age,
                    cgpa,
                    tenth_percentage,
                    twelfth_percentage,
                    arrears,
                    programming_skill,
                    communication_skill,
                    internship,
                    certification,
                    projects,
                    aptitude_score,
                    resume_score,
                    placement_status,
                    applied_company,
                    interview_status,
                    offer_package,
                    joining_status,
                    prediction
                )

                VALUES
                (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?
                )
                """,

                (
                    name,
                    register_no,
                    email,
                    phone,
                    department,
                    gender,
                    age,
                    cgpa,
                    tenth_percentage,
                    twelfth_percentage,
                    arrears,
                    programming_skill,
                    communication_skill,
                    internship,
                    certification,
                    projects,
                    aptitude_score,
                    resume_score,
                    placement_status,
                    applied_company,
                    interview_status,
                    offer_package,
                    joining_status,
                    prediction_percentage
                )
            )


            connection.commit()

            flash(
                f"Student added successfully! ML Placement Probability: {prediction_percentage}%",
                "success"
            )


        except sqlite3.IntegrityError:

            flash(
                "Register number already exists.",
                "danger"
            )


        finally:

            connection.close()


        return redirect(
            url_for("students")
        )


    return render_template(
        "add_student.html"
    )


# ==================================================
# STUDENTS
# ==================================================

@app.route("/students")
def students():

    if not session.get("username"):

        return redirect(
            url_for("login")
        )


    connection = get_db()


    students_data = connection.execute(
        """
        SELECT *
        FROM students
        ORDER BY id DESC
        """
    ).fetchall()


    connection.close()


    return render_template(
        "students.html",
        students=students_data
    )


# ==================================================
# EDIT STUDENT
# ==================================================

@app.route(
    "/edit_student/<int:student_id>",
    methods=["GET", "POST"]
)
def edit_student(student_id):

    if not session.get("username"):

        return redirect(
            url_for("login")
        )


    connection = get_db()


    student = connection.execute(
        """
        SELECT *
        FROM students
        WHERE id = ?
        """,
        (student_id,)
    ).fetchone()


    if not student:

        connection.close()

        flash(
            "Student not found.",
            "danger"
        )

        return redirect(
            url_for("students")
        )


    if request.method == "POST":

        form = request.form


        try:

            prediction_status, prediction_percentage = predict_placement(
                form.get("cgpa", 0),
                form.get("tenth_percentage", 0),
                form.get("twelfth_percentage", 0),
                form.get("arrears", 0),
                form.get("projects", 0),
                form.get("aptitude_score", 0),
                form.get("resume_score", 0)
            )

        except Exception:

            prediction_percentage = 0


        try:

            connection.execute(
                """
                UPDATE students

                SET

                    name = ?,
                    register_no = ?,
                    email = ?,
                    phone = ?,
                    department = ?,
                    gender = ?,
                    age = ?,
                    cgpa = ?,
                    tenth_percentage = ?,
                    twelfth_percentage = ?,
                    arrears = ?,
                    programming_skill = ?,
                    communication_skill = ?,
                    internship = ?,
                    certification = ?,
                    projects = ?,
                    aptitude_score = ?,
                    resume_score = ?,
                    placement_status = ?,
                    applied_company = ?,
                    interview_status = ?,
                    offer_package = ?,
                    joining_status = ?,
                    prediction = ?

                WHERE id = ?
                """,

                (
                    form.get("name"),
                    form.get("register_no"),
                    form.get("email"),
                    form.get("phone"),
                    form.get("department"),
                    form.get("gender"),
                    form.get("age") or 0,
                    form.get("cgpa") or 0,
                    form.get("tenth_percentage") or 0,
                    form.get("twelfth_percentage") or 0,
                    form.get("arrears") or 0,
                    form.get("programming_skill"),
                    form.get("communication_skill"),
                    form.get("internship"),
                    form.get("certification"),
                    form.get("projects") or 0,
                    form.get("aptitude_score") or 0,
                    form.get("resume_score") or 0,
                    form.get("placement_status"),
                    form.get("applied_company"),
                    form.get("interview_status"),
                    form.get("offer_package") or 0,
                    form.get("joining_status"),
                    prediction_percentage,
                    student_id
                )
            )


            connection.commit()

            flash(
                "Student details updated successfully!",
                "success"
            )


        except sqlite3.IntegrityError:

            flash(
                "Register number already exists.",
                "danger"
            )


        finally:

            connection.close()


        return redirect(
            url_for("students")
        )


    connection.close()


    return render_template(
        "edit_student.html",
        student=student
    )


# ==================================================
# DELETE STUDENT
# ==================================================

@app.route(
    "/delete_student/<int:student_id>",
    methods=["POST"]
)
def delete_student(student_id):

    if not session.get("username"):

        return redirect(
            url_for("login")
        )


    connection = get_db()


    connection.execute(
        """
        DELETE FROM students
        WHERE id = ?
        """,
        (student_id,)
    )


    connection.commit()

    connection.close()


    flash(
        "Student deleted successfully.",
        "success"
    )


    return redirect(
        url_for("students")
    )


# ==================================================
# PREDICTION
# ==================================================

@app.route(
    "/prediction",
    methods=["GET", "POST"]
)
def prediction():

    if not session.get("username"):

        return redirect(
            url_for("login")
        )


    result = None

    probability = None


    if request.method == "POST":

        form = request.form


        try:

            result, probability = predict_placement(

                form.get("cgpa"),

                form.get(
                    "tenth_percentage"
                ),

                form.get(
                    "twelfth_percentage"
                ),

                form.get(
                    "arrears"
                ),

                form.get(
                    "projects"
                ),

                form.get(
                    "aptitude_score"
                ),

                form.get(
                    "resume_score"
                )
            )


        except Exception as error:

            result = "Prediction Error"

            probability = 0

            flash(
                str(error),
                "danger"
            )


    return render_template(
        "prediction.html",

        result=result,

        probability=probability
    )


# ==================================================
# ANALYTICS
# ==================================================

@app.route("/analytics")
def analytics():

    if not session.get("username"):

        return redirect(
            url_for("login")
        )


    connection = get_db()


    total = connection.execute(
        """
        SELECT COUNT(*)
        FROM students
        """
    ).fetchone()[0]


    placed = connection.execute(
        """
        SELECT COUNT(*)
        FROM students
        WHERE placement_status = 'Placed'
        """
    ).fetchone()[0]


    not_placed = (
        total - placed
    )


    high_probability = connection.execute(
        """
        SELECT COUNT(*)
        FROM students
        WHERE prediction >= 70
        """
    ).fetchone()[0]


    average_cgpa = connection.execute(
        """
        SELECT AVG(cgpa)
        FROM students
        """
    ).fetchone()[0]


    if average_cgpa is None:

        average_cgpa = 0


    connection.close()


    return render_template(
        "analytics.html",

        total=total,

        placed=placed,

        not_placed=not_placed,

        high_probability=high_probability,

        average_cgpa=round(
            average_cgpa,
            2
        )
    )


# ==================================================
# START APPLICATION
# ==================================================

if __name__ == "__main__":

    init_db()


    print()
    print("======================================")
    print(" Student Placement Prediction System")
    print("======================================")
    print(" Server: http://127.0.0.1:5000")
    print("======================================")
    print()


    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )