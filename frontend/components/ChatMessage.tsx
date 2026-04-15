// frontend/components/ChatMessage.tsx
'use client';

import { useState } from 'react';
import { SourcePanel } from '@/components/SourcePanel';
import type { RagSource } from '@/lib/types';

interface ChatMessageProps {
    message: {
        id: string;
        type: 'user' | 'assistant';
        content: string;
        sources?: RagSource[];
        fromCache?: boolean;
        modelUsed?: string;
        isLoading?: boolean;
    };
}

export default function ChatMessage({ message }: ChatMessageProps) {
    const [isSourcesExpanded, setIsSourcesExpanded] = useState(false);

    if (message.type === 'user') {
        return (
            <div className="flex justify-end" role="listitem">
                <div className="max-w-[80%] rounded-2xl rounded-tr-sm bg-[#01696f] px-4 py-2.5 text-sm leading-relaxed text-white">
                    {message.content}
                </div>
            </div>
        );
    }

    return (
        <div className="flex justify-start" role="listitem">
            <div className="max-w-[85%]">
                <div className="card rounded-2xl rounded-tl-sm px-4 py-3 text-sm">
                    {message.isLoading ? (
                        <div
                            className="flex h-5 items-center gap-1"
                            aria-label="Loading response"
                        >
                            {[0, 1, 2].map((i) => (
                                <div
                                    key={i}
                                    className="h-2 w-2 animate-bounce rounded-full bg-[#01696f]"
                                    style={{ animationDelay: `${i * 0.15}s` }}
                                />
                            ))}
                        </div>
                    ) : (
                        <>
                            <p className="whitespace-pre-wrap leading-relaxed text-[#28251d] dark:text-[#cdccca]">
                                {message.content}
                            </p>

                            {message.sources && message.sources.length > 0 && (
                                <>
                                    <button
                                        className="mt-2 rounded text-xs text-[#01696f] hover:underline focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#01696f]"
                                        onClick={() => setIsSourcesExpanded((prev) => !prev)}
                                        aria-expanded={isSourcesExpanded}
                                    >
                                        {isSourcesExpanded
                                            ? 'Hide sources'
                                            : `Show ${message.sources.length} source(s)`}
                                    </button>
                                    {isSourcesExpanded && (
                                        <div className="mt-2 border-t border-black/[0.06] pt-2 dark:border-white/[0.06]">
                                            <SourcePanel sources={message.sources} />
                                        </div>
                                    )}
                                </>
                            )}

                            <div className="mt-2 flex gap-3 text-[10px] text-[#bab9b4]">
                                {message.fromCache && <span>Cached response</span>}
                                {message.modelUsed && <span>{message.modelUsed}</span>}
                            </div>
                        </>
                    )}
                </div>
            </div>
        </div>
    );
}