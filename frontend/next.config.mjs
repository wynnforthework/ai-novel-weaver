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

  // 增加代理超时配置
  experimental: {
    proxyTimeout: 120000, // 2分钟超时，适合长时间运行的LLM任务
  },

  // 配置服务器选项
  serverRuntimeConfig: {
    // 增加请求超时
    requestTimeout: 120000,
  },
};

export default nextConfig;