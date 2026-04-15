// frontend/components/BookGrid.tsx
'use client';

import BookCard from '@/components/BookCard';
import SkeletonCard from '@/components/SkeletonCard';
import type { BookListItem } from '@/lib/types';

interface BookGridProps {
    books: BookListItem[];
    isLoading: boolean;
    skeletonCount?: number;
}

export default function BookGrid({
    books,
    isLoading,
    skeletonCount = 10,
}: BookGridProps) {
    return (
        <>
            <div
                className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5"
                role="list"
                aria-label="Book listing"
            >
                {isLoading ? (
                    <SkeletonCard count={skeletonCount} />
                ) : (
                    books.map((book) => (
                        <div key={book.id} role="listitem">
                            <BookCard book={book} />
                        </div>
                    ))
                )}
            </div>
        </>
    );
}