import React, { useState, useEffect } from 'react';
import { Chapter } from './NovelView';

interface ChapterViewProps {
  chapterId: number;
  novelId: number;
  onRegenerateChapter: (chapterId: number) => void;
  onSelectChapter: (chapterId: number) => void;
}

export default function ChapterView({ chapterId, novelId, onRegenerateChapter, onSelectChapter }: ChapterViewProps) {
  const [chapter, setChapter] = useState<Chapter | null>(null);
  const [content, setContent] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [allChapters, setAllChapters] = useState<Chapter[]>([]);
  const [currentChapterIndex, setCurrentChapterIndex] = useState(-1);

  // 获取章节数据
  useEffect(() => {
    const fetchChapter = async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/chapters/${chapterId}`);
        if (response.ok) {
          const chapterData = await response.json();
          setChapter(chapterData);
          setContent(chapterData.content || '');
        }
      } catch (error) {
        console.error('Error fetching chapter:', error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchChapter();
  }, [chapterId]);

  // 获取所有章节列表
  useEffect(() => {
    const fetchAllChapters = async () => {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/novels/${novelId}`);
        if (response.ok) {
          const novelData = await response.json();
          const chapters = novelData.volumes.flatMap((volume: any) => 
            volume.arcs.flatMap((arc: any) => arc.chapters)
          );
          setAllChapters(chapters);
          
          // 找到当前章节的索引
          const index = chapters.findIndex((c: Chapter) => c.id === chapterId);
          setCurrentChapterIndex(index);
        }
      } catch (error) {
        console.error('Error fetching all chapters:', error);
      }
    };

    fetchAllChapters();
  }, [novelId, chapterId]);

  // 当章节改变时更新content状态
  useEffect(() => {
    if (chapter) {
      setContent(chapter.content || '');
    }
  }, [chapter]);

  const handleSave = async () => {
    if (!chapter) return;
    
    setIsSaving(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/chapters/${chapter.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title: chapter.title,
          summary: chapter.summary,
          content: content
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to save chapter');
      }
    } catch (error) {
      console.error('Error saving chapter:', error);
      alert('保存失败');
    } finally {
      setIsSaving(false);
    }
  };

  const handleBack = () => {
    window.history.back();
  };

  const handlePreviousChapter = () => {
    if (currentChapterIndex > 0) {
      const prevChapter = allChapters[currentChapterIndex - 1];
      onSelectChapter(prevChapter.id);
    }
  };

  const handleNextChapter = () => {
    if (currentChapterIndex < allChapters.length - 1) {
      const nextChapter = allChapters[currentChapterIndex + 1];
      onSelectChapter(nextChapter.id);
    }
  };

  if (isLoading) {
    return (
      <main className="flex-1 p-8 overflow-y-auto">
        <div className="max-w-4xl mx-auto">
          <div className="text-center py-10">
            <p>加载中...</p>
          </div>
        </div>
      </main>
    );
  }

  if (!chapter) {
    return (
      <main className="flex-1 p-8 overflow-y-auto">
        <div className="max-w-4xl mx-auto">
          <div className="text-center py-10">
            <p>章节不存在</p>
            <button onClick={handleBack} className="text-blue-600 hover:underline mt-4">
              &larr; 返回
            </button>
          </div>
        </div>
      </main>
    );
  }

  return (
    <main className="flex-1 p-8 overflow-y-auto">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-6 flex-wrap gap-4">
            <button onClick={handleBack} className="text-blue-600 hover:underline">
                &larr; 返回目录
            </button>
            <div className='flex items-center gap-2'>
                <button 
                    onClick={() => onRegenerateChapter(chapter.id)}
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

        {/* 上一章和下一章导航 */}
        <div className="flex justify-between items-center mt-8 pt-6 border-t border-gray-200">
          <button
            onClick={handlePreviousChapter}
            disabled={currentChapterIndex <= 0}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-md disabled:bg-gray-50 disabled:text-gray-400 disabled:cursor-not-allowed"
          >
            <span>&larr;</span>
            <span>上一章</span>
          </button>
          
          <div className="text-sm text-gray-500">
            {currentChapterIndex >= 0 && allChapters.length > 0 && (
              <span>第 {currentChapterIndex + 1} 章 / 共 {allChapters.length} 章</span>
            )}
          </div>
          
          <button
            onClick={handleNextChapter}
            disabled={currentChapterIndex >= allChapters.length - 1}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-md disabled:bg-gray-50 disabled:text-gray-400 disabled:cursor-not-allowed"
          >
            <span>下一章</span>
            <span>&rarr;</span>
          </button>
        </div>
      </div>
    </main>
  );
} 