// frontend/app/page.tsx
'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import BookCard from '@/components/BookCard';
import SkeletonCard from '@/components/SkeletonCard';
import { fetchBooks, triggerScrape, fetchTaskStatus } from '@/lib/api';
import type { BookListItem } from '@/lib/types';

const PAGE_SIZE = 20;

export default function DashboardPage() {
    const [books, setBooks] = useState<BookListItem[]>([]);
    const [totalCount, setTotalCount] = useState(0);
    const [currentPage, setCurrentPage] = useState(1);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [searchQuery, setSearchQuery] = useState('');
    const [debouncedSearch, setDebouncedSearch] = useState('');
    const [selectedGenre, setSelectedGenre] = useState('');
    const [minRating, setMinRating] = useState('');
    const [scrapeStatus, setScrapeStatus] = useState<{
        taskId: string;
        status: string;
        message: string;
    } | null>(null);
    const [isScraping, setIsScraping] = useState(false);
    const [scrapeError, setScrapeError] = useState<string | null>(null);

    const pollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

    useEffect(() => {
        const timeout = setTimeout(() => {
            setDebouncedSearch(searchQuery);
        }, 500);
        return () => clearTimeout(timeout);
    }, [searchQuery]);

    const loadBooks = useCallback(async () => {
        setIsLoading(true);
        setError(null);
        try {
            const params: Record<string, string | number | undefined> = {
                page: currentPage,
                search: debouncedSearch || undefined,
                genre: selectedGenre || undefined,
                min_rating: minRating ? Number(minRating) : undefined,
            };
            const response = await fetchBooks(params);
            setBooks(response.results);
            setTotalCount(response.count);
        } catch (err) {
            const message =
                err instanceof Error ? err.message : 'Failed to load books';
            setError(message);
        } finally {
            setIsLoading(false);
        }
    }, [currentPage, debouncedSearch, selectedGenre, minRating]);

    useEffect(() => {
        loadBooks();
    }, [loadBooks]);

    useEffect(() => {
        return () => {
            if (pollIntervalRef.current) {
                clearInterval(pollIntervalRef.current);
            }
        };
    }, []);

    const handleScrape = async () => {
        setIsScraping(true);
        setScrapeError(null);
        setScrapeStatus(null);

        try {
            const response = await triggerScrape(10);
            setScrapeStatus({
                taskId: response.task_id,
                status: response.status,
                message: response.message,
            });

            const taskId = response.task_id;

            if (pollIntervalRef.current) {
                clearInterval(pollIntervalRef.current);
            }

            pollIntervalRef.current = setInterval(async () => {
                try {
                    const taskStatus = await fetchTaskStatus(taskId);
                    setScrapeStatus((prev) =>
                        prev
                            ? { ...prev, status: taskStatus.status }
                            : { taskId, status: taskStatus.status, message: '' }
                    );

                    if (
                        taskStatus.status === 'SUCCESS' ||
                        taskStatus.status === 'FAILURE'
                    ) {
                        if (pollIntervalRef.current) {
                            clearInterval(pollIntervalRef.current);
                            pollIntervalRef.current = null;
                        }
                        setIsScraping(false);
                        if (taskStatus.status === 'SUCCESS') {
                            loadBooks();
                        }
                    }
                } catch {
                    if (pollIntervalRef.current) {
                        clearInterval(pollIntervalRef.current);
                        pollIntervalRef.current = null;
                    }
                    setIsScraping(false);
                }
            }, 3000);
        } catch (err) {
            const message =
                err instanceof Error ? err.message : 'Failed to start scrape';
            setScrapeError(message);
            setIsScraping(false);
        }
    };

    const clearFilters = () => {
        setSearchQuery('');
        setDebouncedSearch('');
        setSelectedGenre('');
        setMinRating('');
        setCurrentPage(1);
    };

    const hasActiveFilters = searchQuery || selectedGenre || minRating;
    const totalPages = Math.ceil(totalCount / PAGE_SIZE);

    return (
        <main className="mx-auto max-w-[1200px] px-4 py-8">
            <div className="mb-8 flex items-start justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-[#28251d] font-['var(--font-display)'] dark:text-[#cdccca]">
                        Book Library
                    </h1>
                    <p className="mt-1 text-sm text-[#7a7974]">
                        {totalCount} books indexed
                    </p>
                </div>
                <div className="text-right">
                    <button
                        className="btn-primary"
                        onClick={handleScrape}
                        disabled={isScraping}
                    >
                        {isScraping ? 'Scraping...' : 'Sync Library'}
                    </button>
                    {scrapeStatus && (
                        <span className="mt-1 block text-xs text-[#7a7974]">
                            {scrapeStatus.status}: {scrapeStatus.message}
                        </span>
                    )}
                    {scrapeError && (
                        <span className="mt-1 block text-xs text-red-500">
                            {scrapeError}
                        </span>
                    )}
                </div>
            </div>

            <div className="mb-6 flex flex-wrap gap-3">
                <input
                    className="input-field max-w-xs"
                    placeholder="Search books..."
                    value={searchQuery}
                    onChange={(e) => {
                        setSearchQuery(e.target.value);
                        setCurrentPage(1);
                    }}
                />
                <input
                    className="input-field max-w-[160px]"
                    placeholder="Genre..."
                    value={selectedGenre}
                    onChange={(e) => {
                        setSelectedGenre(e.target.value);
                        setCurrentPage(1);
                    }}
                />
                <input
                    type="number"
                    min="0"
                    max="5"
                    step="0.5"
                    className="input-field w-24"
                    placeholder="Min rating"
                    value={minRating}
                    onChange={(e) => {
                        setMinRating(e.target.value);
                        setCurrentPage(1);
                    }}
                />
                {hasActiveFilters && (
                    <button className="btn-secondary text-sm" onClick={clearFilters}>
                        Clear filters
                    </button>
                )}
            </div>

            {isLoading ? (
                <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
                    <SkeletonCard count={10} />
                </div>
            ) : error ? (
                <div className="py-16 text-center">
                    <p className="mb-4 text-[#7a7974]">{error}</p>
                    <button className="btn-secondary" onClick={() => loadBooks()}>
                        Retry
                    </button>
                </div>
            ) : books.length === 0 ? (
                <div className="py-16 text-center">
                    <p className="text-[#7a7974]">
                        No books found. Try adjusting your filters or sync the library.
                    </p>
                </div>
            ) : (
                <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
                    {books.map((book) => (
                        <BookCard key={book.id} book={book} />
                    ))}
                </div>
            )}

            {totalCount > PAGE_SIZE && (
                <div className="mt-8 flex items-center justify-center gap-2">
                    <button
                        className="btn-secondary"
                        disabled={currentPage === 1}
                        onClick={() => setCurrentPage((p) => p - 1)}
                    >
                        Prev
                    </button>
                    <span className="text-sm text-[#7a7974]">
                        Page {currentPage} of {totalPages}
                    </span>
                    <button
                        className="btn-secondary"
                        disabled={currentPage === totalPages}
                        onClick={() => setCurrentPage((p) => p + 1)}
                    >
                        Next
                    </button>
                </div>
            )}
        </main>
    );
}