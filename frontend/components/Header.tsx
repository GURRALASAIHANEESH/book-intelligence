// frontend/components/Header.tsx
'use client';

import { useState, useEffect, useCallback } from 'react';
import Link from 'next/link';

const NAV_LINKS = [
    { label: 'Library', href: '/' },
    { label: 'Ask AI', href: '/qa' },
] as const;

const STORAGE_KEY = 'bookiq-dark-mode';

export default function Header() {
    const [isDark, setIsDark] = useState(false);
    const [isMenuOpen, setIsMenuOpen] = useState(false);

    useEffect(() => {
        const stored = localStorage.getItem(STORAGE_KEY);
        if (stored === 'true') {
            document.documentElement.classList.add('dark');
            setIsDark(true);
        } else if (stored === 'false') {
            document.documentElement.classList.remove('dark');
            setIsDark(false);
        } else {
            const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            document.documentElement.classList.toggle('dark', prefersDark);
            setIsDark(prefersDark);
        }
    }, []);

    const toggleDarkMode = useCallback(() => {
        setIsDark((prev) => {
            const next = !prev;
            document.documentElement.classList.toggle('dark', next);
            localStorage.setItem(STORAGE_KEY, String(next));
            return next;
        });
    }, []);

    const toggleMenu = useCallback(() => {
        setIsMenuOpen((prev) => !prev);
    }, []);

    return (
        <header className="sticky top-0 z-50 bg-white dark:bg-[#1c1b19] border-b border-border-subtle">
            <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
                <div className="flex h-14 items-center justify-between">
                    <div className="flex items-center gap-6">
                        <Link href="/" className="flex items-center gap-2">
                            <svg
                                viewBox="0 0 24 24"
                                width={28}
                                height={28}
                                fill="none"
                                stroke="currentColor"
                                strokeWidth={1.5}
                                className="text-primary"
                            >
                                <rect x={2} y={3} width={9} height={18} rx={1} />
                                <rect x={13} y={3} width={9} height={18} rx={1} />
                            </svg>
                            <span className="font-[var(--font-display)] text-lg font-semibold text-primary">
                                BookIQ
                            </span>
                        </Link>

                        <nav className="hidden md:flex items-center gap-4">
                            {NAV_LINKS.map((link) => (
                                <Link
                                    key={link.href}
                                    href={link.href}
                                    className="text-sm font-medium text-text-muted hover:text-[#28251d] dark:text-[#797876] dark:hover:text-[#cdccca] transition-colors"
                                >
                                    {link.label}
                                </Link>
                            ))}
                        </nav>
                    </div>

                    <div className="flex items-center gap-2">
                        <button
                            onClick={toggleDarkMode}
                            aria-label="Toggle dark mode"
                            className="rounded-md p-2 text-text-muted hover:text-[#28251d] dark:text-[#797876] dark:hover:text-[#cdccca] transition-colors"
                        >
                            {isDark ? (
                                <svg
                                    width={18}
                                    height={18}
                                    viewBox="0 0 24 24"
                                    fill="none"
                                    stroke="currentColor"
                                    strokeWidth={2}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                >
                                    <circle cx={12} cy={12} r={5} />
                                    <line x1={12} y1={1} x2={12} y2={3} />
                                    <line x1={12} y1={21} x2={12} y2={23} />
                                    <line x1={4.22} y1={4.22} x2={5.64} y2={5.64} />
                                    <line x1={18.36} y1={18.36} x2={19.78} y2={19.78} />
                                    <line x1={1} y1={12} x2={3} y2={12} />
                                    <line x1={21} y1={12} x2={23} y2={12} />
                                    <line x1={4.22} y1={19.78} x2={5.64} y2={18.36} />
                                    <line x1={18.36} y1={5.64} x2={19.78} y2={4.22} />
                                </svg>
                            ) : (
                                <svg
                                    width={18}
                                    height={18}
                                    viewBox="0 0 24 24"
                                    fill="none"
                                    stroke="currentColor"
                                    strokeWidth={2}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                >
                                    <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
                                </svg>
                            )}
                        </button>

                        <button
                            onClick={toggleMenu}
                            aria-label="Toggle navigation menu"
                            className="md:hidden rounded-md p-2 text-text-muted hover:text-[#28251d] dark:text-[#797876] dark:hover:text-[#cdccca] transition-colors"
                        >
                            <svg
                                width={20}
                                height={20}
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth={2}
                                strokeLinecap="round"
                                strokeLinejoin="round"
                            >
                                {isMenuOpen ? (
                                    <>
                                        <line x1={18} y1={6} x2={6} y2={18} />
                                        <line x1={6} y1={6} x2={18} y2={18} />
                                    </>
                                ) : (
                                    <>
                                        <line x1={3} y1={6} x2={21} y2={6} />
                                        <line x1={3} y1={12} x2={21} y2={12} />
                                        <line x1={3} y1={18} x2={21} y2={18} />
                                    </>
                                )}
                            </svg>
                        </button>
                    </div>
                </div>

                {isMenuOpen && (
                    <nav className="md:hidden border-t border-border-subtle py-3 space-y-1">
                        {NAV_LINKS.map((link) => (
                            <Link
                                key={link.href}
                                href={link.href}
                                onClick={() => setIsMenuOpen(false)}
                                className="block rounded-md px-3 py-2 text-sm font-medium text-text-muted hover:text-[#28251d] hover:bg-surface dark:text-[#797876] dark:hover:text-[#cdccca] dark:hover:bg-[#28261f] transition-colors"
                            >
                                {link.label}
                            </Link>
                        ))}
                    </nav>
                )}
            </div>
        </header>
    );
}