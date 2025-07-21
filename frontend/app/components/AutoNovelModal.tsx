'use client';

import { useState, useEffect } from 'react';
import PipelineExecutionView from './PipelineExecutionView';
import PipelineExecutionTree from './PipelineExecutionTree';

// 时间轴组件
interface TimelineProps {
  completionTimes: Array<{
    chapter_number: number;
    completion_time: number;
    chapter_title: string;
  }>;
  totalElapsedTime: number;
}

function ChapterTimeline({ completionTimes, totalElapsedTime }: TimelineProps) {
  if (!completionTimes || completionTimes.length === 0 || totalElapsedTime <= 0) {
    return null;
  }

  // 只显示最近3章
  const recentCompletions = completionTimes.slice(-3);

  console.log('ChapterTimeline data:', { completionTimes, totalElapsedTime, recentCompletions });

  return (
    <div className="text-xs text-gray-400 mt-2">
      <div className="flex items-center mb-1">
        <span>章节完成时间轴</span>
        <span className="ml-2 text-gray-500">
          (总耗时: {Math.round(totalElapsedTime)}秒)
        </span>
      </div>

      <div className="relative">
        {/* 时间轴背景 */}
        <div className="w-full h-4 bg-gray-200 rounded-full relative overflow-hidden">
          {/* 时间刻度线 */}
          <div className="absolute inset-0 flex">
            {[0, 25, 50, 75, 100].map((percent) => (
              <div
                key={percent}
                className="absolute top-0 w-px h-full bg-gray-300"
                style={{ left: `${percent}%` }}
              />
            ))}
          </div>

          {/* 章节完成点 */}
          {recentCompletions.map((completion, index) => {
            const position = totalElapsedTime > 0 ? Math.min((completion.completion_time / totalElapsedTime) * 100, 100) : 0;
            const isLastChapter = index === recentCompletions.length - 1;

            console.log(`Chapter ${completion.chapter_number}: completion_time=${completion.completion_time}, position=${position}%`);

            return (
              <div
                key={`${completion.chapter_number}-${completion.completion_time}`}
                className="absolute top-0 h-full flex items-center"
                style={{ left: `${position}%` }}
              >
                {/* 章节点 */}
                <div
                  className={`w-3 h-3 rounded-full border-2 ${isLastChapter
                      ? 'bg-blue-500 border-blue-600'
                      : 'bg-green-500 border-green-600'
                    } transform -translate-x-1/2 relative z-10`}
                  title={`第${completion.chapter_number}章: ${completion.chapter_title} (${Math.round(completion.completion_time)}秒)`}
                />

                {/* 章节标签 */}
                <div
                  className={`absolute top-5 transform -translate-x-1/2 text-xs whitespace-nowrap ${isLastChapter ? 'text-blue-600' : 'text-green-600'
                    }`}
                >
                  第{completion.chapter_number}章
                  <div className="text-gray-500 text-xs">
                    {Math.round(completion.completion_time)}s
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* 时间刻度标签 */}
        <div className="flex justify-between mt-8 text-xs text-gray-500">
          <span>0s</span>
          <span>{Math.round(totalElapsedTime * 0.25)}s</span>
          <span>{Math.round(totalElapsedTime * 0.5)}s</span>
          <span>{Math.round(totalElapsedTime * 0.75)}s</span>
          <span>{Math.round(totalElapsedTime)}s</span>
        </div>
      </div>
    </div>
  );
}

interface AutoNovelModalProps {
  isOpen: boolean;
  onClose: () => void;
  onNovelCreated: (newNovel: { id: number; title: string }) => void;
}

interface GenerationProgress {
  step: number;
  message: string;
  completed: boolean;
  stats?: {
    current_chapter?: number;
    total_chapters?: number;
    chapter_title?: string;
    estimated_remaining_minutes?: number;
    avg_time_per_chapter?: number;
    recent_chapter_times?: number[];
    chapter_completion_times?: Array<{
      chapter_number: number;
      completion_time: number;
      chapter_title: string;
    }>;
    total_elapsed_time?: number;
  };
  result?: {
    success: boolean;
    novel_id?: number;
    novel_title?: string;
    total_chapters?: number;
    txt_content?: string;
    message: string;
    error?: string;
    chapter_stats?: {
      total_time: number;
      average_time_per_chapter: number;
      chapter_times: number[];
      chapter_completion_times?: Array<{
        chapter_number: number;
        completion_time: number;
        chapter_title: string;
      }>;
    };
  };
}

export default function AutoNovelModal({ isOpen, onClose, onNovelCreated }: AutoNovelModalProps) {
  const [idea, setIdea] = useState('');
  const [targetChapters, setTargetChapters] = useState(50);
  const [autoCreateContent, setAutoCreateContent] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);
  const [progress, setProgress] = useState<GenerationProgress | null>(null);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showPipelineMonitor, setShowPipelineMonitor] = useState(false);

  // 时间计时器相关状态
  const [taskStartTime, setTaskStartTime] = useState<Date | null>(null);
  const [elapsedTime, setElapsedTime] = useState<number>(0); // 秒数

  // 格式化时间显示
  const formatElapsedTime = (seconds: number): string => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    } else {
      return `${minutes}:${secs.toString().padStart(2, '0')}`;
    }
  };

  // 计算进度百分比
  const getProgressPercentage = (currentChapter: number, totalChapters: number): number => {
    if (totalChapters <= 0) return 0;
    return Math.min((currentChapter / totalChapters) * 100, 100);
  };

  // 计算预计剩余时间（基于当前进度和已用时间）
  const calculateEstimatedTime = (currentProgress: number, elapsedSeconds: number): string => {
    if (currentProgress <= 0 || elapsedSeconds <= 0) {
      return '计算中...';
    }

    const totalEstimatedSeconds = (elapsedSeconds / currentProgress) * 100;
    const remainingSeconds = Math.max(0, totalEstimatedSeconds - elapsedSeconds);

    if (remainingSeconds < 60) {
      return `约 ${Math.ceil(remainingSeconds)} 秒`;
    } else if (remainingSeconds < 3600) {
      return `约 ${Math.ceil(remainingSeconds / 60)} 分钟`;
    } else {
      return `约 ${Math.ceil(remainingSeconds / 3600)} 小时`;
    }
  };

  // 时间计时器效果
  useEffect(() => {
    let intervalId: NodeJS.Timeout | null = null;

    if (isGenerating && taskStartTime) {
      intervalId = setInterval(() => {
        const now = new Date();
        const elapsed = Math.floor((now.getTime() - taskStartTime.getTime()) / 1000);
        setElapsedTime(elapsed);
      }, 1000); // 每秒更新一次
    }

    return () => {
      if (intervalId) {
        clearInterval(intervalId);
      }
    };
  }, [isGenerating, taskStartTime]);
  const [generatedNovelId, setGeneratedNovelId] = useState<number | null>(null);

  // 重置状态
  const resetState = () => {
    setIdea('');
    setTargetChapters(50);
    setAutoCreateContent(true);
    setIsGenerating(false);
    setProgress(null);
    setTaskId(null);
    setError(null);
    setShowPipelineMonitor(false);
    setGeneratedNovelId(null);

    // 重置计时器
    setTaskStartTime(null);
    setElapsedTime(0);
  };

  // 当模态框打开时重置状态
  useEffect(() => {
    if (isOpen) {
      resetState();
    }
  }, [isOpen]);

  // 关闭模态框
  const handleClose = () => {
    if (!isGenerating) {
      resetState();
      onClose();
    }
  };

  // 开始生成
  const handleGenerate = async () => {
    if (!idea.trim()) {
      alert('请输入您的想法');
      return;
    }

    setIsGenerating(true);
    setError(null);

    // 设置任务开始时间
    const startTime = new Date();
    setTaskStartTime(startTime);
    setElapsedTime(0);

    try {
      // 使用新的任务API
      const response = await fetch('http://localhost:8000/api/v1/tasks/auto-novel', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          idea: idea.trim(),
          target_chapters: targetChapters,
          auto_create_content: autoCreateContent,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || '启动生成失败');
      }

      const taskData = await response.json();
      setTaskId(taskData.task_id);
      
      // 如果任务数据中包含novel_id，立即设置用于流水线监控
      if (taskData.novel_id) {
        setGeneratedNovelId(taskData.novel_id);
        console.log(`📝 任务创建时设置小说ID: ${taskData.novel_id}`);
      }
      
      // 开始轮询任务状态
      pollTaskStatus(taskData.task_id);

    } catch (error) {
      console.error('生成失败:', error);
      setError(`生成失败: ${error instanceof Error ? error.message : '未知错误'}`);
      setIsGenerating(false);
    }
  };

  // 轮询任务状态
  const pollTaskStatus = async (taskId: string) => {
    try {
      console.log(`🔄 轮询任务状态: ${taskId}`);
      const response = await fetch(`http://localhost:8000/api/v1/tasks/${taskId}`);

      if (response.ok) {
        const taskData = await response.json();
        console.log(`📊 任务状态: ${taskData.status}, 进度: ${taskData.progress}%, 步骤: ${taskData.current_step}`);
        
        // 如果任务结果中包含novel_id，设置用于流水线监控
        if (taskData.result?.novel_id && !generatedNovelId) {
          setGeneratedNovelId(taskData.result.novel_id);
          console.log(`📝 轮询时设置小说ID: ${taskData.result.novel_id}`);
        }

        // 也检查stats中的novel_id（用于早期设置）
        if (taskData.result?.stats?.novel_id && !generatedNovelId) {
          setGeneratedNovelId(taskData.result.stats.novel_id);
          console.log(`📝 从stats设置小说ID: ${taskData.result.stats.novel_id}`);
        }

        // 转换任务数据为进度数据格式
        const progressData: GenerationProgress = {
          step: taskData.result?.current_chapter || 0, // 使用当前章节数
          message: taskData.current_step || '处理中...',
          completed: taskData.status === 'completed' || taskData.status === 'failed',
          stats: taskData.result?.stats, // 添加统计信息
          result: taskData.status === 'completed' ? {
            success: true,
            novel_id: taskData.result?.novel_id,
            novel_title: taskData.result?.novel_title,
            total_chapters: taskData.result?.total_chapters,
            txt_content: taskData.result?.txt_content,
            message: taskData.result?.message || '生成完成',
            chapter_stats: taskData.result?.chapter_stats
          } : taskData.status === 'failed' ? {
            success: false,
            error: taskData.error_message || '未知错误',
            message: '生成失败'
          } : undefined
        };
        
        setProgress(progressData);
        
        // 如果任务数据中包含novel_id，立即设置用于流水线监控
        if (taskData.novel_id && !generatedNovelId) {
          setGeneratedNovelId(taskData.novel_id);
          console.log(`📝 设置小说ID用于流水线监控: ${taskData.novel_id}`);
        }

        if (progressData.completed) {
          console.log(`✅ 任务完成，状态: ${taskData.status}`);
          setIsGenerating(false);

          if (progressData.result?.success && progressData.result.novel_id) {
            // 生成成功
            console.log('🎉 小说生成完成:', progressData.result.novel_title);
            
            // 设置小说ID用于流水线监控
            setGeneratedNovelId(progressData.result.novel_id);
            
            // 通知父组件
            if (onNovelCreated) {
              onNovelCreated({
                id: progressData.result.novel_id,
                title: progressData.result.novel_title || '未命名小说'
              });
            }
            
            // 2秒后自动跳转到创作台
            setTimeout(() => {
              if (progressData.result?.novel_id) {
                console.log(`🚀 跳转到创作台: /workbench/${progressData.result.novel_id}`);
                window.location.href = `/workbench/${progressData.result.novel_id}`;
              }
            }, 2000);
          } else {
            // 生成失败
            console.error('❌ 生成失败:', progressData.result?.error);
            setError(`生成失败: ${progressData.result?.error || '未知错误'}`);
          }
        } else if (taskData.status === 'running' || taskData.status === 'pending') {
          // 继续轮询
          console.log(`⏳ 任务进行中，${taskData.status === 'running' ? '运行中' : '等待中'}...`);
          setTimeout(() => pollTaskStatus(taskId), 3000);
        } else if (taskData.status === 'cancelled') {
          console.log('❌ 任务已被取消');
          setError('任务已被取消');
          setIsGenerating(false);
        } else {
          console.log(`⚠️ 未知任务状态: ${taskData.status}`);
          // 对于未知状态，继续轮询
          setTimeout(() => pollTaskStatus(taskId), 5000);
        }
      } else {
        const errorText = await response.text();
        console.error(`❌ 获取任务状态失败: ${response.status} ${errorText}`);
        // 增加重试间隔，避免频繁请求
        setTimeout(() => pollTaskStatus(taskId), 10000);
      }
    } catch (error) {
      console.error('❌ 轮询任务状态失败:', error);
      // 网络错误时增加重试间隔
      setTimeout(() => pollTaskStatus(taskId), 15000);
    }
  };

  // 下载TXT文件
  const handleDownload = async () => {
    if (!progress?.result?.novel_id) return;

    try {
      // 显示下载中状态
      const button = document.activeElement as HTMLButtonElement;
      if (button) {
        button.disabled = true;
        button.textContent = '📥 下载中...';
      }

      const response = await fetch(`http://localhost:8000/api/v1/auto-novel/download/${progress.result.novel_id}`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('下载失败');
      }

      const result = await response.json();

      // 创建下载链接
      const blob = new Blob([result.txt_content], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${result.novel_title}.txt`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);

      // 显示下载成功
      if (button) {
        button.textContent = '✅ 下载完成';
        setTimeout(() => {
          button.disabled = false;
          button.textContent = '📥 下载TXT文件';
        }, 2000);
      }

    } catch (error) {
      console.error('下载失败:', error);
      alert(`下载失败: ${error instanceof Error ? error.message : '未知错误'}`);

      // 恢复按钮状态
      const button = document.activeElement as HTMLButtonElement;
      if (button) {
        button.disabled = false;
        button.textContent = '📥 下载TXT文件';
      }
    }
  };

  // 获取当前任务的进度百分比
  const getCurrentProgressPercentage = () => {
    if (!progress) return 0;
    if (progress.completed) return 100;

    // 基于章节数计算进度
    const totalChapters = progress.stats?.total_chapters || targetChapters || 50;
    const currentChapter = progress.step || 0;
    const percentage = (currentChapter / totalChapters) * 100;

    // 如果已完成所有章节，显示100%，否则最多显示95%（为最终处理留空间）
    return currentChapter >= totalChapters ? 100 : Math.min(percentage, 95);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex justify-center items-center z-50">
      <div className="bg-white p-8 rounded-lg shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-800">🚀 一键写小说</h2>
          <button
            onClick={handleClose}
            disabled={isGenerating}
            className="text-gray-500 hover:text-gray-700 disabled:opacity-50"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {!isGenerating ? (
          // 配置界面
          <div className="space-y-6">
            <div>
              <label htmlFor="idea" className="block text-sm font-medium text-gray-700 mb-2">
                您的想法 *
              </label>
              <textarea
                id="idea"
                value={idea}
                onChange={(e) => setIdea(e.target.value)}
                placeholder="请输入您的小说想法，比如：一个程序员穿越到修仙世界，用编程思维修炼..."
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
                rows={4}
                maxLength={500}
              />
              <p className="text-xs text-gray-500 mt-1">
                {idea.length}/500 字符
              </p>
            </div>

            <div>
              <label htmlFor="targetChapters" className="block text-sm font-medium text-gray-700 mb-2">
                目标章节数
              </label>
              <input
                type="number"
                id="targetChapters"
                value={targetChapters}
                onChange={(e) => setTargetChapters(parseInt(e.target.value) || 50)}
                min="10"
                max="200"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <p className="text-xs text-gray-500 mt-1">
                建议10-200章，每章约3000字
              </p>
            </div>

            <div>
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={autoCreateContent}
                  onChange={(e) => setAutoCreateContent(e.target.checked)}
                  className="mr-2"
                />
                <span className="text-sm text-gray-700">自动生成正文内容</span>
              </label>
              <p className="text-xs text-gray-500 mt-1">
                如果关闭，只会生成章节大纲
              </p>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
              <h4 className="text-sm font-medium text-blue-800 mb-2">生成流程：</h4>
              <ol className="text-sm text-blue-700 space-y-1">
                <li>1. 初始化小说配置和结构</li>
                <li>2. 逐章生成内容 (显示章节进度)</li>
                <li>3. 导出为TXT文件</li>
              </ol>
            </div>

            <div className="bg-yellow-50 border border-yellow-200 rounded-md p-4">
              <h4 className="text-sm font-medium text-yellow-800 mb-2">⚠️ 注意事项：</h4>
              <ul className="text-sm text-yellow-700 space-y-1">
                <li>• 生成过程可能需要10-30分钟，请耐心等待</li>
                <li>• 生成期间请不要关闭页面</li>
                <li>• 建议先用较少章节数测试效果</li>
                <li>• 生成完成后可以手动编辑和完善</li>
              </ul>
            </div>

            {error && (
              <div className="bg-red-50 border border-red-200 rounded-md p-4">
                <div className="flex items-center space-x-2">
                  <span className="text-red-600">❌</span>
                  <span className="text-red-800 font-medium">生成失败</span>
                </div>
                <p className="text-red-700 text-sm mt-1">{error}</p>
                <button
                  onClick={() => setError(null)}
                  className="mt-2 text-sm text-red-600 hover:text-red-800 underline"
                >
                  关闭错误信息
                </button>
              </div>
            )}

            <div className="flex justify-end space-x-3">
              <button
                onClick={handleClose}
                className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300"
              >
                取消
              </button>
              <button
                onClick={handleGenerate}
                disabled={!idea.trim()}
                className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                🚀 开始生成
              </button>
            </div>
          </div>
        ) : (
          // 进度界面
          <div className="space-y-6">
            <div className="text-center">
              <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto mb-4"></div>
              <h3 className="text-lg font-semibold text-gray-800 mb-2">正在生成您的小说...</h3>
              <p className="text-gray-600">{progress?.message || '准备开始...'}</p>
              
              {/* 流水线监控按钮 */}
              <div className="mt-4">
                <button
                  onClick={() => setShowPipelineMonitor(!showPipelineMonitor)}
                  className="inline-flex items-center px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 text-white text-sm font-medium rounded-md hover:from-purple-700 hover:to-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500 transition-all duration-200 shadow-lg"
                >
                  🧠 {showPipelineMonitor ? '隐藏智能体监控' : '查看智能体工作状态'}
                </button>
                {!showPipelineMonitor && (
                  <p className="text-xs text-gray-500 mt-2">实时查看AI智能体的创作过程</p>
                )}
              </div>
            </div>

            <div className="w-full bg-gray-200 rounded-full h-3">
              <div
                className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                style={{ width: `${getCurrentProgressPercentage()}%` }}
              />
            </div>

            <div className="text-center text-sm text-gray-500">
              {progress?.completed ? (
                progress.result?.success ? (
                  <div className="text-green-600">
                    ✅ 生成完成！
                    {progress.result.chapter_stats && (
                      <span className="ml-2">
                        总耗时 {Math.round(progress.result.chapter_stats.total_time / 60)} 分钟
                      </span>
                    )}
                  </div>
                ) : (
                  <div className="text-red-600">
                    ❌ 生成失败：{progress.result?.error}
                  </div>
                )
              ) : (
                <div className="space-y-2">
                  {/* 章节进度 */}
                  <div>
                    章节进度: {progress?.step || 0}/{progress?.stats?.total_chapters || targetChapters || 50}
                  </div>

                  {/* 时间信息 */}
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center space-x-4">
                      <span className="text-blue-600">
                        ⏱️ 已用时间: {formatElapsedTime(elapsedTime)}
                      </span>
                      {elapsedTime > 0 && progress && (
                        <span className="text-green-600">
                          ⏳ 预计剩余: {calculateEstimatedTime(getProgressPercentage(progress.step || 0, progress?.stats?.total_chapters || targetChapters || 50), elapsedTime)}
                        </span>
                      )}
                    </div>
                  </div>

                  {progress?.stats?.current_chapter && progress?.stats?.total_chapters && (
                    <div className="text-xs text-gray-400 space-y-1">
                      <div>
                        当前章节: {progress.stats.chapter_title || `第${progress.stats.current_chapter}章`}
                        {progress.stats.avg_time_per_chapter && progress.stats.avg_time_per_chapter > 0 && (
                          <span className="ml-2">
                            平均每章 {Math.round(progress.stats.avg_time_per_chapter)} 秒
                          </span>
                        )}
                      </div>

                      {/* 详细时间统计 */}
                      {elapsedTime > 0 && (
                        <div className="flex items-center space-x-4 text-xs text-gray-500">
                          <span>
                            📊 平均速度: {progress.step > 0 ? Math.round(elapsedTime / progress.step) : 0} 秒/章
                          </span>
                          {progress.step > 0 && (
                            <span>
                              🎯 完成率: {Math.round(getProgressPercentage(progress.step, progress?.stats?.total_chapters || targetChapters || 50))}%
                            </span>
                          )}
                        </div>
                      )}

                      {/* <div className="text-xs text-gray-500 mt-1">
                        调试：stats = {JSON.stringify(progress.stats, null, 2)}
                      </div> */}
                    </div>
                  )}

                  {progress?.stats?.chapter_completion_times && progress.stats.chapter_completion_times.length > 0 && progress.stats.total_elapsed_time && progress.stats.total_elapsed_time > 0 && (
                    <div>
                      {/* <div className="text-xs text-gray-500 mb-1">
                        调试：章节完成时间 {progress.stats.chapter_completion_times.length} 个，总耗时 {progress.stats.total_elapsed_time || 0}s
                      </div> */}
                      <ChapterTimeline
                        completionTimes={progress.stats.chapter_completion_times}
                        totalElapsedTime={progress.stats.total_elapsed_time || 0}
                      />
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* 流水线监控区域 */}
            {showPipelineMonitor && (
              <div className="border-t border-gray-200 pt-6">
                <div className="max-h-[600px] overflow-y-auto">
                  {generatedNovelId ? (
                    <PipelineExecutionTree novelId={generatedNovelId} />
                  ) : (
                    <div className="text-center py-8 text-gray-500">
                      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900 mx-auto mb-4"></div>
                      <p>等待小说创建完成...</p>
                      <p className="text-sm mt-2">小说ID生成后即可查看流水线执行数据</p>
                    </div>
                  )}
                </div>
              </div>
            )}

            {progress?.completed && progress.result?.success && (
              <div className="space-y-4">
                <div className="text-center">
                  <div className="bg-green-50 border border-green-200 rounded-md p-4">
                    <div className="flex items-center justify-center space-x-2 mb-2">
                      <span className="text-green-600">✅</span>
                      <span className="text-green-800 font-medium">小说生成完成！</span>
                    </div>
                    <p className="text-green-700 text-sm">
                      《{progress.result.novel_title}》已成功生成 {progress.result.total_chapters} 章
                    </p>
                    <p className="text-green-600 text-sm mt-1">
                      TXT文件已准备就绪，点击下载保存到本地
                    </p>
                  </div>
                </div>

                <div className="flex justify-center space-x-3">
                  <button
                    onClick={handleDownload}
                    className="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 font-medium"
                  >
                    📥 下载TXT文件
                  </button>
                  <button
                    onClick={() => {
                      onNovelCreated({
                        id: progress.result!.novel_id!,
                        title: progress.result!.novel_title!
                      });
                      handleClose();
                    }}
                    className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 font-medium"
                  >
                    📖 查看小说
                  </button>
                </div>
              </div>
            )}

            <div className="bg-gray-50 border border-gray-200 rounded-md p-4">
              <h4 className="text-sm font-medium text-gray-800 mb-2">生成信息：</h4>
              <div className="text-sm text-gray-600 space-y-1">
                <div>想法：{idea}</div>
                <div>目标章节：{targetChapters}章</div>
                <div>生成正文：{autoCreateContent ? '是' : '否'}</div>
                {progress?.result?.novel_title && (
                  <div>小说标题：{progress.result.novel_title}</div>
                )}
                {progress?.result?.total_chapters && (
                  <div>实际章节：{progress.result.total_chapters}章</div>
                )}
                {progress?.result?.chapter_stats && (
                  <div className="mt-2 pt-2 border-t border-gray-300">
                    <div className="text-xs text-gray-500 mb-1">时间统计：</div>
                    <div>总耗时：{Math.round(progress.result.chapter_stats.total_time / 60)} 分钟</div>
                    <div>平均每章：{Math.round(progress.result.chapter_stats.average_time_per_chapter)} 秒</div>
                    <div>最快章节：{Math.round(Math.min(...progress.result.chapter_stats.chapter_times))} 秒</div>
                    <div>最慢章节：{Math.round(Math.max(...progress.result.chapter_stats.chapter_times))} 秒</div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
} 