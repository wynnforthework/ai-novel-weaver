import React from 'react';

// Corresponds to backend/app/schemas/novel.py
export interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

export interface Arc {
  id: number;
  title: string;
  summary: string;
  chapters: Chapter[];
}

export interface Volume {
  id: number;
  title: string;
  blueprint: string;
  arcs: Arc[];
}

export interface Novel {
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

interface NovelViewProps {
  novel: Novel;
  onNovelUpdate: () => void;
  onSelectChapter: (chapterId: number) => void;
  onCreateChapter: (arcId: number) => void;
  isSubmitting: boolean;
}

export default function NovelView({ novel, onNovelUpdate, onSelectChapter, onCreateChapter, isSubmitting }: NovelViewProps) {
  const [editingChapter, setEditingChapter] = React.useState<{id: number, title: string, summary: string} | null>(null);
  
  // 独立的加载状态
  const [isCreatingOutline, setIsCreatingOutline] = React.useState(false);
  const [isCreatingContent, setIsCreatingContent] = React.useState(false);
  const [creatingContentForChapter, setCreatingContentForChapter] = React.useState<number | null>(null);
  const [isKickstarting, setIsKickstarting] = React.useState(false);

  const handleEditClick = (chapter: Chapter) => {
    setEditingChapter({id: chapter.id, title: chapter.title, summary: chapter.summary});
  };

  const handleCancelEdit = () => {
    setEditingChapter(null);
  };

  const handleSaveEdit = async () => {
    if (!editingChapter) return;

    try {
      const response = await fetch(`http://localhost:8000/api/v1/chapters/${editingChapter.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title: editingChapter.title,
          summary: editingChapter.summary // Summary is also required by the endpoint
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to save chapter');
      }
      setEditingChapter(null);
      onNovelUpdate();
    } catch (error) {
      console.error(error);
      alert('保存失败。');
    }
  };


  const handleCreateChapter = async (arcId: number) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/chapters/arcs/${arcId}/chapters`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to create chapter');
      }
      onNovelUpdate();
    } catch (error) {
      console.error(error);
      alert('创建章节失败。');
    }
  };

  const handleCreateChapterOutline = async (arcId: number) => {
    setIsCreatingOutline(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/chapters/arcs/${arcId}/chapters/outline`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title: '',
          summary: '',
          word_count_min: 300,
          word_count_max: 1000
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to create chapter outline');
      }
      onNovelUpdate();
    } catch (error) {
      console.error(error);
      alert('创建章纲失败。');
    } finally {
      setIsCreatingOutline(false);
    }
  };

  const handleCreateChapterContent = async (chapterId: number) => {
    setIsCreatingContent(true);
    setCreatingContentForChapter(chapterId);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/chapters/${chapterId}/content`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          word_count_min: 300,
          word_count_max: 1000
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to create chapter content');
      }
      onNovelUpdate();
    } catch (error) {
      console.error(error);
      alert('创建正文失败。');
    } finally {
      setIsCreatingContent(false);
      setCreatingContentForChapter(null);
    }
  };

  // 判断章节状态
  const getChapterStatus = (chapter: Chapter) => {
    if (!chapter.summary || chapter.summary.trim() === '') {
      return 'no_outline'; // 没有章纲
    } else if (!chapter.content || chapter.content.trim() === '') {
      return 'outline_only'; // 只有章纲，没有正文
    } else {
      return 'complete'; // 有章纲和正文
    }
  };

  // 获取下一步操作按钮
  const getNextActionButton = () => {
    if (allChapters.length === 0) {
      // 没有章节时，如果有arc就创建第一个章纲，否则先kickstart
      if (lastArcId) {
        return (
          <button
            onClick={() => handleCreateChapterOutline(lastArcId)}
            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
            disabled={isCreatingOutline}
          >
            {isCreatingOutline ? '正在创建章纲...' : '创建第一章'}
          </button>
        );
      } else {
        return (
          <button
            onClick={handleKickstartNovel}
            disabled={isKickstarting}
            className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg shadow-md transition-transform transform hover:scale-105 disabled:bg-gray-400 disabled:scale-100"
          >
            {isKickstarting ? '正在创作中...' : '🚀 开始创作'}
          </button>
        );
      }
    }

    const lastChapter = allChapters[allChapters.length - 1];
    const lastChapterStatus = getChapterStatus(lastChapter);
    
    if (lastChapterStatus === 'no_outline') {
      return (
        <button
          onClick={() => handleCreateChapterOutline(lastChapter.arcId)}
          className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
          disabled={isCreatingOutline}
        >
          {isCreatingOutline ? '正在创建章纲...' : '创建章纲'}
        </button>
      );
    } else if (lastChapterStatus === 'outline_only') {
      return (
        <button
          onClick={() => handleCreateChapterContent(lastChapter.id)}
          className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
          disabled={isCreatingContent}
        >
          {isCreatingContent ? '正在创建正文...' : '创建正文'}
        </button>
      );
    } else if (lastChapterStatus === 'complete' && lastArcId) {
      return (
        <button
          onClick={() => handleCreateChapterOutline(lastArcId)}
          className="bg-purple-600 hover:bg-purple-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
          disabled={isCreatingOutline}
        >
          {isCreatingOutline ? '正在创建章纲...' : '创建下一章'}
        </button>
      );
    }
    return null;
  };

