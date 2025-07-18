'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import CreativeWorkbenchApp from './components/CreativeWorkbenchApp';
import NovelView from './components/NovelView';
import TopNavigation from './components/TopNavigation'; // 添加这行导入

// 现有的接口定义保持不变
interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: {
    language: string;
    word_count_min: number;
    word_count_max: number;
  };
  volumes: Volume[];
}

interface Volume {
  id: number;
  title: string;
  blueprint: string;
  arcs: Arc[];
}

interface Arc {
  id: number;
  title: string;
  summary: string;
  chapters: Chapter[];
}

interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

export default function Home() {
  const searchParams = useSearchParams();
  const [novels, setNovels] = useState<Novel[]>([]);
  const [selectedNovel, setSelectedNovel] = useState<Novel | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 从URL参数获取视图模式和小说ID
  const view = searchParams.get('view') || 'list'; // 'list', 'workbench', 'editor'
  const novelId = searchParams.get('novelId');

  // 加载小说列表
  useEffect(() => {
    fetchNovels();
  }, []);

  // 根据URL参数选择小说
  // 关键修复：根据URL参数选择小说
  useEffect(() => {
    console.log('URL novelId changed:', novelId);
    console.log('Available novels:', novels.length);
    
    if (novelId && novels.length > 0) {
      const novel = novels.find(n => n.id === parseInt(novelId));
      console.log('Found novel:', novel);
      if (novel) {
        setSelectedNovel(novel);
      } else {
        console.warn('Novel not found for ID:', novelId);
        // 如果找不到小说，重定向到列表页
        window.location.href = '/?view=list';
      }
    } else if (!novelId) {
      // 如果没有指定小说ID，清除选中状态
      setSelectedNovel(null);
    }
  }, [novelId, novels]);

  const fetchNovels = async () => {
    try {
      setIsLoading(true);
      console.log('Fetching novels...');
      const response = await fetch('http://localhost:8000/api/v1/novels/debug/simple');
      if (!response.ok) {
        throw new Error('Failed to fetch novels');
      }
      const data = await response.json();
      console.log('Fetched novels:', data);
      setNovels(data);
      
      // 如果没有选中的小说且有小说列表，选择第一个
      if (!selectedNovel && data.length > 0) {
        setSelectedNovel(data[0]);
      }
    } catch (err) {
      console.error('Error fetching novels:', err);
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleNovelUpdate = () => {
    fetchNovels();
  };

  const handleSelectChapter = (chapterId: number) => {
    // 章节选择逻辑
    console.log('Selected chapter:', chapterId);
  };

  const handleCreateChapter = (arcId: number) => {
    // 创建章节逻辑
    console.log('Create chapter for arc:', arcId);
  };

  // 加载状态
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  // 错误状态
  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="text-red-500 text-6xl mb-4">⚠️</div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">加载失败</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <button
            onClick={fetchNovels}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            重试
          </button>
        </div>
      </div>
    );
  }

  // 小说列表视图
  if (view === 'list' || !selectedNovel) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="container mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-8">
            <h1 className="text-3xl font-bold text-gray-800">我的小说</h1>
            <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
              + 新建小说
            </button>
          </div>

          {novels.length === 0 ? (
            <div className="text-center py-12">
              <div className="text-gray-400 text-6xl mb-4">📚</div>
              <h2 className="text-xl font-semibold text-gray-600 mb-2">还没有小说</h2>
              <p className="text-gray-500 mb-6">创建您的第一部作品开始创作之旅</p>
              <button className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
                开始创作
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {novels.map((novel) => (
                <div
                  key={novel.id}
                  className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow cursor-pointer"
                >
                  <div className="p-6">
                    <h3 className="text-xl font-semibold text-gray-800 mb-2">
                      {novel.title}
                    </h3>
                    <p className="text-gray-600 text-sm mb-4 line-clamp-3">
                      {novel.high_level_concept}
                    </p>
                    
                    <div className="flex items-center justify-between text-sm text-gray-500 mb-4">
                      <span>{novel.volumes.length} 卷</span>
                      <span>
                        {novel.volumes.reduce((total, volume) => 
                          total + volume.arcs.reduce((arcTotal, arc) => 
                            arcTotal + arc.chapters.length, 0
                          ), 0
                        )} 章
                      </span>
                    </div>

                    <div className="flex space-x-2">
                      <a
                        href={`/?view=workbench&novelId=${novel.id}`}
                        className="flex-1 px-4 py-2 bg-blue-600 text-white text-center rounded hover:bg-blue-700 transition-colors"
                      >
                        🚀 创作工作台
                      </a>
                      <a
                        href={`/?view=editor&novelId=${novel.id}`}
                        className="flex-1 px-4 py-2 bg-gray-600 text-white text-center rounded hover:bg-gray-700 transition-colors"
                      >
                        📝 传统编辑
                      </a>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  }

  // 创作工作台视图 - 不需要额外导航，因为工作台有自己的导航
  if (view === 'workbench' && selectedNovel) {
    return (
      <div className="min-h-screen bg-gray-50">
        {/* 添加顶部导航 */}
        <TopNavigation 
          currentView="workbench"
          novelId={selectedNovel.id.toString()}
          novelTitle={selectedNovel.title}
        />
        
        {/* 创作工作台 */}
        <div style={{ height: 'calc(100vh - 60px)' }}> {/* 减去导航栏高度 */}
          <CreativeWorkbenchApp 
            key={selectedNovel.id} // 关键：添加key属性强制重新渲染
            initialNovel={selectedNovel}
          />
        </div>
      </div>
    );
  }

  // 传统编辑器视图（保持现有功能）
  if (view === 'editor' && selectedNovel) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="container mx-auto px-4 py-8">
          <div className="mb-4">
            <a
              href="/?view=list"
              className="inline-flex items-center text-blue-600 hover:text-blue-800"
            >
              ← 返回小说列表
            </a>
          </div>
          
          <NovelView
            key={selectedNovel.id} // 添加key属性
            novel={selectedNovel}
            onNovelUpdate={handleNovelUpdate}
            onSelectChapter={handleSelectChapter}
            onCreateChapter={handleCreateChapter}
            isSubmitting={false}
          />
        </div>
      </div>
    );
  }

  // 默认返回小说列表
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">选择一个小说开始创作</h2>
        <a
          href="/?view=list"
          className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          查看小说列表
        </a>
      </div>
    </div>
  );
}
