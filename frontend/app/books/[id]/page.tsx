// frontend/app/books/[id]/page.tsx
'use client';

import { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { RatingStars } from '@/components/RatingStars';
import {
    fetchBookDetail,
    fetchRecommendations,
    queryRag,
} from '@/lib/api';
import type {
    BookDetail,
    RagSource,
    Recommendation,
} from '@/lib/types';

export default function BookDetailPage() {
    const { id } = useParams<{ id: string }>();
    const bookId = Number(id);

    const [book, setBook] = useState<BookDetail | null>(null);
    const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
    const [isLoadingBook, setIsLoadingBook] = useState(true);
    const [isLoadingRecs, setIsLoadingRecs] = useState(true);
    const [bookError, setBookError] = useState<string | null>(null);

    const [inlineQuestion, setInlineQuestion] = useState('');
    const [inlineAnswer, setInlineAnswer] = useState<string | null>(null);
    const [inlineSources, setInlineSources] = useState<RagSource[]>([]);
    const [isAskingInline, setIsAskingInline] = useState(false);
    const [inlineError, setInlineError] = useState<string | null>(null);

    const loadData = useCallback(async () => {
        const [bookResult, recsResult] = await Promise.allSettled([
            fetchBookDetail(bookId),
            fetchRecommendations(bookId),
        ]);

        if (bookResult.status === 'fulfilled') {
            setBook(bookResult.value);
        } else {
            setBookError(
                bookResult.reason instanceof Error
                    ? bookResult.reason.message
                    : 'Failed to load book details'
            );
        }

        if (recsResult.status === 'fulfilled') {
            setRecommendations(recsResult.value.recommendations);
        }

        setIsLoadingBook(false);
        setIsLoadingRecs(false);
    }, [bookId]);

    useEffect(() => {
        loadData();
    }, [loadData]);

    async function handleInlineAsk(e: React.FormEvent) {
        e.preventDefault();
        if (!inlineQuestion.trim()) return;
        setIsAskingInline(true);
        setInlineError(null);
        setInlineAnswer(null);
        setInlineSources([]);
        try {
            const response = await queryRag({ question: inlineQuestion, top_k: 5 });
            setInlineAnswer(response.answer);
            setInlineSources(response.sources);
        } catch (err) {
            setInlineError(
                err instanceof Error ? err.message : 'Failed to get an answer'
            );
        } finally {
            setIsAskingInline(false);
        }
    }

    if (isLoadingBook) {
        return (
            <main className="mx-auto max-w-5xl px-4 py-8">
                <div className="flex gap-8">
                    <div className="skeleton h-72 w-48 flex-shrink-0 rounded-lg" />
                    <div className="flex-1 space-y-4">
                        <div className="skeleton h-8 w-3/4 rounded" />
                        <div className="skeleton h-4 w-1/2 rounded" />
                        <div className="skeleton h-4 w-1/3 rounded" />
                    </div>
                </div>
            </main>
        );
    }

    if (bookError || !book) {
        return (
            <main className="mx-auto max-w-5xl px-4 py-8">
                <Link
                    href="/"
                    className="mb-4 inline-block text-sm text-brand hover:underline"
                >
                    Back to Library
                </Link>
                <div className="py-16 text-center">
                    <p className="text-neutral-500">{bookError ?? 'Book not found'}</p>
                </div>
            </main>
        );
    }

    return (
        <main className="mx-auto max-w-5xl space-y-8 px-4 py-8">
            <Link
                href="/"
                className="inline-block text-sm text-brand hover:underline"
            >
                Back to Library
            </Link>

            <div className="flex flex-col gap-6 sm:flex-row">
                <div className="flex h-64 w-44 flex-shrink-0 items-center justify-center overflow-hidden rounded-lg bg-neutral-100 dark:bg-neutral-800">
                    {book.cover_image_url ? (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img
                            src={book.cover_image_url}
                            alt={book.title}
                            className="h-full w-full object-cover"
                            onError={(e) => {
                                (e.target as HTMLImageElement).style.display = 'none';
                            }}
                        />
                    ) : (
                        <div className="flex h-full w-full items-center justify-center text-neutral-300 dark:text-neutral-600">
                            <svg
                                className="h-12 w-12"
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                                aria-hidden="true"
                            >
                                <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={1.2}
                                    d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
                                />
                            </svg>
                        </div>
                    )}
                </div>

                <div className="flex flex-col gap-3">
                    <h1 className="text-xl font-semibold leading-snug">{book.title}</h1>
                    <p className="text-sm text-neutral-600 dark:text-neutral-400">
                        {book.author || 'Unknown author'}
                    </p>
                    {book.price && (
                        <p className="text-sm text-neutral-500">&pound;{book.price}</p>
                    )}
                    <RatingStars rating={book.rating ?? 0} />
                    <div className="flex flex-wrap gap-2 text-xs">
                        {book.ai_genre && (
                            <span className="rounded-full bg-brand/10 px-3 py-1 font-medium text-brand dark:text-brand-highlight">
                                {book.ai_genre}
                            </span>
                        )}
                        {book.genre && book.genre !== book.ai_genre && (
                            <span className="rounded-full bg-neutral-100 px-3 py-1 text-neutral-600 dark:bg-neutral-800 dark:text-neutral-400">
                                {book.genre}
                            </span>
                        )}
                    </div>
                    <div className="flex gap-3 text-xs text-neutral-400">
                        {book.is_ai_processed && <span>AI Processed</span>}
                        {book.is_embedded && <span>Searchable</span>}
                    </div>
                    {book.book_url && (
                        <a
                            href={book.book_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="w-fit text-xs text-brand hover:underline"
                        >
                            View original source
                        </a>
                    )}
                </div>
            </div>

            {book.ai_summary && (
                <section className="card space-y-2 p-5">
                    <h2 className="text-sm font-semibold uppercase tracking-wider text-neutral-500 dark:text-neutral-400">
                        AI Summary
                    </h2>
                    <p className="text-sm leading-relaxed text-neutral-700 dark:text-neutral-300">
                        {book.ai_summary}
                    </p>
                </section>
            )}

            {book.description && (
                <section className="space-y-2">
                    <h2 className="text-base font-semibold">Description</h2>
                    <p className="text-sm leading-relaxed text-neutral-600 dark:text-neutral-400">
                        {book.description}
                    </p>
                </section>
            )}

            <section className="space-y-4">
                <h2 className="text-base font-semibold">Similar Books</h2>
                {isLoadingRecs ? (
                    <div className="flex gap-4">
                        {Array.from({ length: 4 }, (_, i) => (
                            <div key={i} className="w-36 flex-shrink-0 space-y-2">
                                <div className="skeleton h-52 w-full rounded-lg" />
                                <div className="skeleton h-3 w-3/4 rounded" />
                            </div>
                        ))}
                    </div>
                ) : recommendations.length === 0 ? (
                    <p className="text-sm text-neutral-400">
                        No recommendations available yet.
                    </p>
                ) : (
                    <div className="flex gap-4 overflow-x-auto pb-2">
                        {recommendations.map((rec) => (
                            <Link
                                key={rec.id}
                                href={`/books/${rec.id}`}
                                className="card w-36 flex-shrink-0 overflow-hidden transition-shadow hover:shadow-md"
                            >
                                <div className="flex h-52 items-center justify-center overflow-hidden bg-neutral-100 dark:bg-neutral-800">
                                    {rec.cover_image_url ? (
                                        // eslint-disable-next-line @next/next/no-img-element
                                        <img
                                            src={rec.cover_image_url}
                                            alt={rec.title}
                                            className="h-full w-full object-cover"
                                            loading="lazy"
                                        />
                                    ) : (
                                        <span className="px-2 text-center text-xs text-neutral-400">
                                            {rec.title}
                                        </span>
                                    )}
                                </div>
                                <div className="p-2">
                                    <p className="line-clamp-2 text-xs font-medium">
                                        {rec.title}
                                    </p>
                                    <p className="mt-0.5 text-xs text-neutral-400">
                                        {rec.similarity_score != null
                                            ? `${Math.round(rec.similarity_score * 100)}% match`
                                            : null}
                                    </p>
                                </div>
                            </Link>
                        ))}
                    </div>
                )}
            </section>

            <section className="card space-y-4 p-5">
                <h2 className="text-base font-semibold">Ask About This Book</h2>
                <form onSubmit={handleInlineAsk} className="flex gap-2">
                    <input
                        className="input flex-1"
                        placeholder="Ask a question about this book..."
                        value={inlineQuestion}
                        onChange={(e) => setInlineQuestion(e.target.value)}
                        disabled={isAskingInline}
                        aria-label="Question about this book"
                    />
                    <button
                        type="submit"
                        className="btn-primary whitespace-nowrap"
                        disabled={isAskingInline || !inlineQuestion.trim()}
                    >
                        {isAskingInline ? 'Asking...' : 'Ask'}
                    </button>
                </form>
                {inlineError && (
                    <p className="text-sm text-red-500">{inlineError}</p>
                )}
                {inlineAnswer && (
                    <div className="space-y-3 rounded-md bg-neutral-50 p-4 dark:bg-neutral-800">
                        <p className="text-sm leading-relaxed">{inlineAnswer}</p>
                        {inlineSources.length > 0 && (
                            <div className="space-y-2 border-t border-neutral-200 pt-3 dark:border-neutral-700">
                                <p className="text-xs font-semibold uppercase tracking-wider text-neutral-400">
                                    Sources
                                </p>
                                {inlineSources.map((src, i) => (
                                    <div key={i} className="space-y-0.5 text-xs">
                                        <p className="font-medium text-brand">
                                            [{i + 1}] {src.book_title}
                                        </p>
                                        <p className="line-clamp-2 text-neutral-500 dark:text-neutral-400">
                                            {src.chunk_text}
                                        </p>
                                        <p className="text-neutral-300 dark:text-neutral-600">
                                            Relevance: {(src.similarity_score * 100).toFixed(1)}%
                                        </p>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </section>
        </main>
    );
}