  const handleDeleteChapter = async (chapterId: number) => {
    if (window.confirm('您确定要删除这个章节吗？')) {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/chapters/${chapterId}`, {
          method: 'DELETE',
        });

        if (!response.ok) {
          throw new Error('Failed to delete chapter');
        }
        onNovelUpdate(); // Refresh the view
      } catch (error) {
        console.error(error);
        alert('删除章节失败。');
      }
    }
  };

  const handleKickstartNovel = async () => {
    setIsKickstarting(true);
    try {
        const response = await fetch(`http://localhost:8000/api/v1/novels/${novel.id}/kickstart`, {
            method: 'POST',
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to kickstart novel');
        }
        onNovelUpdate(); // Refresh the view
    } catch (error) {
        console.error(error);
        alert(`创作启动失败: ${error instanceof Error ? error.message : String(error)}`);
    } finally {
        setIsKickstarting(false);
    }
  }

  // Flatten all chapters from all volumes and arcs into a single list
  const allChapters = novel.volumes.flatMap(volume => 
    volume.arcs.flatMap(arc => 
      arc.chapters.map(chapter => ({ ...chapter, arcId: arc.id }))
    )
  );

  const lastArcId = novel.volumes[novel.volumes.length - 1]?.arcs[novel.volumes[novel.volumes.length - 1]?.arcs.length - 1]?.id;

  return (
    <main className="flex-1 p-8 overflow-y-auto">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-2">
          <h1 className="text-3xl font-bold">{novel.title}</h1>
          {getNextActionButton()}
        </div>
        <p className="text-gray-600 mb-8">{novel.high_level_concept}</p>

        <div className="space-y-2">
          {allChapters.length > 0 ? (
            <ul className="space-y-2">
                {allChapters.map((chapter, index) => (
                  <li key={chapter.id} className="flex justify-between items-center p-3 rounded-md bg-white shadow-sm hover:shadow-md transition-shadow">
                    {editingChapter?.id === chapter.id ? (
                      <>
                        <input
                          type="text"
                          value={editingChapter.title}
                          onChange={(e) => setEditingChapter({...editingChapter, title: e.target.value})}
                          className="text-lg text-gray-800 border-b border-blue-500 focus:outline-none flex-grow"
                        />
                        <div className="flex space-x-2 ml-4">
                          <button onClick={handleSaveEdit} className="text-sm text-green-600 hover:underline">保存</button>
                          <button onClick={handleCancelEdit} className="text-sm text-gray-600 hover:underline">取消</button>
                        </div>
                      </>
                    ) : (
                      <>
                        <button onClick={() => onSelectChapter(chapter.id)} className="text-left flex-grow">
                            <div className="flex items-center gap-2">
                              <span className="font-semibold text-lg text-gray-800 hover:text-blue-600 hover:underline">{`第 ${index + 1} 章: ${chapter.title}`}</span>
                              {getChapterStatus(chapter) === 'outline_only' && (
                                <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded">仅章纲</span>
                              )}
                              {getChapterStatus(chapter) === 'complete' && (
                                <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">已完成</span>
                              )}
                            </div>
                            <p className="text-sm text-gray-500 mt-1">{chapter.summary || '暂无摘要'}</p>
                        </button>
                        <div className="flex items-center space-x-3 ml-4">
                          {getChapterStatus(chapter) === 'outline_only' && (
                            <button 
                              onClick={() => handleCreateChapterContent(chapter.id)}
                              className="text-sm text-green-600 hover:underline disabled:text-gray-400"
                              disabled={creatingContentForChapter === chapter.id}
                            >
                              {creatingContentForChapter === chapter.id ? '正在创建...' : '写正文'}
                            </button>
                          )}
                          <button onClick={() => handleEditClick(chapter)} className="text-sm text-blue-600 hover:underline">编辑</button>
                          <button 
                            onClick={() => handleDeleteChapter(chapter.id)}
                            className="text-sm text-red-600 hover:underline"
                          >
                            删除
                          </button>
                        </div>
                      </>
                    )}
                  </li>
                ))}
              </ul>
          ) : (
            <div className="text-center py-20 bg-gray-50 rounded-lg">
                <h3 className="text-2xl font-semibold text-gray-800 mb-3">准备好开始了吗？</h3>
                <p className="text-gray-500 mb-8 max-w-md mx-auto">这本小说还没有任何内容。点击右上角的按钮开始创作吧！</p>
            </div>
          )}
        </div>
      </div>
    </main>
  );
} 