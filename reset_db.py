# reset_and_run.py
# Reset DB, seed, and keep backend running.

import os, sys, pathlib, subprocess, time
from db import init_db

DB_PATH = pathlib.Path(__file__).parent / "data.db"

def main():
    # 1. Delete old DB
    if DB_PATH.exists():
        try:
            print(f"🗑️ Deleting {DB_PATH} ...")
            DB_PATH.unlink()
        except PermissionError:
            print("❌ ERROR: Database is locked. Stop uvicorn first (Ctrl+C).")
            return
    else:
        print("ℹ️ No existing database found.")

    # 2. Init schema
    print("⚙️ Initializing new database schema...")
    init_db()
    print("✅ Schema created.")

    # 3. Start uvicorn in background
    print("🚀 Starting backend server...")
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000"])
    time.sleep(2)  # wait for server to start

    # 4. Seed data
    print("🌱 Seeding data...")
    result = subprocess.run([sys.executable, "seed_all.py"])
    if result.returncode == 0:
        print("✅ Seeding complete.")
        print("🌍 Backend running at http://127.0.0.1:8000")
        print("📡 API docs: http://127.0.0.1:8000/docs")
        print("🤖 WebSocket: ws://127.0.0.1:8000/ws")
        print("➡️ Press CTRL+C to stop the server.")
    else:
        print("❌ Seeding failed.")
        server.terminate()
        server.wait()

    # 5. Keep server running (forward logs)
    try:
        server.wait()
    except KeyboardInterrupt:
        print("🛑 Stopping server...")
        server.terminate()
        server.wait()

if __name__ == "__main__":
    main()
