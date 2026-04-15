// frontend/app/layout.tsx
import type { Metadata } from 'next';
import { Inter, Playfair_Display } from 'next/font/google';
import Header from '@/components/Header';
import './globals.css';

const inter = Inter({
    weight: ['400', '500', '600'],
    variable: '--font-body',
    display: 'swap',
    subsets: ['latin'],
});

const playfairDisplay = Playfair_Display({
    weight: ['400', '700'],
    variable: '--font-display',
    display: 'swap',
    subsets: ['latin'],
});

export const metadata: Metadata = {
    title: 'Book Intelligence Platform',
    description: 'AI-powered book discovery and question answering',
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en" className={`${inter.variable} ${playfairDisplay.variable}`}>
            <body className="font-sans">
                <Header />
                <main className="min-h-screen">{children}</main>
            </body>
        </html>
    );
}