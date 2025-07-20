'use client';

import React from 'react';
import { useSearchParams } from 'next/navigation';

export default function DebugPage() {
  const searchParams = useSearchParams();
  const view = searchParams.get('view');
  const novelId = searchParams.get('novelId');

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-2xl font-bold mb-4">调试页面</h1>
      <div className="bg-white p-4 rounded-lg shadow">
        <p><strong>view 参数:</strong> {view || '未设置'}</p>
        <p><strong>novelId 参数:</strong> {novelId || '未设置'}</p>
        <p><strong>完整URL:</strong> {typeof window !== 'undefined' ? window.location.href : '服务器端'}</p>
      </div>
      
      <div className="mt-4">
        <h2 className="text-xl font-bold mb-2">测试链接</h2>
        <div className="space-y-2">
          <a href="/?view=list" className="block text-blue-600 hover:underline">小说列表</a>
          <a href="/?view=book_analysis" className="block text-blue-600 hover:underline">一键拆书</a>
          <a href="/?view=workbench&novelId=1" className="block text-blue-600 hover:underline">创作工作台</a>
        </div>
      </div>
    </div>
  );
} 