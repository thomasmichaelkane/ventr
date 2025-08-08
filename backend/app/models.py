from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean, Text, Index
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

INIT_ELO: float = 1200.0

class Company(Base):
  __tablename__ = "companies"
  
  id = Column(Integer, primary_key=True, index=True)
  name = Column(String, nullable=False, index=True)
  description = Column(Text)
  
  # Elo rating system
  elo_rating = Column(Float, default=INIT_ELO, index=True)  # Standard starting Elo
  total_votes = Column(Integer, default=0)
  wins = Column(Integer, default=0)
  losses = Column(Integer, default=0)

  # Relationships
  winning_votes = relationship("Vote", foreign_keys="Vote.winner_id", back_populates="winner")
  losing_votes = relationship("Vote", foreign_keys="Vote.loser_id", back_populates="loser")
  
  
class Vote(Base):
  __tablename__ = "votes"
  
  id = Column(Integer, primary_key=True, index=True)
  winner_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
  loser_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
  
  winner = relationship("Company", foreign_keys=[winner_id])
  loser = relationship("Company", foreign_keys=[loser_id])
  
  # Store Elo ratings at time of vote for historical analysis
  winner_elo_before = Column(Float)
  winner_elo_after = Column(Float)
  loser_elo_before = Column(Float)
  loser_elo_after = Column(Float)
  
  # Metadata
  created_at = Column(DateTime(timezone=True), server_default=func.now())