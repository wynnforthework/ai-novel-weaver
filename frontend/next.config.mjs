/** @type {import('next').NextConfig} */
const nextConfig = {
  // 移除 output: 'export'，以便rewrites配置生效
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://192.168.31.112:8000/api/:path*',
      },
    ];
  },
};

export default nextConfig;