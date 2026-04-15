/** @type {import('next').NextConfig} */
const nextConfig = {
    reactStrictMode: true,

    images: {
        unoptimized: true,
        remotePatterns: [
            {
                protocol: 'http',
                hostname: '**',
                pathname: '/**',
            },
            {
                protocol: 'https',
                hostname: '**',
                pathname: '/**',
            },
            {
                protocol: 'https',
                hostname: 'books.toscrape.com',
                pathname: '/media/**',
            },
        ],
        minimumCacheTTL: 60,
    },

    async rewrites() {
        return [
            {
                source: '/api/:path*',
                destination: `${process.env.NEXT_PUBLIC_API_URL || 'http://[IP_ADDRESS]'
                    }/api/:path*`,
            },
        ];
    },
};

module.exports = nextConfig;