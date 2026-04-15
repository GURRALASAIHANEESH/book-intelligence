// frontend/components/SkeletonCard.tsx
interface SkeletonCardProps {
    count?: number;
}

export default function SkeletonCard({ count = 1 }: SkeletonCardProps) {
    return (
        <>
            {Array.from({ length: count }, (_, i) => (
                <div key={i} className="card p-0 overflow-hidden">
                    <div className="w-full aspect-[2/3] skeleton" />
                    <div className="p-4 space-y-3">
                        <div className="h-4 skeleton w-3/4 rounded" />
                        <div className="h-3 skeleton w-1/2 rounded" />
                        <div className="h-5 skeleton w-1/3 rounded-full" />
                        <div className="h-3 skeleton w-2/5 rounded" />
                    </div>
                </div>
            ))}
        </>
    );
}