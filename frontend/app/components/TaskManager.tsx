'use client';

import React, { useState, useEffect, useCallback } from 'react';

// 任务状态枚举
export enum TaskStatus {
  PENDING = 'pending',
  RUNNING = 'running',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
  PAUSED = 'paused'
}

// 任务类型枚举
export enum TaskType {
  AUTO_NOVEL = 'auto_novel',
  CHAPTER_GENERATION = 'chapter_gen',
  NOVEL_ANALYSIS = 'novel_analysis',
  VISUALIZATION = 'visualization',
  EXPORT = 'export'
}

// 任务接口
export interface Task {
  task_id: string;
  task_type: TaskType;
  status: TaskStatus;
  title: string;
  description: string;
  progress: number;
  current_step?: string;
  result: any;
  error_message?: string;
  novel_id?: number;
  created_at: string;
  started_at?: string;
  completed_at?: string;
}

interface TaskManagerProps {
  novelId?: number;
  onTaskCompleted?: (task: Task) => void;
}

export default function TaskManager({ novelId, onTaskCompleted }: TaskManagerProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [processedTasks, setProcessedTasks] = useState<Set<string>>(new Set());

  // 获取任务列表 - 简化版本，避免循环依赖
  const fetchTasks = useCallback(async () => {
    try {
      setError(null);
      const params = new URLSearchParams();
      if (novelId) {
        params.append('novel_id', novelId.toString());
      }
      
      const response = await fetch(`http://localhost:8000/api/v1/tasks/?${params}`);
      if (!response.ok) {
        throw new Error('获取任务列表失败');
      }
      
      const data = await response.json();
      setTasks(data.tasks || []);
    } catch (err) {
      console.error('获取任务列表失败:', err);
      setError(err instanceof Error ? err.message : '未知错误');
    } finally {
      setIsLoading(false);
    }
  }, [novelId]);

  // 取消任务
  const cancelTask = async (taskId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/tasks/${taskId}/cancel`, {
        method: 'POST'
      });
      
      if (!response.ok) {
        throw new Error('取消任务失败');
      }
      
      // 刷新任务列表
      fetchTasks();
    } catch (err) {
      setError(err instanceof Error ? err.message : '取消任务失败');
    }
  };

  // 删除任务
  const deleteTask = async (taskId: string) => {
    if (!confirm('确定要删除这个任务吗？此操作不可恢复。')) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/api/v1/tasks/${taskId}`, {
        method: 'DELETE'
      });
      
      if (!response.ok) {
        throw new Error('删除任务失败');
      }
      
      // 刷新任务列表
      fetchTasks();
    } catch (err) {
      setError(err instanceof Error ? err.message : '删除任务失败');
    }
  };

  // 获取任务状态颜色
  const getStatusColor = (status: TaskStatus) => {
    switch (status) {
      case TaskStatus.PENDING:
        return 'text-yellow-600 bg-yellow-100';
      case TaskStatus.RUNNING:
        return 'text-blue-600 bg-blue-100';
      case TaskStatus.COMPLETED:
        return 'text-green-600 bg-green-100';
      case TaskStatus.FAILED:
        return 'text-red-600 bg-red-100';
      case TaskStatus.CANCELLED:
        return 'text-gray-600 bg-gray-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  // 获取任务状态文本
  const getStatusText = (status: TaskStatus) => {
    switch (status) {
      case TaskStatus.PENDING:
        return '等待中';
      case TaskStatus.RUNNING:
        return '运行中';
      case TaskStatus.COMPLETED:
        return '已完成';
      case TaskStatus.FAILED:
        return '失败';
      case TaskStatus.CANCELLED:
        return '已取消';
      default:
        return '未知';
    }
  };

  // 获取任务类型文本
  const getTaskTypeText = (taskType: TaskType) => {
    switch (taskType) {
      case TaskType.AUTO_NOVEL:
        return '一键写小说';
      case TaskType.CHAPTER_GENERATION:
        return '章节生成';
      case TaskType.NOVEL_ANALYSIS:
        return '小说分析';
      case TaskType.VISUALIZATION:
        return '可视化';
      case TaskType.EXPORT:
        return '导出';
      default:
        return '未知任务';
    }
  };

  // 初始加载和定期刷新任务状态
  useEffect(() => {
    let interval: NodeJS.Timeout;
    let isMounted = true;

    // 定义内部的获取任务函数，避免外部依赖
    const loadTasks = async () => {
      if (!isMounted) return;
      
      try {
        setError(null);
        const params = new URLSearchParams();
        if (novelId) {
          params.append('novel_id', novelId.toString());
        }
        
        const response = await fetch(`http://localhost:8000/api/v1/tasks/?${params}`);
        if (!response.ok) {
          throw new Error('获取任务列表失败');
        }
        
        const data = await response.json();
        setTasks(data.tasks || []);
      } catch (err) {
        console.error('获取任务列表失败:', err);
        setError(err instanceof Error ? err.message : '未知错误');
      } finally {
        setIsLoading(false);
      }
    };

    // 立即加载一次
    loadTasks();
    
    // 设置定时器 - 简单的定期刷新策略
    interval = setInterval(() => {
      if (isMounted) {
        loadTasks();
      }
    }, 5000); // 每5秒刷新一次，减少频率
    
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [novelId]); // 只依赖外部props

  // 检查任务完成 - 避免重复调用
  useEffect(() => {
    if (tasks.length > 0 && onTaskCompleted) {
      const newCompletedTasks = tasks.filter(task => 
        task.status === TaskStatus.COMPLETED && 
        !processedTasks.has(task.task_id)
      );
      
      if (newCompletedTasks.length > 0) {
        newCompletedTasks.forEach(task => {
          onTaskCompleted(task);
          setProcessedTasks(prev => new Set(Array.from(prev).concat(task.task_id)));
        });
      }
    }
  }, [tasks, onTaskCompleted, processedTasks]);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center p-4">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-2">加载任务列表...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <div className="text-red-800">❌ {error}</div>
        <button
          onClick={() => {
            setError(null);
            fetchTasks();
          }}
          className="mt-2 text-sm text-red-600 hover:text-red-800 underline"
        >
          重试
        </button>
      </div>
    );
  }

  if (tasks.length === 0) {
    return (
      <div className="text-center text-gray-500 p-4">
        暂无任务
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-medium">任务列表</h3>
        <button
          onClick={fetchTasks}
          className="text-sm text-blue-600 hover:text-blue-800"
        >
          🔄 刷新
        </button>
      </div>

      <div className="space-y-3">
        {tasks.map((task) => (
          <div
            key={task.task_id}
            className="border border-gray-200 rounded-lg p-4 bg-white shadow-sm"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-2 mb-2">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(task.status)}`}>
                    {getStatusText(task.status)}
                  </span>
                  <span className="text-sm text-gray-500">
                    {getTaskTypeText(task.task_type)}
                  </span>
                </div>
                
                <h4 className="font-medium text-gray-900 mb-1">
                  {task.title}
                </h4>
                
                {task.description && (
                  <p className="text-sm text-gray-600 mb-2">
                    {task.description}
                  </p>
                )}
                
                {task.status === TaskStatus.RUNNING && (
                  <div className="mb-2">
                    <div className="flex items-center justify-between text-sm text-gray-600 mb-1">
                      <span>{task.current_step || '处理中...'}</span>
                      <span>{task.progress}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${task.progress}%` }}
                      ></div>
                    </div>
                  </div>
                )}
                
                {task.error_message && (
                  <div className="text-sm text-red-600 bg-red-50 p-2 rounded">
                    ❌ {task.error_message}
                  </div>
                )}
                
                <div className="text-xs text-gray-500 mt-2">
                  创建时间: {new Date(task.created_at).toLocaleString()}
                  {task.completed_at && (
                    <span className="ml-4">
                      完成时间: {new Date(task.completed_at).toLocaleString()}
                    </span>
                  )}
                </div>
              </div>
              
              <div className="ml-4 flex space-x-2">
                {task.status === TaskStatus.COMPLETED && task.task_type === TaskType.AUTO_NOVEL && task.result?.novel_id && (
                  <button
                    onClick={() => {
                      window.location.href = `/workbench/${task.result.novel_id}`;
                    }}
                    className="text-sm bg-green-600 text-white px-3 py-1 rounded hover:bg-green-700"
                  >
                    查看小说
                  </button>
                )}
                
                {(task.status === TaskStatus.PENDING || task.status === TaskStatus.RUNNING) && (
                  <button
                    onClick={() => cancelTask(task.task_id)}
                    className="text-sm bg-red-600 text-white px-3 py-1 rounded hover:bg-red-700"
                  >
                    取消
                  </button>
                )}
                
                {(task.status === TaskStatus.COMPLETED || task.status === TaskStatus.FAILED || task.status === TaskStatus.CANCELLED) && (
                  <button
                    onClick={() => deleteTask(task.task_id)}
                    className="text-sm bg-gray-600 text-white px-3 py-1 rounded hover:bg-gray-700"
                  >
                    删除
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}