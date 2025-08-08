# database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

from .models import Base, Company, Vote

# Database configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Path to SQLite database one level up
DATABASE_PATH = os.path.join(BASE_DIR, "app.db")

# SQLAlchemy connection URL
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Create engine with SQLite-specific settings
engine = create_engine(
  DATABASE_URL,
  connect_args={"check_same_thread": False},  # Needed for SQLite with FastAPI
  echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency to get database session
def get_db():
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()

# Database initialization
def init_db():
  """Initialize database with sample data"""

  # Add sample companies if none exist
  db = SessionLocal()
  try:
    if db.query(Company).count() == 0:
      sample_companies = [
        Company(
          name="Apple",
          description="Technology company known for iPhone, iPad, and Mac computers",
          elo_rating=1200.0
        ),
        Company(
          name="Google",
          description="Internet services and products company",
          elo_rating=1200.0
        ),
        Company(
          name="Microsoft",
          description="Software and cloud computing company",
          elo_rating=1200.0
        ),
        Company(
          name="Amazon",
          description="E-commerce and cloud computing company",
          elo_rating=1200.0
        ),
        Company(
          name="Tesla",
          description="Electric vehicle and clean energy company",
          elo_rating=1200.0
        ),
        Company(
          name="Netflix",
          description="Streaming entertainment service",
          elo_rating=1200.0
        ),
        Company(
          name="Spotify",
          description="Audio streaming and media services provider",
          elo_rating=1200.0
        ),
        Company(
          name="Airbnb",
          description="Online marketplace for lodging and tourism experiences",
          elo_rating=1200.0
        ),
        Company(
          name="Uber",
          description="Ridesharing and delivery service platform",
          elo_rating=1200.0
        ),
        Company(
          name="Meta",
          description="Social media and virtual reality company",
          elo_rating=1200.0
        )
      ]
      db.add_all(sample_companies)
      db.commit()
      print(f"Added {len(sample_companies)} sample companies to database")

  finally:
    db.close()

# Health check for database
def check_db_health():
  """Check if database is accessible"""
  try:
    db = SessionLocal()
    db.execute("SELECT 1")
    db.close()
    return True
  
  except Exception as e:
    print(f"Database health check failed: {e}")
    return False
