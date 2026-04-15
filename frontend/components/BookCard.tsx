// frontend/components/BookCard.tsx
'use client';

import { useState } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import type { BookListItem } from '@/lib/types';
import { RatingStars } from '@/components/RatingStars';

interface BookCardProps {
    book: BookListItem;
}

export default function BookCard({ book }: BookCardProps) {
    const [imgSrc, setImgSrc] = useState(
        book.cover_image_url || 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="200" height="300" viewBox="0 0 200 300"%3E%3Crect width="200" height="300" fill="%23f3f0ec"/%3E%3C/svg%3E'
    )

    return (
        <Link
            href={`/books/${book.id}`}
            className="card block overflow-hidden group"
        >
            <div className="overflow-hidden">
                <Image
                    src={imgSrc}
                    alt={book.title}
                    width={200}
                    height={300}
                    className="w-full object-cover aspect-[2/3] group-hover:scale-105 transition-transform duration-300"
                    onError={() => setImgSrc('/placeholder.png')}
                />
            </div>

            <div className="p-4 space-y-2">
                <p className="text-sm font-semibold text-[#28251d] dark:text-[#cdccca] line-clamp-2 leading-snug">
                    {book.title}
                </p>

                <p className="text-xs text-text-muted">
                    {book.author || 'Unknown author'}
                </p>

                <div className="flex gap-1 flex-wrap">
                    {book.ai_genre ? (
                        <span className="badge-primary">{book.ai_genre}</span>
                    ) : book.genre ? (
                        <span className="badge bg-[#f3f0ec] text-text-muted">
                            {book.genre}
                        </span>
                    ) : null}
                </div>

                <div className="flex items-center justify-between mt-2">
                    {book.rating !== null && <RatingStars rating={book.rating} />}
                    {book.is_ai_processed && (
                        <span
                            className="w-2 h-2 rounded-full bg-primary"
                            title="AI processed"
                        />
                    )}
                </div>
            </div>
        </Link>
    );
}