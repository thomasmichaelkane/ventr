from sqlalchemy.orm import Session

from app.database import init_db, get_db
from app.models import Company

def test_init_and_fetch():
  # Initialize the DB and add sample data
  print("Initializing the database...")
  init_db()

  # Open a DB session
  db: Session = next(get_db())

  # Fetch all companies
  companies = db.query(Company).all()

  print(f"\nFound {len(companies)} companies:")
  for company in companies:
    print(f"- {company.name}, Rating: {company.elo_rating}")

  # Optional assertion
  assert len(companies) >= 10, "Expected at least 10 companies in the database"

  db.close()

if __name__ == "__main__":
  test_init_and_fetch()
