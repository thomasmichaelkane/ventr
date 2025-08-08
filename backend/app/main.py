from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import get_db, init_db
from .models import Company
from .schemas import CompanyCreate, CompanyPairResponse, VoteCreate, VoteResponse
from .services import CompanyService, VoteService, EloService

# Initialize database when app starts
init_db()

app = FastAPI(
  title="Company Ranking API",
  description="API for ranking companies",
  version="1.0.0",
  docs_url="/docs",
  redoc_url="/redoc",
  debug=True
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Your SvelteKit dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# security = HTTPBearer()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# get pair of companies
@app.get("/companies/pair", response_model=CompanyPairResponse)
async def get_company_pair(
  db: Session = Depends(get_db)
):
  """Get a random pair of companies for voting"""
  company_service = CompanyService(db)
  companies = company_service.get_random_pair()
  
  if not companies:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="No company pairs available"
    )
  
  return CompanyPairResponse(
    company_a=companies[0],
    company_b=companies[1],
    matchup_id=f"{companies[0].id}-{companies[1].id}"
  )
  
# get leaderboard
@app.get("/leaderboard")
async def get_leaderboard(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get all companies ordered by ELO rating"""
    company_service = CompanyService(db)
    companies = company_service.get_leaderboard(limit=limit, offset=offset)
    if not companies:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No companies found"
        )
    return companies
  
# add a company
@app.post("/companies", status_code=status.HTTP_201_CREATED)
async def add_company(
  company_data: CompanyCreate,
  db: Session = Depends(get_db)
):
  """Submit a vote and update Elo ratings"""
  company_service = CompanyService(db)
  
  # raise HTTPException(
  #   status_code=status.HTTP_404_NOT_FOUND,
  #   detail="One or both companies not found"
  # )
  
  # Record vote and update Elo ratings
  company = company_service.create_company(company_data)
  
  return {"message": "Company added successfully", "company_id": company.id}

# cast a vote
@app.post("/votes", status_code=status.HTTP_201_CREATED)
async def submit_vote(
  vote_data: VoteCreate,
  db: Session = Depends(get_db)
):
  """Submit a vote and update Elo ratings"""
  vote_service = VoteService(db)
  elo_service = EloService(db)
  
  # Validate companies exist
  company_service = CompanyService(db)
  winner = company_service.get_by_id(vote_data.winner_id)
  loser = company_service.get_by_id(vote_data.loser_id)
  
  if not winner or not loser:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="One or both companies not found"
    )
  
  # Record vote and update Elo ratings
  vote = vote_service.create_vote(
    winner_id=vote_data.winner_id,
    loser_id=vote_data.loser_id
  )
  
  # Update Elo ratings
  elo_service.update_ratings(winner, loser)
  
  return {"message": "Vote recorded successfully", "vote_id": vote.id}


if __name__ == "__main__":
  import uvicorn
  uvicorn.run(app, host="0.0.0.0", port=8000)