import React, { useState, useEffect } from 'react';
import { Chapter } from './NovelView';

interface ChapterViewProps {
  chapter: Chapter;
  onBack: () => void;
  onSave: (chapterId: number, newContent: string) => Promise<void>;
  onRegenerate: () => void; // To open the config modal
  onNavigate: (direction: 'prev' | 'next') => void;
  hasPrev: boolean;
  hasNext: boolean;
}

export default function ChapterView({ chapter, onBack, onSave, onRegenerate, onNavigate, hasPrev, hasNext }: ChapterViewProps) {
  const [content, setContent] = useState(chapter.content);
  const [isSaving, setIsSaving] = useState(false);

  // 当章节改变时更新content状态
  useEffect(() => {
    setContent(chapter.content);
  }, [chapter.id, chapter.content]);

  const handleSave = async () => {
    setIsSaving(true);
    try {
        await onSave(chapter.id, content);
    } finally {
        setIsSaving(false);
    }
  };

  return (
    <main className="flex-1 p-8 overflow-y-auto">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-6 flex-wrap gap-4">
            <button onClick={onBack} className="text-blue-600 hover:underline">
                &larr; 返回目录
            </button>
            <div className='flex items-center gap-2'>
                <button onClick={() => onNavigate('prev')} disabled={!hasPrev} className="px-3 py-1 bg-gray-200 rounded-md hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed">上一章</button>
                <button onClick={() => onNavigate('next')} disabled={!hasNext} className="px-3 py-1 bg-gray-200 rounded-md hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed">下一章</button>
            </div>
            <div className='flex items-center gap-2'>
                <button 
                    onClick={onRegenerate}
                    className="bg-yellow-500 hover:bg-yellow-600 text-white font-bold py-2 px-4 rounded-md"
                >
                    重新生成
                </button>
                <button 
                    onClick={handleSave}
                    disabled={isSaving || content === chapter.content}
                    className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-md disabled:bg-gray-400"
                >
                    {isSaving ? '保存中...' : '保存修改'}
                </button>
            </div>
        </div>
        
        <h1 className="text-3xl font-bold mb-2">{chapter.title}</h1>
        <div className="mb-6 p-4 bg-gray-100 border-l-4 border-gray-300">
            <h4 className="font-semibold text-gray-800 mb-1">章节大纲</h4>
            <p className="text-gray-700 whitespace-pre-wrap">{chapter.summary}</p>
        </div>
        
        <textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          className="w-full h-[60vh] p-4 text-base leading-relaxed bg-white border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <p className="text-sm text-gray-500 mt-2">
            字数: {content.length}
        </p>
      </div>
    </main>
  );
} 