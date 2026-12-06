"""
Barcha testlarni ishga tushiradi (har biri alohida jarayonda, app.db NUSXASIDA).

    cd backend
    myenv\\Scripts\\python.exe tests\\run_all.py

Har bir o'zgarishdan keyin va serverga yangi versiya qo'yishdan OLDIN ishga tushiring.
Chiqish kodi: 0 — hammasi o'tdi, 1 — xato bor.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(HERE)


def main() -> int:
    tests = sorted(f for f in os.listdir(HERE) if f.startswith("test_") and f.endswith(".py"))
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    failed = []
    for name in tests:
        print(f"\n===== {name} =====", flush=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, name)], cwd=BACKEND_DIR, env=env)
        if r.returncode != 0:
            failed.append(name)
    print("\n" + "=" * 40)
    if failed:
        print("❌ Xato bor:", ", ".join(failed))
        return 1
    print(f"✅ Hammasi o'tdi ({len(tests)} ta test fayli)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
