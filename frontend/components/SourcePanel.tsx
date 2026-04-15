// frontend/components/SourcePanel.tsx
import Link from 'next/link';
import type { RagSource } from '@/lib/types';

interface SourcePanelProps {
    sources: RagSource[];
}

export function SourcePanel({ sources }: SourcePanelProps) {
    if (!sources || sources.length === 0) return null;

    return (
        <aside className="space-y-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-neutral-400 dark:text-neutral-500">
                Sources
            </h3>
            {sources.map((src, index) => (
                <div key={index} className="card space-y-1 p-3">
                    <Link
                        href={`/books/${src.book_id}`}
                        className="text-xs font-semibold text-[#01696f] hover:underline"
                    >
                        [{index + 1}] {src.book_title}
                    </Link>
                    <p className="line-clamp-3 text-xs leading-relaxed text-neutral-500 dark:text-neutral-400">
                        {src.chunk_text}
                    </p>
                    <p className="text-xs text-neutral-400 dark:text-neutral-500">
                        Relevance: {(src.similarity_score * 100).toFixed(1)}%
                    </p>
                </div>
            ))}
        </aside>
    );
}