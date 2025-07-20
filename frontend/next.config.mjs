/** @type {import('next').NextConfig} */
const nextConfig = {
  // 移除 output: 'export'，以便rewrites配置生效
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://localhost:8000/api/:path*',
      },
    ];
  },
};

export default nextConfig;