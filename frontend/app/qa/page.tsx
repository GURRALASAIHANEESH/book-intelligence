'use client';

import { useCallback, useRef, useState } from 'react';
import { v4 as uuidv4 } from 'uuid';
import ChatMessage from '@/components/ChatMessage';
import { queryRag } from '@/lib/api';
import type { RagSource } from '@/lib/types';

interface ChatMessageItem {
    id: string;
    type: 'user' | 'assistant';
    content: string;
    sources?: RagSource[];
    fromCache?: boolean;
    modelUsed?: string;
    isLoading?: boolean;
}

const suggestedQuestions = [
    'What fantasy books are available?',
    'Which books have the highest ratings?',
    'Recommend a mystery novel',
    'What books are suitable for young adults?',
    'Which books are about love and romance?',
];

export default function QAPage() {
    const [messages, setMessages] = useState<ChatMessageItem[]>([]);
    const [inputValue, setInputValue] = useState('');
    const [isSending, setIsSending] = useState(false);

    const sessionId = useRef(uuidv4());
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    const handleSend = useCallback(
        async (question: string) => {
            const trimmed = question.trim();
            if (!trimmed || isSending) return;

            const userMsgId = uuidv4();
            const assistantMsgId = uuidv4();

            const userMessage: ChatMessageItem = {
                id: userMsgId,
                type: 'user',
                content: trimmed,
            };

            const placeholderMessage: ChatMessageItem = {
                id: assistantMsgId,
                type: 'assistant',
                content: '',
                isLoading: true,
            };

            setMessages((prev) => [...prev, userMessage, placeholderMessage]);
            setInputValue('');
            setIsSending(true);

            setTimeout(scrollToBottom, 50);

            try {
                const response = await queryRag({
                    question: trimmed,
                    session_id: sessionId.current,
                    top_k: 5,
                });

                setMessages((prev) =>
                    prev.map((msg) =>
                        msg.id === assistantMsgId
                            ? {
                                ...msg,
                                content: response.answer,
                                sources: response.sources,
                                fromCache: false,
                                modelUsed: undefined,
                                isLoading: false,
                            }
                            : msg
                    )
                );
            } catch {
                setMessages((prev) =>
                    prev.map((msg) =>
                        msg.id === assistantMsgId
                            ? {
                                ...msg,
                                content:
                                    'Failed to get an answer. Please try again.',
                                isLoading: false,
                            }
                            : msg
                    )
                );
            } finally {
                setIsSending(false);
                setTimeout(scrollToBottom, 50);
            }
        },
        [isSending]
    );

    const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault();
        handleSend(inputValue);
    };

    return (
        <main
            className="mx-auto max-w-3xl px-4 sm:px-6 py-8 flex flex-col"
            style={{ height: 'calc(100vh - 3.5rem)' }}
        >
            <div className="mb-6">
                <h1 className="text-2xl font-bold font-['var(--font-display)'] text-[#28251d] dark:text-[#cdccca]">
                    Ask About Books
                </h1>
                <p className="mt-1 text-sm text-[#7a7974]">
                    Ask any question about the books in the library
                </p>
            </div>

            <div
                className="mb-4 flex-1 space-y-4 overflow-y-auto pr-1"
                role="list"
            >
                {messages.length === 0 && (
                    <div className="py-8">
                        <p className="mb-4 text-center text-sm text-[#7a7974]">
                            Try asking one of these:
                        </p>
                        <div className="flex flex-wrap justify-center gap-2">
                            {suggestedQuestions.map((q) => (
                                <button
                                    key={q}
                                    className="btn-secondary px-3 py-1.5 text-xs"
                                    onClick={() => handleSend(q)}
                                >
                                    {q}
                                </button>
                            ))}
                        </div>
                    </div>
                )}

                {messages.map((message) => (
                    <ChatMessage key={message.id} message={message} />
                ))}
                <div ref={messagesEndRef} />
            </div>

            <form
                onSubmit={handleSubmit}
                className="mt-4 flex items-center gap-2 border-t border-neutral-200 dark:border-neutral-800 pt-4 shrink-0"
            >
                <input
                    type="text"
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    placeholder="Ask a question about the books..."
                    className="input flex-1 min-w-0 pl-3"
                    disabled={isSending}
                    aria-label="Your question"
                />
                <button
                    type="submit"
                    disabled={isSending || !inputValue.trim()}
                    className="btn-primary shrink-0"
                    aria-label="Send question"
                >
                    Send
                </button>
            </form>

            <p className="mt-2 text-center text-[10px] text-[#bab9b4]">
                Answers are generated from indexed books only. Sources shown for
                transparency.
            </p>
        </main>
    );
}