from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, desc, text

from typing import List, Optional, Tuple, Dict
import random
import math

from datetime import datetime, timedelta

from .models import Company, Vote
from .schemas import CompanyCreate

class CompanyService:
  def __init__(self, db: Session):
    self.db = db
    
  def get_leaderboard(self, limit: int = 100, offset: int = 0) -> List[Company]:
    """Get companies ordered by ELO rating"""
    return self.db.query(Company).order_by(desc(Company.elo_rating)).offset(offset).limit(limit).all()
    
  def get_by_id(self, company_id: int) -> Optional[Company]:
    print(f"Looking for company with ID: {company_id}")  # Debug
    company = self.db.query(Company).filter(Company.id == company_id).first()
    print(f"Found company: {company}")  # Debug
    return company
    
  def get_random_pair(self) -> List[Company]:
    companies = self.db.query(Company).all()
    return random.sample(companies, 2)
  
  def create_company(self, company_data: CompanyCreate) -> Company:
    """Create a new company"""
    company = Company(
        name=company_data.name,
        description=company_data.description,
    )
    
    self.db.add(company)
    self.db.commit()
    self.db.refresh(company)
    return company
    
    
class VoteService:
  def __init__(self, db: Session):
    self.db = db
  
  def create_vote(self, winner_id: int, loser_id: int) -> Vote:
    """Create a new vote"""
    
    # Get current ELO ratings
    winner = self.db.query(Company).filter(Company.id == winner_id).first()
    loser = self.db.query(Company).filter(Company.id == loser_id).first()
    
    vote = Vote(
      winner_id=winner_id,
      loser_id=loser_id,
      winner_elo_before=winner.elo_rating,
      loser_elo_before=loser.elo_rating,
    )
      
    self.db.add(vote)
    self.db.flush()  # Get the ID without committing
    
    return vote
  
class EloService:
  def __init__(self, db: Session, k_factor: int = 32):
    self.db = db
    self.k_factor = k_factor  # How much ratings change per game
  
  def calculate_expected_score(self, rating_a: float, rating_b: float) -> float:
    """Calculate expected score for player A against player B"""
    return 1 / (1 + math.pow(10, (rating_b - rating_a) / 400))
  
  def update_ratings(self, winner: Company, loser: Company) -> Tuple[float, float]:
    """Update ELO ratings after a match"""
    # Calculate expected scores
    expected_winner = self.calculate_expected_score(winner.elo_rating, loser.elo_rating)
    expected_loser = self.calculate_expected_score(loser.elo_rating, winner.elo_rating)
    
    # Calculate new ratings
    new_winner_rating = winner.elo_rating + self.k_factor * (1 - expected_winner)
    new_loser_rating = loser.elo_rating + self.k_factor * (0 - expected_loser)
    
    # Store old ratings for the vote record
    old_winner_rating, old_loser_rating = winner.elo_rating, loser.elo_rating
    
    # Update company records
    winner.elo_rating = new_winner_rating
    winner.wins += 1
    winner.total_votes += 1
    
    loser.elo_rating = new_loser_rating
    loser.losses += 1
    loser.total_votes += 1
    
    # Update the vote record with new ELO ratings
    latest_vote = self.db.query(Vote).filter(
      or_(
        and_(Vote.winner_id == winner.id, Vote.loser_id == loser.id),
        and_(Vote.winner_id == loser.id, Vote.loser_id == winner.id)
      )
    ).order_by(desc(Vote.created_at)).first()
    
    if latest_vote:
      if latest_vote.winner_id == winner.id:
        latest_vote.winner_elo_after = new_winner_rating
        latest_vote.loser_elo_after = new_loser_rating
        
    self.db.commit()
    
    return new_winner_rating, new_loser_rating
  
  def get_elo_history(self, company_id: int, days: int = 30) -> List[Dict]:
    """Get ELO rating history for a company"""
    cutoff_date = datetime.now() - timedelta(days=days)
    
    # Get votes involving this company
    votes = self.db.query(Vote).filter(
      or_(Vote.winner_id == company_id, Vote.loser_id == company_id),
      Vote.created_at >= cutoff_date
    ).order_by(Vote.created_at).all()
    
    history = []
    for vote in votes:
      if vote.winner_id == company_id:
        history.append({
          "date": vote.created_at,
          "elo_before": vote.winner_elo_before,
          "elo_after": vote.winner_elo_after,
          "result": "win",
          "opponent_id": vote.loser_id
        })
      else:
        history.append({
          "date": vote.created_at,
          "elo_before": vote.loser_elo_before,
          "elo_after": vote.loser_elo_after,
          "result": "loss",
          "opponent_id": vote.winner_id
        })
    
    return history