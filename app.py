from flask import Flask, render_template, request, jsonify, session
import json
import os
import re

app = Flask(__name__)

app.secret_key = "ai-registration-assistant-secret-key"

STUDENTS_FILE = "students.json"


# =========================================
# EMAIL VALIDATION
# =========================================

def extract_email(text):

    pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

    match = re.search(pattern, text)

    if match:
        return match.group()

    return None


# =========================================
# PHONE VALIDATION
# =========================================

def validate_phone(phone):

    return bool(
        re.fullmatch(
            r"[6-9]\d{9}",
            phone.strip()
        )
    )


# =========================================
# DEGREE ELIGIBILITY
# =========================================

def check_eligibility(degree):

    degree = degree.lower().strip()

    eligible_degrees = [
        "b.tech",
        "btech",
        "b.e",
        "be",
        "bca",
        "b.sc",
        "bsc",
        "mca",
        "m.tech",
        "mtech"
    ]

    for allowed in eligible_degrees:

        if allowed in degree:
            return True

    return False


# =========================================
# SAVE STUDENT
# =========================================

def save_student(student):

    if os.path.exists(STUDENTS_FILE):

        try:

            with open(
                STUDENTS_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                students = json.load(file)

        except (json.JSONDecodeError, FileNotFoundError):

            students = []

    else:

        students = []

    students.append(student)

    with open(
        STUDENTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            students,
            file,
            indent=4
        )


# =========================================
# HOME PAGE
# =========================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================
# START NEW REGISTRATION
# =========================================

@app.route("/start", methods=["POST"])
def start_registration():

    session["step"] = "name"

    session["student"] = {}

    return jsonify({

        "reply":
        """
        👋 Hello! Welcome to the
        <b>AI & Data Science Internship
        Registration Assistant.</b>
        <br><br>
        Let's begin! 😊
        <br><br>
        Please enter your <b>full name</b>.
        """

    })


# =========================================
# CHAT
# =========================================

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()

    if not data or "message" not in data:

        return jsonify({

            "reply":
            "❌ I didn't receive your message."

        }), 400


    message = data["message"].strip()


    if not message:

        return jsonify({

            "reply":
            "Please enter a message."

        })


    # Create session if necessary

    if "step" not in session:

        session["step"] = "name"

        session["student"] = {}


    step = session["step"]

    student = session.get(
        "student",
        {}
    )


    # =====================================
    # FAQ
    # =====================================

    text = message.lower()


    if "duration" in text or "how long" in text:

        return jsonify({

            "reply":
            "📅 The internship duration is <b>1 month</b>."

        })


    if "certificate" in text:

        return jsonify({

            "reply":
            "🏆 A certificate can be provided after successful completion of the internship."

        })


    if "online" in text or "mode" in text:

        return jsonify({

            "reply":
            "🌐 This is an <b>online internship</b>."

        })


    if "help" in text:

        return jsonify({

            "reply":
            """
            🤖 I can help you with:
            <br><br>
            • Internship registration<br>
            • Eligibility<br>
            • Internship duration<br>
            • Certificate information<br>
            • Registration process
            """

        })


    # =====================================
    # NAME
    # =====================================

    if step == "name":

        if len(message) < 3:

            return jsonify({

                "reply":
                "❌ Please enter a valid name."

            })


        student["name"] = message

        session["student"] = student

        session["step"] = "email"


        return jsonify({

            "reply":
            f"""
            Nice to meet you,
            <b>{message}</b>! 😊
            <br><br>
            Please enter your
            <b>email address</b>.
            """

        })


    # =====================================
    # EMAIL
    # =====================================

    if step == "email":

        email = extract_email(message)


        if not email:

            return jsonify({

                "reply":
                """
                ❌ Invalid email address.
                <br>
                Please enter something like:
                <b>example@gmail.com</b>
                """

            })


        student["email"] = email

        session["student"] = student

        session["step"] = "phone"


        return jsonify({

            "reply":
            """
            ✅ Email verified!
            <br><br>
            📱 Please enter your
            <b>10-digit phone number</b>.
            """

        })


    # =====================================
    # PHONE
    # =====================================

    if step == "phone":

        if not validate_phone(message):

            return jsonify({

                "reply":
                """
                ❌ Invalid phone number.
                <br>
                Please enter a valid
                10-digit Indian mobile number.
                """

            })


        student["phone"] = message

        session["student"] = student

        session["step"] = "college"


        return jsonify({

            "reply":
            """
            ✅ Phone number verified!
            <br><br>
            🏫 Please enter your
            <b>college name</b>.
            """

        })


    # =====================================
    # COLLEGE
    # =====================================

    if step == "college":

        if len(message) < 2:

            return jsonify({

                "reply":
                "❌ Please enter a valid college name."

            })


        student["college"] = message

        session["student"] = student

        session["step"] = "degree"


        return jsonify({

            "reply":
            """
            🏫 College saved!
            <br><br>
            🎓 What is your <b>degree</b>?
            <br>
            Example: B.Tech, B.E, BCA, MCA
            """

        })


    # =====================================
    # DEGREE
    # =====================================

    if step == "degree":

        if not check_eligibility(message):

            session.clear()

            return jsonify({

                "reply":
                """
                ❌ <b>Eligibility Check</b>
                <br><br>
                Sorry, your degree is currently
                not supported for this internship.
                """

            })


        student["degree"] = message

        session["student"] = student

        session["step"] = "department"


        return jsonify({

            "reply":
            """
            ✅ Degree accepted!
            <br><br>
            💻 Please enter your
            <b>department</b>.
            <br>
            Example: AI & DS, CSE, IT
            """

        })


    # =====================================
    # DEPARTMENT
    # =====================================

    if step == "department":

        student["department"] = message

        session["student"] = student

        session["step"] = "year"


        return jsonify({

            "reply":
            """
            💻 Department saved!
            <br><br>
            📚 What is your
            <b>year of study</b>?
            <br>
            Example: 1, 2, 3 or 4
            """

        })


    # =====================================
    # YEAR
    # =====================================

    if step == "year":

        if message not in [
            "1",
            "2",
            "3",
            "4"
        ]:

            return jsonify({

                "reply":
                "❌ Please enter 1, 2, 3 or 4."

            })


        student["year"] = message

        session["student"] = student

        session["step"] = "experience"


        return jsonify({

            "reply":
            """
            📚 Great!
            <br><br>
            💡 What is your programming
            experience?
            <br><br>
            🟢 Beginner
            <br>
            🟡 Intermediate
            <br>
            🔵 Advanced
            """

        })


    # =====================================
    # EXPERIENCE
    # =====================================

    if step == "experience":

        experience = message.lower()


        if experience not in [
            "beginner",
            "intermediate",
            "advanced"
        ]:

            return jsonify({

                "reply":
                """
                Please choose:
                <br>
                🟢 Beginner
                <br>
                🟡 Intermediate
                <br>
                🔵 Advanced
                """

            })


        student["experience"] = message


        # Save student

        save_student(student)


        # Clear session

        session.clear()


        return jsonify({

            "success": True,

            "reply":
            f"""
            🎉 <b>Registration Successful!</b>
            <br><br>

            ━━━━━━━━━━━━━━━━━━━
            <br>

            👤 <b>Name:</b>
            {student["name"]}
            <br>

            📧 <b>Email:</b>
            {student["email"]}
            <br>

            📱 <b>Phone:</b>
            {student["phone"]}
            <br>

            🏫 <b>College:</b>
            {student["college"]}
            <br>

            🎓 <b>Degree:</b>
            {student["degree"]}
            <br>

            💻 <b>Department:</b>
            {student["department"]}
            <br>

            📚 <b>Year:</b>
            {student["year"]}
            <br>

            💡 <b>Experience:</b>
            {student["experience"]}

            <br>
            ━━━━━━━━━━━━━━━━━━━

            <br><br>

            ✅ Your registration details
            have been saved successfully!
            """

        })


    # =====================================
    # FALLBACK
    # =====================================

    return jsonify({

        "reply":
        """
        🤔 I didn't understand that.
        <br><br>
        Please try again or type
        <b>help</b>.
        """

    })


# =========================================
# RUN APPLICATION
# =========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )