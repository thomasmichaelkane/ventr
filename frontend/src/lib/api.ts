import type { Company } from '$lib/types.js';
import type { CompanyPair } from '$lib/types.js';
import type { CompanyCreate } from '$lib/types.js';
import type { CreateCompanyResponse } from '$lib/types.js';
import type { VoteRequest } from '$lib/types.js';
import type { VoteResponse } from '$lib/types.js';

// Configuration
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Custom error class
export class ApiError extends Error {
    constructor(
        message: string,
        public status: number,
        public data?: any
    ) {
        super(message);
        this.name = 'ApiError';
    }
}

// Helper function for making requests
async function apiRequest<T>(
    endpoint: string,
    options: RequestInit = {}
): Promise<T> {
    const url = `${API_BASE}${endpoint}`;
    
    const config: RequestInit = {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        },
        ...options,
    };

    try {
        const response = await fetch(url, config);
        
        if (!response.ok) {
            let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
            let errorData;
            
            try {
                errorData = await response.json();
                if (errorData.detail) {
                    errorMessage = errorData.detail;
                }
            } catch {
                // If JSON parsing fails, use the default error message
            }
            
            throw new ApiError(errorMessage, response.status, errorData);
        }

        // Handle empty responses (like 204 No Content)
        if (response.status === 204) {
            return {} as T;
        }

        return await response.json();
    } catch (error) {
        if (error instanceof ApiError) {
            throw error;
        }
        
        // Network or other errors
        throw new ApiError(
            error instanceof Error ? error.message : 'Network error',
            0
        );
    }
}

// API methods
export const api = {
    // Company endpoints
    async getCompanyPair(): Promise<CompanyPair> {
        return apiRequest<CompanyPair>('/companies/pair');
    },

    async getAllCompanies(): Promise<Company[]> {
        return apiRequest<Company[]>('/companies');
    },

    async getLeaderboard(): Promise<Company[]> {
        return apiRequest<Company[]>('/leaderboard');
    },

    async createCompany(company: CompanyCreate): Promise<CreateCompanyResponse> {
        return apiRequest<CreateCompanyResponse>('/companies', {
            method: 'POST',
            body: JSON.stringify(company),
        });
    },

    // Vote endpoints
    async submitVote(vote: VoteRequest): Promise<VoteResponse> {
        return apiRequest<VoteResponse>('/votes', {
            method: 'POST',
            body: JSON.stringify(vote),
        });
    },

    // Health check
    async healthCheck(): Promise<{ status: string }> {
        return apiRequest<{ status: string }>('/health');
    },
};

// Convenience functions for common patterns
export const voting = {
    /**
     * Submit a vote and get the next company pair
     */
    async voteAndGetNext(winnerId: number, loserId: number, reasoning?: string): Promise<{
        voteResult: VoteResponse;
        nextPair: CompanyPair;
    }> {
        const voteResult = await api.submitVote({ 
            winner_id: winnerId, 
            loser_id: loserId
        });
        
        const nextPair = await api.getCompanyPair();
        
        return { voteResult, nextPair };
    },

    /**
     * Get a company pair with error handling and retry logic
     */
    async getCompanyPairWithRetry(maxRetries: number = 3): Promise<CompanyPair | null> {
        for (let i = 0; i < maxRetries; i++) {
            try {
                return await api.getCompanyPair();
            } catch (error) {
                console.warn(`Attempt ${i + 1} failed:`, error);
                if (i === maxRetries - 1) {
                    return null;
                }
                // Wait before retry (exponential backoff)
                await new Promise(resolve => setTimeout(resolve, Math.pow(2, i) * 1000));
            }
        }
        return null;
    }
};

// Export everything as default for convenience
export default api;