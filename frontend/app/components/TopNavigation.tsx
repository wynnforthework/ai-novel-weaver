import React from 'react';
import { useRouter, useSearchParams } from 'next/navigation';

interface TopNavigationProps {
  currentView: string;
  novelId?: string;
  novelTitle?: string;
}

export default function TopNavigation({ currentView, novelId, novelTitle }: TopNavigationProps) {
  const router = useRouter();

  const navItems = [
    {
      id: 'list',
      label: '📚 小说列表',
      href: '/?view=list',
      active: currentView === 'list'
    },
    {
      id: 'book_analysis',
      label: '🔍 一键拆书',
      href: '/?view=book_analysis',
      active: currentView === 'book_analysis'
    },
    ...(novelId ? [
      {
        id: 'workbench',
        label: '🚀 创作工作台',
        href: `/?view=workbench&novelId=${novelId}`,
        active: currentView === 'workbench'
      },
      {
        id: 'editor',
        label: '📝 传统编辑',
        href: `/?view=editor&novelId=${novelId}`,
        active: currentView === 'editor'
      }
    ] : [])
  ];

  return (
    <nav className="bg-white border-b border-gray-200 px-4 py-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-6">
          <h1 className="text-xl font-bold text-gray-800">
            AI创作平台
          </h1>
          
          <div className="flex space-x-1">
            {navItems.map((item) => (
              <button
                key={item.id}
                onClick={() => router.push(item.href)}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  item.active
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>
        </div>

        {novelTitle && (
          <div className="text-sm text-gray-600">
            当前作品：<span className="font-medium">{novelTitle}</span>
          </div>
        )}
      </div>
    </nav>
  );
}
