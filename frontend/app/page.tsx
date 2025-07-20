'use client';

import React, { useState, useEffect, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import NovelView from './components/NovelView';
import TopNavigation from './components/TopNavigation';
import AutoNovelModal from './components/AutoNovelModal';
import TaskManager from './components/TaskManager';
import BookAnalysisWorkbench from './components/BookAnalysisWorkbench';
import { PlatformProvider } from './components/platform/PlatformProvider';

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

function HomeContent() {
  const searchParams = useSearchParams();
  const [novels, setNovels] = useState<Novel[]>([]);
  const [selectedNovel, setSelectedNovel] = useState<Novel | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [showAutoNovelModal, setShowAutoNovelModal] = useState(false);

  // 从URL参数获取视图模式和小说ID
  const view = searchParams.get('view') || 'list';
  const novelId = searchParams.get('novelId');
  const stage = searchParams.get('stage');

  const fetchNovels = React.useCallback(async () => {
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
  }, []); // 移除 selectedNovel 依赖项，避免无限循环

  // 加载小说列表 - 只在非拆书视图时加载
  useEffect(() => {
    if (view !== 'book_analysis') {
      fetchNovels();
    }
  }, [view, fetchNovels]);

  // 根据URL参数选择小说 - 只在非拆书视图时执行
  useEffect(() => {
    if (view === 'book_analysis') return;
    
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
  }, [novelId, novels.length, view]); // 只依赖 novels.length 而不是整个 novels 对象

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

  const handleTaskCompleted = React.useCallback((task: any) => {
    // 当任务完成时刷新小说列表
    if (task.task_type === 'auto_novel' && task.result?.novel_id) {
      fetchNovels();
    }
  }, [fetchNovels]);

  // 创建新小说
  const handleCreateNovel = async (novelData: any) => {
    setIsCreating(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/novels/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(novelData),
      });

      if (!response.ok) {
        throw new Error('Failed to create novel');
      }

      const newNovel = await response.json();
      setShowCreateModal(false);
      fetchNovels(); // 刷新小说列表

      // 跳转到新创建的小说工作台
      window.location.href = `/?view=workbench&novelId=${newNovel.id}`;
    } catch (error) {
      console.error('Error creating novel:', error);
      alert('创建小说失败，请重试');
    } finally {
      setIsCreating(false);
    }
  };

  // 删除小说
  const handleDeleteNovel = async (novelId: number) => {
    if (!confirm('确定要删除这部小说吗？此操作不可恢复。')) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/api/v1/novels/${novelId}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error('Failed to delete novel');
      }

      fetchNovels(); // 刷新小说列表
      alert('小说已删除');
    } catch (error) {
      console.error('Error deleting novel:', error);
      alert('删除失败，请重试');
    }
  };

  // 如果是拆书工作台视图，直接显示拆书工作台
  if (view === 'book_analysis') {
    return (
      <PlatformProvider>
        <div className="min-h-screen bg-gray-50">
          <TopNavigation currentView="book_analysis" />
          <BookAnalysisWorkbench />
        </div>
      </PlatformProvider>
    );
  }

  // 如果是工作台视图且指定了stage，暂时重定向到拆书工作台
  if (view === 'workbench' && stage === 'book_analysis') {
    return (
      <PlatformProvider>
        <div className="min-h-screen bg-gray-50">
          <TopNavigation currentView="book_analysis" />
          <BookAnalysisWorkbench />
        </div>
      </PlatformProvider>
    );
  }

  // 任务管理页面视图
  if (view === 'task_manager') {
    return (
      <PlatformProvider>
        <div className="min-h-screen bg-gray-50">
          <TopNavigation currentView="task_manager" />
          <div className="container mx-auto px-4 py-8">
            <div className="mb-4">
              <a
                href="/?view=list"
                className="inline-flex items-center text-blue-600 hover:text-blue-800"
              >
                ← 返回小说列表
              </a>
            </div>
            <div className="bg-white rounded-lg shadow-md p-6">
              <TaskManager 
                onTaskCompleted={handleTaskCompleted}
              />
            </div>
          </div>
        </div>
      </PlatformProvider>
    );
  }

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
      <PlatformProvider>
        <div className="min-h-screen bg-gray-50">
          <div className="container mx-auto px-4 py-8">
            <div className="flex items-center justify-between mb-8">
              <h1 className="text-3xl font-bold text-gray-800">我的小说</h1>
              <div className="flex space-x-3">
                <button
                  onClick={() => {
                    window.location.href = '/?view=task_manager';
                  }}
                  className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
                >
                  📋 任务管理
                </button>
                <button
                  onClick={() => {
                    window.location.href = '/?view=book_analysis';
                  }}
                  className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700"
                >
                  📚 一键拆书
                </button>
                <button
                  onClick={() => setShowAutoNovelModal(true)}
                  className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
                >
                  🚀 一键写小说
                </button>
                <button
                  onClick={() => setShowCreateModal(true)}
                  className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                >
                  + 新建小说
                </button>
              </div>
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

                      <div className="flex space-x-2 mb-3">
                        <a
                          href={`/?view=workbench&novelId=${novel.id}`}
                          className="flex-1 px-4 py-2 bg-blue-600 text-white text-center rounded hover:bg-blue-700 transition-colors"
                        >
                          🚀 创作工作台
                        </a>
                      </div>

                      <div className="flex justify-end">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeleteNovel(novel.id);
                          }}
                          className="px-3 py-1 text-sm bg-red-100 text-red-600 rounded hover:bg-red-200 transition-colors"
                        >
                          🗑️ 删除
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* 新建小说模态框 */}
          {showCreateModal && (
            <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
              <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
                <h3 className="text-xl font-bold text-gray-800 mb-4">创建新小说</h3>

                <form onSubmit={(e) => {
                  e.preventDefault();
                  const formData = new FormData(e.target as HTMLFormElement);
                  const novelData = {
                    title: formData.get('title'),
                    high_level_concept: formData.get('concept'),
                    config: {
                      language: 'zh',
                      word_count_min: 800,
                      word_count_max: 1200
                    }
                  };
                  handleCreateNovel(novelData);
                }}>
                  <div className="mb-4">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      小说标题 *
                    </label>
                    <input
                      type="text"
                      name="title"
                      required
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="输入您的小说标题..."
                    />
                  </div>

                  <div className="mb-6">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      故事概念 *
                    </label>
                    <textarea
                      name="concept"
                      required
                      rows={4}
                      className="w-full p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                      placeholder="简要描述您的故事概念和主要情节..."
                    />
                  </div>

                  <div className="flex space-x-3">
                    <button
                      type="button"
                      onClick={() => setShowCreateModal(false)}
                      className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                      disabled={isCreating}
                    >
                      取消
                    </button>
                    <button
                      type="submit"
                      disabled={isCreating}
                      className="flex-1 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400"
                    >
                      {isCreating ? '创建中...' : '创建小说'}
                    </button>
                  </div>
                </form>
              </div>
            </div>
          )}

          {/* 一键写小说模态框 */}
          {showAutoNovelModal && (
            <AutoNovelModal
              isOpen={showAutoNovelModal}
              onClose={() => setShowAutoNovelModal(false)}
              onNovelCreated={(newNovel) => {
                setShowAutoNovelModal(false);
                fetchNovels(); // 刷新小说列表
                // 跳转到新创建的小说工作台
                window.location.href = `/?view=workbench&novelId=${newNovel.id}`;
              }}
            />
          )}
        </div>
      </PlatformProvider>
    );
  }

  // 创作工作台视图 - 不需要额外导航，因为工作台有自己的导航
  if (view === 'workbench' && selectedNovel) {
    return (
      <PlatformProvider>
        <div className="min-h-screen bg-gray-50">
          {/* 添加顶部导航 */}
          <TopNavigation
            currentView="workbench"
            novelId={selectedNovel.id.toString()}
            novelTitle={selectedNovel.title}
          />

          {/* 创作工作台 */}
          <div style={{ height: 'calc(100vh - 60px)' }}> {/* 减去导航栏高度 */}
            <div className="flex items-center justify-center h-full">
              <div className="text-center">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">创作工作台</h2>
                <p className="text-gray-600">工作台功能正在开发中...</p>
              </div>
            </div>
          </div>
        </div>
      </PlatformProvider>
    );
  }

  // 传统编辑器视图（保持现有功能）
  if (view === 'editor' && selectedNovel) {
    return (
      <PlatformProvider>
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
              key={selectedNovel.id}
              novel={selectedNovel}
              onNovelUpdate={handleNovelUpdate}
              onSelectChapter={handleSelectChapter}
              onCreateChapter={handleCreateChapter}
              isSubmitting={false}
            />
          </div>
        </div>
      </PlatformProvider>
    );
  }

  // 默认返回小说列表
  return (
    <PlatformProvider>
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
    </PlatformProvider>
  );
}

export default function Home() {
  return (
    <Suspense fallback={
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    }>
      <HomeContent />
    </Suspense>
  );
}
