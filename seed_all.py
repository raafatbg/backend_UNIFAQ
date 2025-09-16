# seed_all.py
# Seeds everything in one run (courses + FAQs + rules) with clean logging.

import seed_courses
import seed_faq
import seed_rules

def main():
    print("=== Seeding Courses ===")
    try:
        seed_courses.main()
        print("✅ Courses seeded successfully")
    except Exception as e:
        print(f"❌ Courses seeding failed: {e}")

    print("\n=== Seeding FAQs ===")
    try:
        seed_faq.main()
        print("✅ FAQs seeded successfully")
    except Exception as e:
        print(f"❌ FAQs seeding failed: {e}")

    print("\n=== Seeding Rules ===")
    try:
        seed_rules.main()
        print("✅ Rules seeded successfully")
    except Exception as e:
        print(f"❌ Rules seeding failed: {e}")

if __name__ == "__main__":
    main()
