// frontend/components/GenreFilter.tsx
'use client';

interface GenreFilterProps {
    selectedGenre: string;
    onChange: (genre: string) => void;
}

const GENRE_OPTIONS = [
    'Mystery',
    'Historical Fiction',
    'Sequential Art',
    'Classics',
    'Philosophy',
    'Romance',
    'Womens Fiction',
    'Fiction',
    'Childrens',
    'Religion',
    'Nonfiction',
    'Music',
    'Science Fiction',
    'Sports',
    'Add a comment',
    'Fantasy',
    'New Adult',
    'Young Adult',
    'Science',
    'Poetry',
    'Paranormal',
    'Art',
    'Psychology',
    'Autobiography',
    'Parenting',
    'Adult Fiction',
    'Humor',
    'Horror',
    'History',
    'Food and Drink',
    'Christian Fiction',
    'Business',
    'Biography',
    'Thriller',
    'Contemporary',
    'Spirituality',
    'Academic',
    'Self Help',
    'Historical',
    'Christian',
    'Suspense',
    'Short Stories',
    'Travel',
    'Manga',
    'Health',
    'Politics',
    'Cultural',
    'Erotica',
    'Crime',
];

export default function GenreFilter({
    selectedGenre,
    onChange,
}: GenreFilterProps) {
    return (
        <select
            className="input-field max-w-[180px] cursor-pointer"
            value={selectedGenre}
            onChange={(e) => onChange(e.target.value)}
            aria-label="Filter by genre"
        >
            <option value="">All genres</option>
            {GENRE_OPTIONS.map((genre) => (
                <option key={genre} value={genre}>
                    {genre}
                </option>
            ))}
        </select>
    );
}