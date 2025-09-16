# seed_courses.py
import requests
SERVER = "http://127.0.0.1:8000"

def post(path, payload, label):
    r = requests.post(f"{SERVER}{path}", json=payload, timeout=10)
    if r.ok:
        print(f"  ✅ {label}")
    else:
        print(f"  ❌ {label} → {r.status_code} {r.text}")

def main():
    post("/courses", {"code": "CS101", "name": "Intro to CS", "credits": 3, "instructor": "Dr Jane"}, "CS101")
    post("/courses", {"code": "MATH201", "name": "Calculus I", "credits": 4, "instructor": "Prof Alan"}, "MATH201")
    post("/courses", {"code": "ENG110", "name": "Academic Writing", "credits": 3, "instructor": "Dr Mary"}, "ENG110")

if __name__ == "__main__":
    main()
