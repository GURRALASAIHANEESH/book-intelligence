// frontend/lib/types.ts

export interface BookListItem {
    id: number;
    title: string;
    author: string;
    rating: number | null;
    num_reviews: number;
    genre: string;
    ai_genre: string;
    ai_genre_confidence: number | null;
    cover_image_url: string;
    book_url: string;
    is_embedded: boolean;
    is_ai_processed: boolean;
    scraped_at: string | null;
    created_at: string;
}

export interface BookDetail extends BookListItem {
    description: string;
    ai_summary: string;
    price: string | null;
    updated_at: string;
    chunk_count: number;
}

/* Fixed: simplified to match backend RAG response */
export interface RagSource {
    book_id: number;
    book_title: string;
    chunk_text: string;
    similarity_score: number;
}

export interface RagQueryResponse {
    question: string;
    answer: string;
    sources: RagSource[];
    from_cache: boolean;
    model_used: string;
}

export interface ChatMessage {
    id: number;
    question: string;
    answer: string;
    sources: RagSource[];
    model_used: string;
    from_cache: boolean;
    created_at: string;
}

export interface ChatHistoryResponse {
    session_id: string;
    messages: ChatMessage[];
    count: number;
}

/* Fixed: cover_image_url → cover_url */
export interface Recommendation {
    id: number;
    title: string;
    author: string;
    cover_image_url?: string
    genre: string;
    ai_genre: string;
    rating: number | null;
    similarity_score: number;
}

export interface RecommendationResponse {
    book_id: number;
    recommendations: Recommendation[];
}

export interface PaginatedBooks {
    count: number;
    next: string | null;
    previous: string | null;
    results: BookListItem[];
}

export interface ScrapeResponse {
    task_id: string;
    status: string;
    message: string;
}

export interface TaskStatus {
    task_id: string;
    status: 'PENDING' | 'STARTED' | 'SUCCESS' | 'FAILURE' | 'RETRY';
    result: Record<string, unknown> | string | null;
}

export interface ApiError {
    error: string;
}

/* Added: full backend-aligned Book model */
export interface Book {
    id: number;
    title: string;
    author: string;
    price: string;
    rating: number;
    availability: string;
    genre: string | null;
    ai_summary: string | null;
    cover_url: string | null;
    source_url: string;
    created_at: string;
    updated_at: string;
    is_ai_processed: boolean;
    is_embedded: boolean;
}