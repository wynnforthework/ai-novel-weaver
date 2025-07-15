import Link from 'next/link';
import { useState } from 'react';
import ModelSwitchingPanel from './ModelSwitchingPanel';

interface HeaderProps {
  onNavigate: (view: 'home' | 'works' | 'inspirations') => void;
}

const CpuChipIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
  </svg>
);

export default function Header({ onNavigate }: HeaderProps) {
  const [isModelPanelOpen, setIsModelPanelOpen] = useState(false);

  return (
    <>
      <header className="bg-white border-b border-gray-200 px-6 py-3 flex justify-between items-center">
        <div className="flex items-center space-x-8">
          <h1 className="text-xl font-bold">AI小说创作助手</h1>
          <nav className="flex items-center space-x-6 text-sm font-medium text-gray-600">
            <button onClick={() => onNavigate('home')} className="hover:text-blue-600">首页</button>
            <button onClick={() => onNavigate('works')} className="hover:text-blue-600">我的作品</button>
            <button onClick={() => onNavigate('inspirations')} className="hover:text-blue-600">灵感库</button>
          </nav>
        </div>
        
        <div className="flex items-center space-x-4">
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