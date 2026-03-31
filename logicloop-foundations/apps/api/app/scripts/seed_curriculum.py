from app.core.database import SessionLocal
from app.services.seed_service import SeedService


def main():
    db = SessionLocal()
    try:
        SeedService(db).seed_curriculum()
        print("Seeded curriculum successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
