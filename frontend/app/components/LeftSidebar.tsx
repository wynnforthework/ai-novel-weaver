import React from 'react';
import { Novel } from './NovelView'; // Use the full Novel interface for activeNovel

// This is for the list of novels, which might be a summary
interface NovelSummary {
  id: number;
  title: string;
}

interface LeftSidebarProps {
  novels: NovelSummary[];
  isLoading: boolean;
  activeNovel: Novel | null; // The full novel object can be passed here
  onSelectNovel: (novel: NovelSummary | null) => void;
}

const creationTools = [
  { name: '灵感生成' },
  { name: '章节续写' },
  { name: '人物设定' },
  { name: '世界观构建' },
  { name: '对话生成' },
  { name: '语法检查' },
];

export default function LeftSidebar({ novels, isLoading, activeNovel, onSelectNovel }: LeftSidebarProps) {
  return (
    <aside className="w-64 bg-white p-6 border-r border-gray-200">
      <div className="mb-10">
        <h2 className="text-sm font-semibold text-gray-900 mb-4">创作工具</h2>
        <ul className="space-y-2">
          {creationTools.map((tool) => (
            <li key={tool.name}>
              <a href="#" className="block text-sm text-gray-600 hover:text-blue-600 p-2 rounded-md hover:bg-gray-100">
                {tool.name}
              </a>
            </li>
          ))}
        </ul>
      </div>
      <div>
        <h2 className="text-sm font-semibold text-gray-900 mb-4">最近项目</h2>
        <ul className="space-y-1">
            <li>
                <a
                href="#"
                onClick={(e) => {
                    e.preventDefault();
                    onSelectNovel(null);
                }}
                className="block text-sm text-gray-600 hover:text-blue-600 p-2 rounded-md hover:bg-gray-100 font-medium"
                >
                ← 返回主页
                </a>
            </li>
        </ul>
        {isLoading ? (
          <p className="text-sm text-gray-500">Loading...</p>
        ) : (
          <ul className="space-y-1 mt-2">
            {novels.map((project) => (
              <li key={project.id}>
                <a 
                  href="#" 
                  onClick={(e) => {
                    e.preventDefault();
                    onSelectNovel(project);
                  }}
                  className={`block text-sm p-2 rounded-md ${
                    activeNovel?.id === project.id 
                    ? 'bg-blue-100 text-blue-700 font-semibold' 
                    : 'text-gray-600 hover:text-blue-600 hover:bg-gray-100'
                  }`}
                >
                  {project.title}
                </a>
              </li>
            ))}
          </ul>
        )}
      </div>
    </aside>
  );
} 