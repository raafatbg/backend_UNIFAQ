# seed_rules.py
import requests
SERVER = "http://127.0.0.1:8000"

def rule(kws, answer, course_id=None, priority=50):
    r = requests.post(f"{SERVER}/rules", json={
        "keywords_csv": kws, "match_type": "any", "priority": priority,
        "answer": answer, "course_id": course_id
    }, timeout=10)
    label = f"Rule: {kws}"
    if r.ok:
        print(f"  ✅ {label}")
    else:
        print(f"  ❌ {label} → {r.status_code} {r.text}")

def main():
    rule("register,enroll,sign up", "Use portal to register")
    rule("final exam,weight", "Final exam worth 30%")
    rule("office hours,contact", "Check instructor office hours")

if __name__ == "__main__":
    main()
