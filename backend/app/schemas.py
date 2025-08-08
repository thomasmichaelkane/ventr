from pydantic import BaseModel, model_validator, Field
from typing import Optional
from datetime import datetime

class CompanyBase(BaseModel):
  name: str = Field(..., min_length=1, max_length=200)
  description: Optional[str] = Field(None, max_length=2000)

class CompanyCreate(CompanyBase):
  pass
  
class CompanyResponse(CompanyBase):
  id: int
  elo_rating: float
  total_votes: int
  wins: int
  losses: int
  
  class Config:
    from_attributes = True
    
class CompanySummary(BaseModel):
  """Lightweight company info for pairs and leaderboards"""
  id: int
  name: str
  description: Optional[str]
  elo_rating: float
  total_votes: int
  
  class Config:
    from_attributes = True
    
class VoteCreate(BaseModel):
  winner_id: int = Field(..., gt=0)
  loser_id: int = Field(..., gt=0)
  
  @model_validator(mode='after')
  def check_ids_different(self):
    if self.winner_id == self.loser_id:
      raise ValueError("winner_id and loser_id must be different")
    return self

class VoteResponse(BaseModel):
  id: int
  user_id: int
  winner_id: int
  loser_id: int
  winner_elo_before: float
  winner_elo_after: float
  loser_elo_before: float
  loser_elo_after: float
  created_at: datetime
  
  class Config:
    from_attributes = True
    
# Matchup schemas
class CompanyPairResponse(BaseModel):
  company_a: CompanySummary
  company_b: CompanySummary
  matchup_id: str