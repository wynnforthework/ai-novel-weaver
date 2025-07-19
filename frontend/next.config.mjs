/** @type {import('next').NextConfig} */
const nextConfig = {
  // 支持静态导出（Tauri和Capacitor需要）
  output: process.env.BUILD_MODE === 'static' ? 'export' : undefined,
  trailingSlash: true,
  
  // 优化图片处理
  images: {
    unoptimized: process.env.BUILD_MODE === 'static',
  },
  
  // API代理配置
  async rewrites() {
    // 只在开发模式下使用代理
    if (process.env.NODE_ENV === 'development') {
      return [
        {
          source: '/api/:path*',
          destination: 'http://localhost:8000/api/:path*',
        },
      ];
    }
    return [];
  },
  
  // 环境变量配置
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
};

export default nextConfig; 