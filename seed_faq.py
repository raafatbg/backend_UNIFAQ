# seed_faq.py
import requests
SERVER = "http://127.0.0.1:8000"

def faq(q, a, tags=None, course_id=None):
    r = requests.post(f"{SERVER}/faq", json={
        "question": q, "answer": a, "tags": tags, "course_id": course_id
    }, timeout=10)
    label = f"FAQ: {q}"
    if r.ok:
        print(f"  ✅ {label}")
    else:
        print(f"  ❌ {label} → {r.status_code} {r.text}")

def main():
    courses = {c["code"]: c for c in requests.get(f"{SERVER}/courses").json()}
    cs101 = courses.get("CS101")
    math201 = courses.get("MATH201")
    eng110 = courses.get("ENG110")

    # ---------- CS101 FAQs ----------
    if cs101:
        faq("What is the course description for CS101?",
            "CS101 introduces programming fundamentals, algorithms, and basic problem solving.",
            "CS101,description", cs101["id"])
        faq("How many credits is CS101?",
            "3 credits.", "CS101,credits", cs101["id"])
        faq("Who is the instructor for CS101?",
            "Dr. Jane Smith.", "CS101,instructor", cs101["id"])
        faq("When does CS101 take place?",
            "Mon & Wed 10:00 – 11:15.", "CS101,schedule", cs101["id"])
        faq("Are there assignments in CS101?",
            "Yes, weekly coding exercises and 2 projects.", "CS101,assignments", cs101["id"])

    # ---------- MATH201 FAQs ----------
    if math201:
        faq("What topics are covered in MATH201?",
            "Calculus I covers limits, derivatives, applications, optimization, and introduction to integrals.",
            "MATH201,topics", math201["id"])
        faq("How many credits is MATH201?",
            "4 credits.", "MATH201,credits", math201["id"])
        faq("Who is the professor for MATH201?",
            "Prof. Alan Turing.", "MATH201,instructor", math201["id"])
        faq("When is MATH201 scheduled?",
            "Tue & Thu 09:00 – 10:45.", "MATH201,schedule", math201["id"])
        faq("Is attendance mandatory for MATH201?",
            "Attendance is strongly recommended but not enforced.", "MATH201,attendance", math201["id"])

    # ---------- ENG110 FAQs ----------
    if eng110:
        faq("Is a textbook required for ENG110?",
            "No, but recommended readings are provided on the LMS.", "ENG110,textbook", eng110["id"])
        faq("What are the assessments for ENG110?",
            "Short essays, one research paper, and peer review workshops.", "ENG110,assessments", eng110["id"])
        faq("Who teaches ENG110?",
            "Dr. Mary Johnson.", "ENG110,instructor", eng110["id"])
        faq("How many credits is ENG110?",
            "3 credits.", "ENG110,credits", eng110["id"])
        faq("Are lectures for ENG110 recorded?",
            "Yes, recordings are uploaded weekly on the LMS.", "ENG110,lectures", eng110["id"])

    # ---------- Global FAQs ----------
    faq("Where can I find course materials?",
        "All courses post materials on the LMS under each course page → Materials.",
        "global,LMS,materials")
    faq("How do I contact IT support?",
        "Email it-help@university.edu or call +961-1-234567 (Mon–Fri, 9am–5pm).",
        "global,support,IT")
    faq("Can I register for courses online?",
        "Yes, use the student portal → Registration → Add Course.", "global,registration")
    faq("What is the grading scale used?",
        "A: 90–100, B: 80–89, C: 70–79, D: 60–69, F: <60.", "global,grading,scale")
    faq("How do I reset my LMS password?",
        "Go to LMS login → Forgot Password → follow email instructions.", "global,LMS,password")

if __name__ == "__main__":
    main()
