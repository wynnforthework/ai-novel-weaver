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
  onNewNovel: () => void; // Added for new novel button
  onGenerateInspiration: () => void; // Added for the new button
  onAnalyzeBlueprint: () => void; // Added for the blueprint button
}

export default function LeftSidebar({ novels, activeNovel, onSelectNovel, onNewNovel, isLoading }: LeftSidebarProps) {
  return (
    <aside className="w-72 bg-gray-50 p-6 flex flex-col">
      <div className="flex-1">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-semibold text-gray-900">最近项目</h2>
        </div>
        <div>
          {isLoading ? (
            <p className="text-sm text-gray-500">Loading novels...</p>
          ) : (
            <ul className="space-y-1">
              {novels.map((novel) => (
                <li key={novel.id}>
                  <button
                    onClick={() => onSelectNovel(novel)}
                    className={`w-full text-left px-2 py-2 text-sm font-medium rounded-md ${
                      activeNovel?.id === novel.id
                        ? 'bg-blue-100 text-blue-700'
                        : 'text-gray-600 hover:bg-gray-200'
                    }`}
                  >
                    {novel.title}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </aside>
  );
} 