import json
import os
from chatbot import RegistrationAssistant

assistant = RegistrationAssistant()

print("=" * 50)
print("      AI REGISTRATION ASSISTANT")
print("=" * 50)
print("Type 'exit' anytime to quit.\n")

# Greeting
print(assistant.get_response("hello"))

# Registration
choice = input("\nDo you want to register? (yes/no): ").lower()

if choice != "yes":
    print("Thank you! Have a nice day.")
    exit()

student = {}

# -----------------------
# Name
# -----------------------
while True:
    name = input("\nEnter your Full Name: ").strip()

    if len(name) < 3:
        print("Please enter a valid name.")
    else:
        student["name"] = name
        break

# -----------------------
# Email
# -----------------------
while True:
    email = input("Enter your Email: ").strip()

    if assistant.extract_email(email):
        student["email"] = email
        break
    else:
        print("Invalid Email.")

# -----------------------
# Phone
# -----------------------
while True:
    phone = input("Enter your Phone Number: ").strip()

    if assistant.validate_phone(phone):
        student["phone"] = phone
        break
    else:
        print("Invalid Phone Number.")

# -----------------------
# College
# -----------------------
college = input("Enter College Name: ")
student["college"] = college

# -----------------------
# Degree
# -----------------------
degree = input("Enter Degree (B.Tech/B.E/BCA/etc): ")
student["degree"] = degree

# -----------------------
# Department
# -----------------------
department = input("Enter Department: ")
student["department"] = department

# -----------------------
# Year
# -----------------------
year = input("Enter Year of Study: ")
student["year"] = year

# -----------------------
# Programming Experience
# -----------------------
experience = input("Programming Experience (Beginner/Intermediate/Advanced): ")
student["experience"] = experience

# -----------------------
# Eligibility
# -----------------------
eligible = assistant.check_eligibility(degree)

if not eligible:
    print("\nSorry!")
    print("You are currently not eligible for this internship.")
    exit()

# -----------------------
# Save JSON
# -----------------------
filename = "students.json"

if os.path.exists(filename):
    with open(filename, "r") as file:
        data = json.load(file)
else:
    data = []

data.append(student)

with open(filename, "w") as file:
    json.dump(data, file, indent=4)

# -----------------------
# Confirmation
# -----------------------
print("\n" + "=" * 50)
print("REGISTRATION SUCCESSFUL")
print("=" * 50)

for key, value in student.items():
    print(f"{key.title():15}: {value}")

print("\nYour registration has been saved successfully!")
print("Thank you for registering.")