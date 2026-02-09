"""Script to initialize the database."""
from database.models import init_db

if __name__ == "__main__":
    print("Initializing database...")
    engine = init_db()
    print("Database initialized successfully!")
    print(f"Database location: {engine.url}")
