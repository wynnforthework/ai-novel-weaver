'use client';

import React from 'react';
import PipelineExecutionTree from '../components/PipelineExecutionTree';

export default function TestPipelinePage() {
  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          流水线监控组件测试
        </h1>
        <p className="text-gray-600">
          测试新的shadcn/ui流水线监控界面
        </p>
      </div>
      
      <div className="grid gap-6">
        {/* 测试不同的小说ID */}
        <div className="space-y-4">
          <h2 className="text-xl font-semibold">小说ID: 16 (有数据)</h2>
          <PipelineExecutionTree novelId={16} />
        </div>
        
        <div className="space-y-4">
          <h2 className="text-xl font-semibold">小说ID: 999 (无数据)</h2>
          <PipelineExecutionTree novelId={999} />
        </div>
      </div>
      
      <div className="text-center text-sm text-gray-500">
        <p>这个页面用于测试新的流水线监控组件</p>
        <p>包含shadcn/ui组件、树状结构、多次执行支持等功能</p>
      </div>
    </div>
  );
}
