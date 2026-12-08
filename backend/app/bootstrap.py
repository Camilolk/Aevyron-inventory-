from getpass import getpass
from .main import database
from .security import hash_password

def main():
    username = input("Administrator username: ").strip()
    if not username or len(username)>80:
        raise SystemExit("Invalid username")
    password = getpass("Password (minimum 12 characters): ")
    if password != getpass("Confirm password: "):
        raise SystemExit("Passwords do not match")
    encoded = hash_password(password)
    with database() as db:
        if db.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
            raise SystemExit("Administrator already exists")
        db.execute("INSERT INTO users VALUES(?,?,?)", (username, encoded, "admin"))
    print("Administrator created")

if __name__ == "__main__":
    main()
