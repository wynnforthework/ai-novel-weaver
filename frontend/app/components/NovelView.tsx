import React, { useState } from 'react';
import AutoGenerationModal, { AutoGenerationConfig } from './AutoGenerationModal';
import PipelineStatus from './PipelineStatus';
import NovelTabs from './NovelTabs';
import VisualizationView from './VisualizationView';
import VisualizationQuickAccess from './VisualizationQuickAccess';
import ContextMenu, { useContextMenu } from './ContextMenu';
import { useRouter } from 'next/navigation';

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
  const [activeTab, setActiveTab] = useState<string>('content');
  const [editingChapter, setEditingChapter] = React.useState<{ id: number, title: string, summary: string } | null>(null);
  const [contextMenuChapter, setContextMenuChapter] = React.useState<Chapter | null>(null);

  // Context menu state
  const { contextMenu, showContextMenu, hideContextMenu } = useContextMenu();

  // 独立的加载状态
  const [isCreatingOutline, setIsCreatingOutline] = React.useState(false);
  const [isCreatingContent, setIsCreatingContent] = React.useState(false);
  const [creatingContentForChapter, setCreatingContentForChapter] = React.useState<number | null>(null);
  const [isKickstarting, setIsKickstarting] = React.useState(false);

  // 自动生成相关状态
  const [isAutoGenerationModalOpen, setIsAutoGenerationModalOpen] = React.useState(false);
  const [isAutoGenerating, setIsAutoGenerating] = React.useState(false);
  const [autoGenerationConfig, setAutoGenerationConfig] = React.useState<AutoGenerationConfig | null>(null);
  const [generatedChaptersCount, setGeneratedChaptersCount] = React.useState(0);
  const [currentAutoAction, setCurrentAutoAction] = React.useState<string>('');
  const [autoGenerationTimeoutId, setAutoGenerationTimeoutId] = React.useState<NodeJS.Timeout | null>(null);

  // 使用 ref 来跟踪自动生成状态，避免异步问题
  const isAutoGeneratingRef = React.useRef(false);

  const handleEditClick = (chapter: Chapter) => {
    setEditingChapter({ id: chapter.id, title: chapter.title, summary: chapter.summary });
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
    const executeAction = async () => {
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

    // 先检查结构完整性
    await checkStructureBeforeAction('创建章节', executeAction);
  };

  // 检查结构完整性的通用函数 - 修改为返回布尔值
  const checkStructureBeforeAction = async (actionName: string, actionCallback?: () => void): Promise<boolean> => {
    try {
      const response = await fetch(`/api/v1/structure/novels/${novel.id}/auto-generation-readiness`);
      if (!response.ok) {
        throw new Error('Failed to check structure readiness');
      }
      const data = await response.json();

      if (data.ready) {
        // 结构完整，执行回调（如果提供）
        if (actionCallback) {
          actionCallback();
        }
        return true;
      } else {
        // 结构不完整，阻止操作并提示用户
        alert(`小说结构尚未完整，无法${actionName}。请先到小说蓝图页面完成结构生成。`);
        return false;
      }
    } catch (err) {
      console.error('结构检查失败:', err);
      // 如果结构检查失败，询问用户是否继续
      if (actionCallback && window.confirm(`无法检查小说结构完整性。是否继续${actionName}？`)) {
        actionCallback();
        return true;
      }
      return false;
    }
  };

  const handleCreateChapterOutline = async (arcId: number) => {
    const executeAction = async () => {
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

    // 先检查结构完整性
    await checkStructureBeforeAction('创建章纲', executeAction);
  };

  const handleCreateChapterContent = async (chapterId: number) => {
    const executeAction = async () => {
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

    // 先检查结构完整性
    await checkStructureBeforeAction('创建正文', executeAction);
  };

  // 自动生成专用的章纲创建函数 - 不显示弹窗，返回成功状态
  const handleCreateChapterOutlineForAuto = async (arcId: number): Promise<boolean> => {
    // 检查结构完整性
    const structureReady = await checkStructureBeforeAction('创建章纲');
    if (!structureReady) {
      return false;
    }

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
      return true;
    } catch (error) {
      console.error(error);
      return false;
    } finally {
      setIsCreatingOutline(false);
    }
  };

  // 自动生成专用的正文创建函数 - 不显示弹窗，返回成功状态
  const handleCreateChapterContentForAuto = async (chapterId: number): Promise<boolean> => {
    // 检查结构完整性
    const structureReady = await checkStructureBeforeAction('创建正文');
    if (!structureReady) {
      return false;
    }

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
      return true;
    } catch (error) {
      console.error(error);
      return false;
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
            disabled={isCreatingOutline || isAutoGenerating}
          >
            {isCreatingOutline ? '正在创建章纲...' : '创建第一章'}
          </button>
        );
      } else {
        return (
          <button
            onClick={handleKickstartNovel}
            disabled={isKickstarting || isAutoGenerating}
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
          disabled={isCreatingContent || isAutoGenerating}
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

  // 自动生成相关函数
  const startAutoGeneration = (config: AutoGenerationConfig) => {
    console.log('[自动生成] 开始自动生成，配置:', config);
    setAutoGenerationConfig(config);
    setIsAutoGenerating(true);
    isAutoGeneratingRef.current = true;
    setGeneratedChaptersCount(0);
    setCurrentAutoAction('准备开始自动生成...');

    // 开始第一次生成
    setTimeout(() => {
      console.log('[自动生成] 开始执行第一次自动操作');
      performNextAutoAction(config, 0);
    }, 500);
  };

  const stopAutoGeneration = () => {
    console.log('[自动生成] 停止自动生成');
    if (autoGenerationTimeoutId) {
      clearTimeout(autoGenerationTimeoutId);
      setAutoGenerationTimeoutId(null);
    }
    setIsAutoGenerating(false);
    isAutoGeneratingRef.current = false;
    setAutoGenerationConfig(null);
    setCurrentAutoAction('');
    setGeneratedChaptersCount(0);
  };

  const performNextAutoAction = async (config: AutoGenerationConfig, currentCount: number) => {
    console.log(`[自动生成] performNextAutoAction 被调用，isAutoGenerating: ${isAutoGenerating}, ref: ${isAutoGeneratingRef.current}`);
    if (!isAutoGeneratingRef.current) {
      console.log(`[自动生成] isAutoGeneratingRef.current 为 false，退出`);
      return;
    }

    console.log(`[自动生成] 开始执行，当前计数: ${currentCount}, 目标: ${config.targetCount}`);

    // 检查是否达到目标数量
    if (config.mode === 'count' && currentCount >= (config.targetCount || 0)) {
      console.log(`[自动生成] 已达到目标数量，停止生成`);
      setCurrentAutoAction('已完成所有章节生成');
      setTimeout(() => {
        stopAutoGeneration();
      }, 1000);
      return;
    }

    try {
      // 刷新小说数据
      onNovelUpdate();

      // 等待数据更新 - 增加等待时间确保数据更新完成
      await new Promise(resolve => setTimeout(resolve, 1000));

      // 重新获取小说数据
      const response = await fetch(`http://localhost:8000/api/v1/novels/debug/simple`);
      const novels = await response.json();
      const updatedNovel = novels.find((n: any) => n.id === novel.id);

      if (!updatedNovel) {
        throw new Error('无法获取更新后的小说数据');
      }

      // 使用最新的数据
      const allChapters = updatedNovel.volumes.flatMap((volume: any) =>
        volume.arcs.flatMap((arc: any) =>
          arc.chapters.map((chapter: any) => ({ ...chapter, arcId: arc.id }))
        )
      );

      const lastArcId = updatedNovel.volumes[updatedNovel.volumes.length - 1]?.arcs[updatedNovel.volumes[updatedNovel.volumes.length - 1]?.arcs.length - 1]?.id;

      if (allChapters.length === 0) {
        // 没有章节，需要先kickstart
        if (!lastArcId) {
          setCurrentAutoAction('正在初始化小说结构...');
          await handleKickstartNovel();
          scheduleNextAction(config, currentCount);
          return;
        }

        // 创建第一章章纲
        setCurrentAutoAction('正在创建第一章章纲...');
        const success = await handleCreateChapterOutlineForAuto(lastArcId);
        if (success) {
          scheduleNextAction(config, currentCount);
        } else {
          console.log(`[自动生成] 创建第一章章纲失败，停止自动生成`);
          setCurrentAutoAction('创建第一章章纲失败，自动生成已停止');
          setTimeout(() => {
            stopAutoGeneration();
          }, 2000);
        }
        return;
      }

      // 找到第一个只有章纲的章节，或者最后一个章节
      let targetChapter = null;
      let targetChapterIndex = -1;

      // 首先查找第一个只有章纲没有正文的章节
      for (let i = 0; i < allChapters.length; i++) {
        const chapter = allChapters[i];
        const chapterStatus = getChapterStatus(chapter);
        if (chapterStatus === 'outline_only') {
          targetChapter = chapter;
          targetChapterIndex = i;
          break;
        }
      }

      // 如果没有找到只有章纲的章节，处理最后一个章节
      if (!targetChapter) {
        targetChapter = allChapters[allChapters.length - 1];
        targetChapterIndex = allChapters.length - 1;
      }

      const targetChapterStatus = getChapterStatus(targetChapter);

      console.log(`[自动生成] 目标章节: 第${targetChapterIndex + 1}章, 状态: ${targetChapterStatus}`);

      if (targetChapterStatus === 'no_outline') {
        // 创建章纲
        console.log(`[自动生成] 为第${targetChapterIndex + 1}章创建章纲`);
        setCurrentAutoAction(`正在创建第${targetChapterIndex + 1}章章纲...`);
        const success = await handleCreateChapterOutlineForAuto(targetChapter.arcId);
        if (success) {
          scheduleNextAction(config, currentCount);
        } else {
          console.log(`[自动生成] 创建章纲失败，停止自动生成`);
          setCurrentAutoAction('创建章纲失败，自动生成已停止');
          setTimeout(() => {
            stopAutoGeneration();
          }, 2000);
        }
      } else if (targetChapterStatus === 'outline_only') {
        if (config.autoCreateContent) {
          // 创建正文，完成后计数+1
          console.log(`[自动生成] 为第${targetChapterIndex + 1}章创建正文，完成后计数+1`);
          setCurrentAutoAction(`正在创建第${targetChapterIndex + 1}章正文...`);
          const success = await handleCreateChapterContentForAuto(targetChapter.id);
          if (success) {
            scheduleNextAction(config, currentCount + 1);
          } else {
            console.log(`[自动生成] 创建正文失败，停止自动生成`);
            setCurrentAutoAction('创建正文失败，自动生成已停止');
            setTimeout(() => {
              stopAutoGeneration();
            }, 2000);
          }
        } else {
          // 不自动创建正文，章纲完成就算一章完成，计数+1，然后创建下一章章纲
          console.log(`[自动生成] 不创建正文，章纲完成计数+1，创建第${allChapters.length + 1}章章纲`);
          if (lastArcId) {
            setCurrentAutoAction(`正在创建第${allChapters.length + 1}章章纲...`);
            const success = await handleCreateChapterOutlineForAuto(lastArcId);
            if (success) {
              scheduleNextAction(config, currentCount + 1);
            } else {
              console.log(`[自动生成] 创建章纲失败，停止自动生成`);
              setCurrentAutoAction('创建章纲失败，自动生成已停止');
              setTimeout(() => {
                stopAutoGeneration();
              }, 2000);
            }
          }
        }
      } else if (targetChapterStatus === 'complete') {
        // 章节完整，创建下一章章纲
        console.log(`[自动生成] 第${targetChapterIndex + 1}章已完成，创建第${allChapters.length + 1}章章纲`);
        if (lastArcId) {
          setCurrentAutoAction(`正在创建第${allChapters.length + 1}章章纲...`);
          const success = await handleCreateChapterOutlineForAuto(lastArcId);
          if (success) {
            scheduleNextAction(config, currentCount);
          } else {
            console.log(`[自动生成] 创建章纲失败，停止自动生成`);
            setCurrentAutoAction('创建章纲失败，自动生成已停止');
            setTimeout(() => {
              stopAutoGeneration();
            }, 2000);
          }
        }
      }
    } catch (error) {
      console.error('自动生成过程中出错:', error);
      setCurrentAutoAction(`错误: ${error instanceof Error ? error.message : String(error)}`);
      setTimeout(() => {
        stopAutoGeneration();
      }, 3000);
    }
  };

  const scheduleNextAction = (config: AutoGenerationConfig, newCount: number) => {
    if (!isAutoGeneratingRef.current) {
      console.log(`[自动生成] scheduleNextAction: isAutoGeneratingRef.current 为 false，退出`);
      return;
    }

    console.log(`[自动生成] 更新计数为: ${newCount}, 延迟: ${config.delayBetweenChapters}ms`);
    setGeneratedChaptersCount(newCount);

    const timeoutId = setTimeout(() => {
      performNextAutoAction(config, newCount);
    }, config.delayBetweenChapters);

    setAutoGenerationTimeoutId(timeoutId);
  };

  // 清理定时器
  React.useEffect(() => {
    return () => {
      if (autoGenerationTimeoutId) {
        clearTimeout(autoGenerationTimeoutId);
      }
    };
  }, [autoGenerationTimeoutId]);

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
          <h1
            className="text-3xl font-bold cursor-pointer"
            onContextMenu={(e) => {
              e.preventDefault();
              // 创建可视化菜单项
              const router = useRouter();
              const novelItems = [
                {
                  id: 'novel_structure',
                  label: '小说结构可视化',
                  icon: '📊',
                  onClick: () => {
                    router.push(`/?view=editor&novelId=${novel.id}&visualization=novel_structure`);
                    hideContextMenu();
                  },
                },
                {
                  id: 'character_relationships',
                  label: '角色关系可视化',
                  icon: '👥',
                  onClick: () => {
                    router.push(`/?view=editor&novelId=${novel.id}&visualization=character_relationships`);
                    hideContextMenu();
                  },
                },
                {
                  id: 'timeline',
                  label: '时间线可视化',
                  icon: '⏱️',
                  onClick: () => {
                    router.push(`/?view=editor&novelId=${novel.id}&visualization=timeline`);
                    hideContextMenu();
                  },
                },
                {
                  id: 'world_map',
                  label: '世界地图可视化',
                  icon: '🗺️',
                  onClick: () => {
                    router.push(`/?view=editor&novelId=${novel.id}&visualization=world_map`);
                    hideContextMenu();
                  },
                },
                {
                  id: 'theme_analysis',
                  label: '主题分析可视化',
                  icon: '🔍',
                  onClick: () => {
                    router.push(`/?view=editor&novelId=${novel.id}&visualization=theme_analysis`);
                    hideContextMenu();
                  },
                },
                {
                  id: 'dashboard',
                  label: '综合仪表盘',
                  icon: '📈',
                  onClick: () => {
                    router.push(`/?view=editor&novelId=${novel.id}&visualization=dashboard`);
                    hideContextMenu();
                  },
                }
              ];
              
              showContextMenu(
                e.clientX,
                e.clientY,
                novelItems
              );
            }}
          >{novel.title}</h1>
          <div className="flex items-center gap-3">
            {!isAutoGenerating && getNextActionButton()}
            <button
              onClick={() => setIsAutoGenerationModalOpen(true)}
              disabled={isAutoGenerating || isSubmitting}
              className="bg-purple-600 hover:bg-purple-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
            >
              {isAutoGenerating ? '自动生成中...' : '🤖 自动生成'}
            </button>
            {isAutoGenerating && (
              <button
                onClick={stopAutoGeneration}
                className="bg-red-600 hover:bg-red-700 text-white font-semibold py-2 px-4 rounded-md"
              >
                ⏹️ 停止
              </button>
            )}
          </div>
        </div>
        <p className="text-gray-600 mb-4">{novel.high_level_concept}</p>

        {/* 自动生成状态显示 */}
        {isAutoGenerating && (
          <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-md">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-semibold text-blue-800">自动生成进行中</h4>
                <p className="text-sm text-blue-600">{currentAutoAction}</p>
                {autoGenerationConfig?.mode === 'count' && (
                  <p className="text-xs text-blue-500 mt-1">
                    进度: {generatedChaptersCount}/{autoGenerationConfig.targetCount}
                  </p>
                )}
              </div>
              <div className="flex items-center">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600 mr-3"></div>
                <button
                  onClick={stopAutoGeneration}
                  className="text-sm bg-red-600 hover:bg-red-700 text-white px-3 py-1 rounded"
                >
                  停止
                </button>
              </div>
            </div>
          </div>
        )}

        {/* AI Agent Pipeline Status */}
        <div className="mb-6">
          <PipelineStatus
            novelId={novel.id}
            onStatusChange={(status) => {
              // 可以在这里处理状态变化，比如更新UI或通知用户
              console.log('Pipeline status changed:', status);
            }}
          />
        </div>

        {/* Tab Navigation */}
        <NovelTabs activeTab={activeTab} onTabChange={setActiveTab} />

        {/* Tab Content */}
        {activeTab === 'content' ? (
          <div className="space-y-2">
            {allChapters.length > 0 ? (
              <ul className="space-y-2">
                {allChapters.map((chapter, index) => (
                  <li key={chapter.id} className="flex p-3 rounded-md bg-white shadow-sm hover:shadow-md transition-shadow">
                    {editingChapter?.id === chapter.id ? (
                      <>
                        <input
                          type="text"
                          value={editingChapter.title}
                          onChange={(e) => setEditingChapter({ ...editingChapter, title: e.target.value })}
                          className="text-lg text-gray-800 border-b border-blue-500 focus:outline-none flex-grow"
                        />
                        <div className="flex space-x-2 ml-4 flex-shrink-0">
                          <button onClick={handleSaveEdit} className="text-sm text-green-600 hover:underline">保存</button>
                          <button onClick={handleCancelEdit} className="text-sm text-gray-600 hover:underline">取消</button>
                        </div>
                      </>
                    ) : (
                      <>
                        <button
                          onClick={() => onSelectChapter(chapter.id)}
                          onContextMenu={(e) => {
                            e.preventDefault();
                            setContextMenuChapter(chapter);
                            
                            // 创建可视化菜单项
                            const router = useRouter();
                            
                            // 小说级别可视化
                            const novelItems = [
                              {
                                id: 'novel_structure',
                                label: '小说结构可视化',
                                icon: '📊',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=novel_structure`);
                                  hideContextMenu();
                                },
                              },
                              {
                                id: 'character_relationships',
                                label: '角色关系可视化',
                                icon: '👥',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=character_relationships`);
                                  hideContextMenu();
                                },
                              },
                              {
                                id: 'timeline',
                                label: '时间线可视化',
                                icon: '⏱️',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=timeline`);
                                  hideContextMenu();
                                },
                              },
                              {
                                id: 'world_map',
                                label: '世界地图可视化',
                                icon: '🗺️',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=world_map`);
                                  hideContextMenu();
                                },
                              },
                              {
                                id: 'theme_analysis',
                                label: '主题分析可视化',
                                icon: '🔍',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=theme_analysis`);
                                  hideContextMenu();
                                },
                              },
                              {
                                id: 'dashboard',
                                label: '综合仪表盘',
                                icon: '📈',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=dashboard`);
                                  hideContextMenu();
                                },
                              }
                            ];
                            
                            // 章节级别可视化
                            const chapterItems = [
                              {
                                id: 'chapter_character_arcs',
                                label: '角色弧线可视化',
                                icon: '📉',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=character_arcs&chapterId=${chapter.id}`);
                                  hideContextMenu();
                                },
                              },
                              {
                                id: 'chapter_theme_analysis',
                                label: '章节主题分析',
                                icon: '🔍',
                                onClick: () => {
                                  router.push(`/?view=editor&novelId=${novel.id}&visualization=theme_analysis&chapterId=${chapter.id}`);
                                  hideContextMenu();
                                },
                              }
                            ];
                            
                            showContextMenu(
                              e.clientX,
                              e.clientY,
                              [...novelItems, ...chapterItems]
                            );
                          }}
                          className="text-left flex-grow min-w-0"
                        >
                          <div className="flex items-center gap-2 mb-1">
                            <span className="font-semibold text-lg text-gray-800 hover:text-blue-600 hover:underline">{`第 ${index + 1} 章: ${chapter.title}`}</span>
                            {getChapterStatus(chapter) === 'outline_only' && (
                              <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded flex-shrink-0">仅章纲</span>
                            )}
                            {getChapterStatus(chapter) === 'complete' && (
                              <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded flex-shrink-0">已完成</span>
                            )}
                          </div>
                          <p className="text-sm text-gray-500 break-words overflow-hidden" style={{
                            display: '-webkit-box',
                            WebkitLineClamp: 2,
                            WebkitBoxOrient: 'vertical'
                          }}>{chapter.summary || '暂无摘要'}</p>
                        </button>
                        <div className="flex items-start space-x-3 ml-4 flex-shrink-0 pt-1">
                          {getChapterStatus(chapter) === 'outline_only' && (
                            <button
                              onClick={() => handleCreateChapterContent(chapter.id)}
                              className="text-sm text-green-600 hover:underline disabled:text-gray-400 whitespace-nowrap"
                              disabled={creatingContentForChapter === chapter.id || isAutoGenerating}
                            >
                              {creatingContentForChapter === chapter.id ? '正在创建...' : '写正文'}
                            </button>
                          )}
                          <button
                            onClick={() => handleEditClick(chapter)}
                            className="text-sm text-blue-600 hover:underline disabled:text-gray-400 whitespace-nowrap"
                            disabled={isAutoGenerating}
                          >
                            编辑
                          </button>
                          <button
                            onClick={() => handleDeleteChapter(chapter.id)}
                            className="text-sm text-red-600 hover:underline disabled:text-gray-400 whitespace-nowrap"
                            disabled={isAutoGenerating}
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
        ) : (
          <>
            <VisualizationQuickAccess novel={novel} />
            <VisualizationView novel={novel} onNovelUpdate={onNovelUpdate} />
          </>
        )}

        {/* 自动生成模态框 */}
        <AutoGenerationModal
          isOpen={isAutoGenerationModalOpen}
          onClose={() => setIsAutoGenerationModalOpen(false)}
          onStart={startAutoGeneration}
          isRunning={isAutoGenerating}
        />

        {/* Context Menu */}
        {contextMenu.visible && (
          <ContextMenu
            items={contextMenu.items}
            x={contextMenu.x}
            y={contextMenu.y}
            onClose={hideContextMenu}
          />
        )}
      </div>
    </main>
  );
} 