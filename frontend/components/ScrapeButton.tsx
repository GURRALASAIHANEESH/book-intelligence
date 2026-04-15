// frontend/components/ScrapeButton.tsx
'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { triggerScrape, fetchTaskStatus } from '@/lib/api';

interface ScrapeButtonProps {
    onScrapeComplete?: () => void;
}

const STATUS_MESSAGES: Record<string, string> = {
    PENDING: 'Waiting to start...',
    STARTED: 'Scraping books...',
    SUCCESS: 'Library synced successfully',
    FAILURE: 'Scrape failed. Check logs.',
    RETRY: 'Retrying...',
};

export default function ScrapeButton({ onScrapeComplete }: ScrapeButtonProps) {
    const [isScraping, setIsScraping] = useState(false);
    const [taskId, setTaskId] = useState<string | null>(null);
    const [taskStatus, setTaskStatus] = useState<string | null>(null);
    const [statusMessage, setStatusMessage] = useState('');
    const [error, setError] = useState<string | null>(null);
    const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

    useEffect(() => {
        return () => {
            if (intervalRef.current) {
                clearInterval(intervalRef.current);
            }
        };
    }, []);

    const handleScrape = useCallback(async () => {
        if (isScraping) return;

        setIsScraping(true);
        setError(null);
        setTaskStatus(null);
        setStatusMessage('');

        try {
            const response = await triggerScrape(10);
            const id = response.task_id;
            setTaskId(id);
            setTaskStatus('queued');
            setStatusMessage(response.message);

            intervalRef.current = setInterval(async () => {
                try {
                    const result = await fetchTaskStatus(id);
                    setTaskStatus(result.status);
                    setStatusMessage(STATUS_MESSAGES[result.status] ?? result.status);

                    if (result.status === 'SUCCESS') {
                        if (intervalRef.current) {
                            clearInterval(intervalRef.current);
                            intervalRef.current = null;
                        }
                        setIsScraping(false);
                        onScrapeComplete?.();
                    }

                    if (result.status === 'FAILURE') {
                        if (intervalRef.current) {
                            clearInterval(intervalRef.current);
                            intervalRef.current = null;
                        }
                        setIsScraping(false);
                    }
                } catch {
                    if (intervalRef.current) {
                        clearInterval(intervalRef.current);
                        intervalRef.current = null;
                    }
                    setError('Failed to check task status');
                    setIsScraping(false);
                }
            }, 3000);
        } catch (err) {
            setError(
                err instanceof Error ? err.message : 'Failed to start library sync'
            );
            setIsScraping(false);
        }
    }, [isScraping, onScrapeComplete]);

    return (
        <div className="flex flex-col items-end gap-1">
            <button
                className="btn-primary"
                onClick={handleScrape}
                disabled={isScraping}
                aria-busy={isScraping}
            >
                {isScraping ? 'Syncing...' : 'Sync Library'}
            </button>

            {taskStatus && statusMessage && taskStatus !== 'SUCCESS' && taskStatus !== 'FAILURE' && !error && (
                <span className="text-xs text-[#7a7974]">
                    Status: {statusMessage}
                </span>
            )}

            {taskStatus === 'SUCCESS' && (
                <span className="text-xs text-[#437a22]">Sync complete</span>
            )}

            {(taskStatus === 'FAILURE' || error) && (
                <span className="text-xs text-red-500">
                    {error ?? statusMessage}
                </span>
            )}
        </div>
    );
}