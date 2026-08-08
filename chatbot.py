from flask import Flask, render_template, request, jsonify, session
import json
import os
import re
import random

app = Flask(__name__)

app.secret_key = "ai-registration-assistant-secret-key"

STUDENTS_FILE = "students.json"
INTENTS_FILE = "intents.json"


# =========================================
# LOAD INTENTS
# =========================================

def load_intents():

    try:
        with open(
            INTENTS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return data.get("intents", [])

    except (FileNotFoundError, json.JSONDecodeError):

        return []


# =========================================
# INTENT RECOGNITION
# =========================================

def recognize_intent(message):

    intents = load_intents()

    text = message.lower().strip()

    for intent in intents:

        for pattern in intent.get("patterns", []):

            pattern = pattern.lower().strip()

            if pattern in text:

                responses = intent.get(
                    "responses",
                    []
                )

                if responses:

                    return (
                        intent.get("tag", "unknown"),
                        random.choice(responses)
                    )

                return (
                    intent.get("tag", "unknown"),
                    None
                )

    return "unknown", None


# =========================================
# EMAIL EXTRACTION
# =========================================

def extract_email(text):

    pattern = (
        r"[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+"
        r"\.[A-Za-z]{2,}"
    )

    match = re.search(
        pattern,
        text
    )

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
# LOAD STUDENTS
# =========================================

def load_students():

    if not os.path.exists(
        STUDENTS_FILE
    ):

        return []

    try:

        with open(
            STUDENTS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (
        json.JSONDecodeError,
        FileNotFoundError
    ):

        return []


# =========================================
# SAVE STUDENT
# =========================================

def save_student(student):

    students = load_students()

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
# CHECK DUPLICATE EMAIL
# =========================================

def email_exists(email):

    students = load_students()

    email = email.lower().strip()

    for student in students:

        saved_email = student.get(
            "email",
            ""
        ).lower().strip()

        if saved_email == email:

            return True

    return False


# =========================================
# RESET REGISTRATION
# =========================================

def reset_registration():

    session["step"] = "name"

    session["student"] = {}


# =========================================
# HOME
# =========================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =========================================
# START REGISTRATION
# =========================================

@app.route(
    "/start",
    methods=["POST"]
)
def start_registration():

    reset_registration()

    return jsonify({

        "reply":
        """
        👋 Hello! Welcome to the
        <b>AI & Data Science Internship
        Registration Assistant.</b>

        <br><br>

        Let's begin! 🚀

        <br><br>

        Please enter your
        <b>full name</b>.
        """

    })


# =========================================
# CHAT
# =========================================

@app.route(
    "/chat",
    methods=["POST"]
)
def chat():

    data = request.get_json()

    if not data:

        return jsonify({

            "reply":
            "❌ No message received."

        }), 400


    message = data.get(
        "message",
        ""
    ).strip()


    if not message:

        return jsonify({

            "reply":
            "Please enter a message."

        })


    # Create session if necessary

    if "step" not in session:

        reset_registration()


    step = session.get(
        "step",
        "name"
    )

    student = session.get(
        "student",
        {}
    )


    # =====================================
    # GLOBAL COMMANDS
    # =====================================

    text = message.lower()


    # CANCEL

    if text in [
        "cancel",
        "stop",
        "cancel registration"
    ]:

        session.clear()

        return jsonify({

            "reply":
            """
            ❌ Registration cancelled.

            <br><br>

            You can start again anytime
            by clicking <b>New</b>.
            """

        })


    # NEW / RESTART

    if text in [
        "restart",
        "start again",
        "new registration"
    ]:

        reset_registration()

        return jsonify({

            "reply":
            """
            🔄 Starting a new registration!

            <br><br>

            Please enter your
            <b>full name</b>.
            """

        })


    # =====================================
    # INTENTS
    # =====================================

    intent, intent_response = (
        recognize_intent(message)
    )


    if intent == "greeting":

        return jsonify({

            "reply":
            intent_response

        })


    if intent == "help":

        return jsonify({

            "reply":
            intent_response

        })


    if intent == "duration":

        return jsonify({

            "reply":
            intent_response

        })


    if intent == "certificate":

        return jsonify({

            "reply":
            intent_response

        })


    if intent == "mode":

        return jsonify({

            "reply":
            intent_response

        })


    if intent == "eligibility":

        return jsonify({

            "reply":
            intent_response

        })


    if intent == "thanks":

        return jsonify({

            "reply":
            intent_response

        })


    if intent == "goodbye":

        session.clear()

        return jsonify({

            "reply":
            intent_response

        })


    # REGISTER

    if intent == "register":

        if step == "name":

            return jsonify({

                "reply":
                """
                🚀 Great! Let's begin your
                internship registration.

                <br><br>

                Please enter your
                <b>full name</b>.
                """

            })


    # =====================================
    # NAME
    # =====================================

    if step == "name":

        if len(message) < 3:

            return jsonify({

                "reply":
                """
                ❌ Please enter a valid
                full name.
                """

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

            📧 Please enter your
            <b>email address</b>.
            """

        })


    # =====================================
    # EMAIL
    # =====================================

    if step == "email":

        email = extract_email(
            message
        )


        if not email:

            return jsonify({

                "reply":
                """
                ❌ Invalid email address.

                <br><br>

                Example:
                <b>student@gmail.com</b>
                """

            })


        if email_exists(email):

            return jsonify({

                "reply":
                """
                ⚠️ This email is already
                registered.

                <br><br>

                Please use a different
                email address.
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

        if not validate_phone(
            message
        ):

            return jsonify({

                "reply":
                """
                ❌ Invalid phone number.

                <br><br>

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

            🎓 Please enter your
            <b>degree</b>.

            <br><br>

            Example:
            B.Tech, B.E, BCA, MCA
            """

        })


    # =====================================
    # DEGREE
    # =====================================

    if step == "degree":

        if not check_eligibility(
            message
        ):

            session.clear()

            return jsonify({

                "reply":
                """
                ❌ <b>Eligibility Check</b>

                <br><br>

                Sorry, this degree is
                currently not supported.

                <br><br>

                Please contact the
                internship coordinator
                for more information.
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

            <br><br>

            Example:
            AI & DS, CSE, IT
            """

        })


    # =====================================
    # DEPARTMENT
    # =====================================

    if step == "department":

        if len(message) < 2:

            return jsonify({

                "reply":
                "❌ Please enter a valid department."

            })


        student["department"] = message

        session["student"] = student

        session["step"] = "year"


        return jsonify({

            "reply":
            """
            💻 Department saved!

            <br><br>

            📚 Please enter your
            <b>year of study</b>.

            <br><br>

            Example:
            1, 2, 3 or 4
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
                """
                ❌ Invalid year.

                <br><br>

                Please enter:
                <b>1, 2, 3 or 4</b>.
                """

            })


        student["year"] = message

        session["student"] = student

        session["step"] = "experience"


        return jsonify({

            "reply":
            """
            📚 Great!

            <br><br>

            💡 What is your
            <b>programming experience</b>?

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
                Please choose one:

                <br><br>

                🟢 Beginner
                <br>
                🟡 Intermediate
                <br>
                🔵 Advanced
                """

            })


        student["experience"] = (
            message.title()
        )


        # Save student

        save_student(
            student
        )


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

        Try typing <b>help</b> or
        <b>register</b>.
        """

    })


# =========================================
# RUN
# =========================================

if __name__ == "__main__":

    app.run(
        debug=True
    )