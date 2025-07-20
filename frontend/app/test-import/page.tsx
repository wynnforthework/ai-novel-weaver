'use client';

import React from 'react';

export default function TestImport() {
  const [importSuccess, setImportSuccess] = React.useState<boolean | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    const testImport = async () => {
      try {
        // 动态导入组件
        const { default: BookAnalysisWorkbench } = await import('../components/BookAnalysisWorkbench');
        const { default: TopNavigation } = await import('../components/TopNavigation');
        
        setImportSuccess(true);
        console.log('组件导入成功');
      } catch (err) {
        setError(err instanceof Error ? err.message : '未知错误');
        console.error('组件导入失败:', err);
      }
    };

    testImport();
  }, []);

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-2xl font-bold mb-4">组件导入测试</h1>
      <div className="bg-white p-4 rounded-lg shadow">
        {importSuccess === null && <p>正在测试组件导入...</p>}
        {importSuccess === true && <p className="text-green-600">✅ 组件导入成功</p>}
        {error && <p className="text-red-600">❌ 组件导入失败: {error}</p>}
      </div>
    </div>
  );
} 