// Type definitions
export interface Company {
    id: number;
    name: string;
    description: string | null;
    logo: string;
    elo_rating: number;
}

export interface CompanyPair {
    company_a: Company;
    company_b: Company;
    matchup_id: string;
}

export interface VoteRequest {
    winner_id: number;
    loser_id: number;
}

export interface VoteResponse {
    message: string;
    vote_id: number;
}

export interface CompanyCreate {
    name: string;
    description: string;
}

export interface CreateCompanyResponse {
    message: string;
    company_id: number;
}

export interface ApiError {
    detail: string;
}