import React from 'react';

interface NovelTabsProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
}

export default function NovelTabs({ activeTab, onTabChange }: NovelTabsProps) {
  const tabs = [
    { id: 'content', label: '内容', icon: '📝' },
    { id: 'visualization', label: '可视化', icon: '📊' },
  ];

  return (
    <div className="border-b border-gray-200 mb-6">
      <nav className="-mb-px flex space-x-8">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => onTabChange(tab.id)}
            className={`
              whitespace-nowrap py-4 px-3 border-b-2 font-medium text-sm flex items-center
              ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }
              transition-all duration-200 ease-in-out
            `}
          >
            <span className="mr-2">{tab.icon}</span>
            {tab.label}
            {tab.id === 'visualization' && (
              <span className="ml-2 bg-blue-100 text-blue-800 text-xs px-2 py-0.5 rounded-full">
                新
              </span>
            )}
          </button>
        ))}
      </nav>
    </div>
  );
}