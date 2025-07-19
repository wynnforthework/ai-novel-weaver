import React, { useState } from 'react';

interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
  arcId: number;
  volumeId: number;
  status?: string;
  word_count?: number;
}

interface ChapterManagerProps {
  chapters: Chapter[];
  onChapterSelect: (chapterId: number) => void;
  onChapterCreate: (arcId: number) => void;
  onChapterUpdate: () => void;
}

export default function ChapterManager({ 
  chapters, 
  onChapterSelect, 
  onChapterCreate, 
  onChapterUpdate 
}: ChapterManagerProps) {
  const [viewMode, setViewMode] = useState<'grid' | 'list' | 'timeline'>('grid');
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [sortBy, setSortBy] = useState<'order' | 'status' | 'word_count'>('order');
  const [selectedChapters, setSelectedChapters] = useState<number[]>([]);

  // 获取章节的实际编号（基于顺序而不是ID）
  const getChapterNumber = (chapterId: number) => {
    // 按照章节在小说中的实际顺序排序，然后找到索引
    const sortedChapters = [...chapters].sort((a, b) => {
      // 首先按卷排序，然后按弧线排序，最后按章节ID排序
      if (a.volumeId !== b.volumeId) {
        return a.volumeId - b.volumeId;
      }
      if (a.arcId !== b.arcId) {
        return a.arcId - b.arcId;
      }
      return a.id - b.id;
    });
    
    const index = sortedChapters.findIndex(c => c.id === chapterId);
    return index + 1;
  };

  // 获取章节状态
  const getChapterStatus = (chapter: Chapter) => {
    if (!chapter.summary || chapter.summary.trim() === '') {
      return { status: 'no_outline', label: '无章纲', color: 'bg-gray-100 text-gray-800' };
    } else if (!chapter.content || chapter.content.trim() === '') {
      return { status: 'outline_only', label: '仅章纲', color: 'bg-yellow-100 text-yellow-800' };
    } else {
      return { status: 'complete', label: '已完成', color: 'bg-green-100 text-green-800' };
    }
  };

  // 过滤和排序章节
  const filteredChapters = chapters
    .filter(chapter => {
      if (filterStatus === 'all') return true;
      return getChapterStatus(chapter).status === filterStatus;
    })
    .sort((a, b) => {
      switch (sortBy) {
        case 'order':
          return a.id - b.id;
        case 'status':
          return getChapterStatus(a).status.localeCompare(getChapterStatus(b).status);
        case 'word_count':
          return (b.word_count || 0) - (a.word_count || 0);
        default:
          return a.id - b.id;
      }
    });

  // 批量操作
  const handleBatchOperation = async (operation: string) => {
    if (selectedChapters.length === 0) {
      alert('请先选择章节');
      return;
    }

    try {
      const response = await fetch('/api/v1/chapters/batch', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          operation,
          chapter_ids: selectedChapters
        }),
      });

      if (!response.ok) {
        throw new Error('批量操作失败');
      }

      onChapterUpdate();
      setSelectedChapters([]);
    } catch (error) {
      console.error('Batch operation error:', error);
      alert('批量操作失败，请重试');
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* 工具栏 */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-4">
          <h3 className="text-xl font-semibold text-gray-800">章节管理</h3>
          <span className="text-sm text-gray-500">共 {chapters.length} 章</span>
        </div>

        <div className="flex items-center space-x-3">
          {/* 视图模式切换 */}
          <div className="flex border border-gray-300 rounded-lg">
            <button
              onClick={() => setViewMode('grid')}
              className={`px-3 py-1 text-sm ${
                viewMode === 'grid' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              网格
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`px-3 py-1 text-sm ${
                viewMode === 'list' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              列表
            </button>
            <button
              onClick={() => setViewMode('timeline')}
              className={`px-3 py-1 text-sm ${
                viewMode === 'timeline' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              时间线
            </button>
          </div>

          <button 
            onClick={() => {
              // 获取第一个可用的arc ID来创建章节
              if (chapters.length > 0) {
                onChapterCreate(chapters[0].arcId);
              } else {
                alert('请先创建故事线再添加章节');
              }
            }}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            + 新建章节
          </button>
        </div>
      </div>

      {/* 过滤和排序工具 */}
      <div className="flex items-center space-x-4 mb-4">
        <select
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
          className="px-3 py-2 border border-gray-300 rounded text-sm"
        >
          <option value="all">全部状态</option>
          <option value="no_outline">无章纲</option>
          <option value="outline_only">仅章纲</option>
          <option value="complete">已完成</option>
        </select>

        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value as any)}
          className="px-3 py-2 border border-gray-300 rounded text-sm"
        >
          <option value="order">按顺序</option>
          <option value="status">按状态</option>
          <option value="word_count">按字数</option>
        </select>

        {selectedChapters.length > 0 && (
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-600">
              已选择 {selectedChapters.length} 章
            </span>
            <button
              onClick={() => handleBatchOperation('generate_outline')}
              className="px-3 py-1 text-sm bg-purple-600 text-white rounded hover:bg-purple-700"
            >
              批量生成章纲
            </button>
            <button
              onClick={() => handleBatchOperation('generate_content')}
              className="px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700"
            >
              批量生成内容
            </button>
          </div>
        )}
      </div>

      {/* 章节展示区域 */}
      <div className="flex-1 overflow-y-auto">
        {viewMode === 'grid' && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {filteredChapters.map((chapter) => {
              const statusInfo = getChapterStatus(chapter);
              return (
                <div
                  key={chapter.id}
                  className="bg-white rounded-lg border border-gray-200 hover:shadow-md transition-shadow cursor-pointer"
                >
                  {/* 章节卡片头部 */}
                  <div className="p-4 border-b border-gray-100">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h4 className="font-medium text-gray-800 mb-1">
                          第{getChapterNumber(chapter.id)}章
                        </h4>
                        <p className="text-sm text-gray-600 line-clamp-2">
                          {chapter.title || '未命名'}
                        </p>
                      </div>
                      <input
                        type="checkbox"
                        checked={selectedChapters.includes(chapter.id)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedChapters([...selectedChapters, chapter.id]);
                          } else {
                            setSelectedChapters(selectedChapters.filter(id => id !== chapter.id));
                          }
                        }}
                        className="ml-2"
                      />
                    </div>
                  </div>

                  {/* 章节卡片内容 */}
                  <div className="p-4">
                    <p className="text-sm text-gray-600 mb-3 line-clamp-3">
                      {chapter.summary || '暂无简介'}
                    </p>

                    <div className="flex items-center justify-between">
                      <span className={`px-2 py-1 text-xs rounded ${statusInfo.color}`}>
                        {statusInfo.label}
                      </span>
                      {chapter.word_count && (
                        <span className="text-xs text-gray-500">
                          {chapter.word_count} 字
                        </span>
                      )}
                    </div>

                    <div className="flex items-center justify-between mt-3">
                      <button
                        onClick={() => onChapterSelect(chapter.id)}
                        className="text-blue-600 hover:text-blue-800 text-sm"
                      >
                        编辑 →
                      </button>
                      <div className="flex space-x-1">
                        <button className="p-1 text-gray-400 hover:text-gray-600">
                          📝
                        </button>
                        <button className="p-1 text-gray-400 hover:text-gray-600">
                          🗑️
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {viewMode === 'list' && (
          <div className="bg-white rounded-lg border border-gray-200">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      <input
                        type="checkbox"
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedChapters(chapters.map(c => c.id));
                          } else {
                            setSelectedChapters([]);
                          }
                        }}
                      />
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      章节
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      标题
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      状态
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      字数
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      操作
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {filteredChapters.map((chapter) => {
                    const statusInfo = getChapterStatus(chapter);
                    return (
                      <tr key={chapter.id} className="hover:bg-gray-50">
                        <td className="px-4 py-3">
                          <input
                            type="checkbox"
                            checked={selectedChapters.includes(chapter.id)}
                            onChange={(e) => {
                              if (e.target.checked) {
                                setSelectedChapters([...selectedChapters, chapter.id]);
                              } else {
                                setSelectedChapters(selectedChapters.filter(id => id !== chapter.id));
                              }
                            }}
                          />
                        </td>
                        <td className="px-4 py-3 text-sm font-medium text-gray-800">
                          第{getChapterNumber(chapter.id)}章
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {chapter.title || '未命名'}
                        </td>
                        <td className="px-4 py-3">
                          <span className={`px-2 py-1 text-xs rounded ${statusInfo.color}`}>
                            {statusInfo.label}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-sm text-gray-600">
                          {chapter.word_count || 0} 字
                        </td>
                        <td className="px-4 py-3">
                          <div className="flex space-x-2">
                            <button
                              onClick={() => onChapterSelect(chapter.id)}
                              className="text-blue-600 hover:text-blue-800 text-sm"
                            >
                              编辑
                            </button>
                            <button className="text-gray-400 hover:text-gray-600 text-sm">
                              删除
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {viewMode === 'timeline' && (
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <div className="relative">
              {/* 时间线主轴 */}
              <div className="absolute left-8 top-0 bottom-0 w-0.5 bg-gray-300"></div>
              
              {filteredChapters.map((chapter, index) => {
                const statusInfo = getChapterStatus(chapter);
                return (
                  <div key={chapter.id} className="relative flex items-center mb-8">
                    {/* 时间线节点 */}
                    <div className={`w-4 h-4 rounded-full border-2 border-white shadow-md ${
                      statusInfo.status === 'complete' ? 'bg-green-500' :
                      statusInfo.status === 'outline_only' ? 'bg-yellow-500' : 'bg-gray-400'
                    }`}></div>
                    
                    {/* 章节信息 */}
                    <div className="ml-6 flex-1 bg-gray-50 rounded-lg p-4">
                      <div className="flex items-center justify-between">
                        <div>
                          <h4 className="font-medium text-gray-800">
                            第{getChapterNumber(chapter.id)}章 {chapter.title || '未命名'}
                          </h4>
                          <p className="text-sm text-gray-600 mt-1">
                            {chapter.summary || '暂无简介'}
                          </p>
                        </div>
                        <div className="flex items-center space-x-3">
                          <span className={`px-2 py-1 text-xs rounded ${statusInfo.color}`}>
                            {statusInfo.label}
                          </span>
                          <button
                            onClick={() => onChapterSelect(chapter.id)}
                            className="text-blue-600 hover:text-blue-800 text-sm"
                          >
                            编辑 →
                          </button>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
