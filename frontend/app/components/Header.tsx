import Link from 'next/link';
import { useState, useEffect } from 'react';
import ModelSwitchingPanel from './ModelSwitchingPanel';

interface HeaderProps {
  onNavigate: (view: 'home' | 'works' | 'dashboard') => void;
}

const CpuChipIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
  </svg>
);

export default function Header({ onNavigate }: HeaderProps) {
  const [isModelPanelOpen, setIsModelPanelOpen] = useState(false);
  const [modelName, setModelName] = useState<string>('');

  useEffect(() => {
    fetch('http://localhost:8000/api/v1/llm/current-config')
      .then(res => res.json())
      .then(data => {
        if (data && Array.isArray(data) && data.length > 0) {
          // 显示第一个任务的模型名
          setModelName(data[0].model_name);
        }
      })
      .catch(() => setModelName('未知模型'));
  }, []);

  return (
    <>
      <header className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center">
        <div className="flex items-center space-x-8">
          <h1 className="text-xl font-bold">AI小说创作助手</h1>
          <nav className="flex items-center space-x-6 text-sm font-medium text-gray-600">
            <button onClick={() => onNavigate('home')} className="hover:text-blue-600">首页</button>
            <button onClick={() => onNavigate('works')} className="hover:text-blue-600">我的作品</button>
            <button onClick={() => onNavigate('dashboard')} className="hover:text-blue-600">仪表盘</button>
          </nav>
        </div>
        <div className="flex items-center space-x-4">
          {modelName && (
            <span className="px-2 py-1 bg-blue-50 text-blue-700 rounded text-xs font-semibold border border-blue-200" title="当前模型">
              {modelName}
            </span>
          )}
          <button
            onClick={() => setIsModelPanelOpen(true)}
            className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-gray-600 hover:text-blue-600 hover:bg-blue-50 rounded-md transition-colors"
            title="模型管理"
          >
            <CpuChipIcon />
            <span>模型管理</span>
          </button>
        </div>
      </header>

      <ModelSwitchingPanel
        isOpen={isModelPanelOpen}
        onClose={() => setIsModelPanelOpen(false)}
      />
    </>
  );
} 