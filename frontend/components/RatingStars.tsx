// frontend/components/RatingStars.tsx
interface RatingStarsProps {
    rating: number | string;
    max?: number;
    size?: 'sm' | 'md';
}

export function RatingStars({ rating, max = 5, size = 'sm' }: RatingStarsProps) {
    const numericRating = Number(rating);

    if (isNaN(numericRating)) {
        return <span className="text-xs text-neutral-400">No rating</span>;
    }

    const clamped = Math.max(0, Math.min(numericRating, max));
    const filled = Math.round(clamped);
    const iconSize = size === 'md' ? 'w-5 h-5' : 'w-4 h-4';

    return (
        <span
            className="inline-flex items-center gap-0.5"
            aria-label={`Rating: ${clamped} out of ${max}`}
        >
            {Array.from({ length: max }, (_, i) => (
                <svg
                    key={i}
                    viewBox="0 0 24 24"
                    className={`${iconSize} ${i < filled
                            ? 'text-[#d19900]'
                            : 'text-neutral-300 dark:text-neutral-600'
                        }`}
                    fill="currentColor"
                    aria-hidden="true"
                >
                    <path d="M12 2l3.09 6.26L22 9.27l-5 4.87L18.18 22 12 18.27 5.82 22 7 14.14l-5-4.87 6.91-1.01L12 2z" />
                </svg>
            ))}
            <span className={`ml-1 text-neutral-500 dark:text-neutral-400 ${size === 'md' ? 'text-sm' : 'text-xs'}`}>
                ({clamped.toFixed(1)})
            </span>
        </span>
    );
}