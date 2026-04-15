// frontend/lib/api.ts
import axios from 'axios';
import type {
    BookDetail,
    ChatHistoryResponse,
    PaginatedBooks,
    RagQueryResponse,
    RecommendationResponse,
    ScrapeResponse,
    TaskStatus,
} from '@/lib/types';

const apiClient = axios.create({
    baseURL: process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8001',
    headers: { 'Content-Type': 'application/json' },
    timeout: 30000,
});

apiClient.interceptors.request.use((config) => {
    if (process.env.NODE_ENV === 'development') {
        console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
    }
    return config;
});

apiClient.interceptors.response.use(
    (response) => response,
    (error) => {
        if (axios.isAxiosError(error) && error.response) {
            const data = error.response.data as Record<string, unknown> | undefined;
            const message =
                typeof data?.error === 'string' ? data.error : 'Request failed';
            throw new Error(message);
        }
        throw new Error('Network error — check if the backend is running');
    }
);

export async function fetchBooks(params?: {
    page?: number;
    search?: string;
    genre?: string;
    min_rating?: number;
    max_rating?: number;
    ordering?: string;
}): Promise<PaginatedBooks> {
    const response = await apiClient.get<PaginatedBooks>('/api/v1/books/', {
        params,
    });
    return response.data;
}

export async function fetchBookDetail(id: number): Promise<BookDetail> {
    const response = await apiClient.get<BookDetail>(`/api/v1/books/${id}/`);
    return response.data;
}

export async function fetchRecommendations(
    id: number
): Promise<RecommendationResponse> {
    const response = await apiClient.get<RecommendationResponse>(
        `/api/v1/books/${id}/recommendations/`
    );
    return response.data;
}

export async function triggerScrape(maxPages: number): Promise<ScrapeResponse> {
    const response = await apiClient.post<ScrapeResponse>('/api/v1/books/scrape/', {
        max_pages: maxPages,
    });
    return response.data;
}

export async function fetchTaskStatus(taskId: string): Promise<TaskStatus> {
    const response = await apiClient.get<TaskStatus>(`/api/v1/tasks/${taskId}/`);
    return response.data;
}

export async function queryRag(payload: {
    question: string;
    session_id?: string;
    top_k?: number;
}): Promise<RagQueryResponse> {
    const response = await apiClient.post<RagQueryResponse>(
        '/api/v1/rag/query/',
        payload
    );
    return response.data;
}

export async function fetchChatHistory(
    sessionId: string
): Promise<ChatHistoryResponse> {
    const response = await apiClient.get<ChatHistoryResponse>(
        `/api/v1/rag/history/${sessionId}/`
    );
    return response.data;
}

export default apiClient;