import React, { useState, useEffect } from 'react';

interface StructureTask {
  task_id: string;
  name: string;
  description: string;
  missing_fields: string[];
  completed: boolean;
}

interface StructureStatus {
  novel_id: number;
  novel_title: string;
  overall_completion: number;
  tasks: { [key: string]: StructureTask };
  missing_tasks: Array<{
    task_id: string;
    name: string;
    description: string;
    missing_fields: string[];
  }>;
  recommendations: string[];
}

interface StructureCheckModalProps {
  novelId: number;
  novelTitle: string;
  isOpen: boolean;
  onClose: () => void;
  onProceedToAutoGeneration?: () => void;
  onProceedToPendingAction?: () => void;
}

const CheckCircleIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const XCircleIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const ClockIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const AlertTriangleIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
  </svg>
);

const PlayIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1.586a1 1 0 01.707.293l2.414 2.414a1 1 0 00.707.293H15M9 10V9a2 2 0 012-2h2a2 2 0 012 2v1M9 10H8a2 2 0 00-2 2v1a2 2 0 002 2h1m0-4h6m0 0v1a2 2 0 01-2 2H9" />
  </svg>
);

export default function StructureCheckModal({ 
  novelId, 
  novelTitle, 
  isOpen, 
  onClose, 
  onProceedToAutoGeneration,
  onProceedToPendingAction
}: StructureCheckModalProps) {
  const [structureStatus, setStructureStatus] = useState<StructureStatus | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [completingTask, setCompletingTask] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      fetchStructureStatus();
    }
  }, [isOpen, novelId]);

  const fetchStructureStatus = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/v1/structure/novels/${novelId}/status`);
      if (!response.ok) {
        throw new Error('Failed to fetch structure status');
      }
      const data = await response.json();
      setStructureStatus(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch structure status');
    } finally {
      setIsLoading(false);
    }
  };

  const completeTask = async (taskId: string) => {
    setCompletingTask(taskId);
    setError(null);
    
    try {
      const response = await fetch(`/api/v1/structure/novels/${novelId}/complete-task`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ task_id: taskId }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to complete task');
      }
      
      // 重新获取状态
      await fetchStructureStatus();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to complete task');
    } finally {
      setCompletingTask(null);
    }
  };

  const checkAutoGenerationReadiness = async () => {
    try {
      const response = await fetch(`/api/v1/structure/novels/${novelId}/auto-generation-readiness`);
      if (!response.ok) {
        throw new Error('Failed to check readiness');
      }
      const data = await response.json();
      
      if (data.ready) {
        if (onProceedToPendingAction) {
          onProceedToPendingAction();
        } else {
          onProceedToAutoGeneration?.();
        }
        onClose();
      } else {
        alert('小说结构尚未完整，请先完成必要的结构化任务');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to check readiness');
    }
  };

  const getTaskIcon = (completed: boolean) => {
    return completed ? (
      <CheckCircleIcon />
    ) : (
      <XCircleIcon />
    );
  };

  const getTaskColor = (completed: boolean) => {
    return completed ? 'text-green-600' : 'text-red-600';
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto m-4">
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold text-gray-900">
              《{novelTitle}》结构完整性检查
            </h2>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <XCircleIcon />
            </button>
          </div>
        </div>

        <div className="p-6">
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <span className="ml-3 text-gray-600">正在检查小说结构...</span>
            </div>
          ) : error ? (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
              <div className="flex items-center">
                <AlertTriangleIcon />
                <span className="ml-2 text-red-800 font-medium">错误</span>
              </div>
              <p className="text-red-700 mt-1">{error}</p>
            </div>
          ) : structureStatus ? (
            <div className="space-y-6">
              {/* 总体完成度 */}
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-lg font-semibold text-gray-900">总体完成度</h3>
                  <span className={`text-2xl font-bold ${
                    structureStatus.overall_completion >= 0.75 ? 'text-green-600' :
                    structureStatus.overall_completion >= 0.5 ? 'text-yellow-600' :
                    'text-red-600'
                  }`}>
                    {Math.round(structureStatus.overall_completion * 100)}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-3">
                  <div 
                    className={`h-3 rounded-full transition-all duration-300 ${
                      structureStatus.overall_completion >= 0.75 ? 'bg-green-600' :
                      structureStatus.overall_completion >= 0.5 ? 'bg-yellow-600' :
                      'bg-red-600'
                    }`}
                    style={{ width: `${structureStatus.overall_completion * 100}%` }}
                  />
                </div>
              </div>

              {/* 任务列表 */}
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4">结构化任务</h3>
                <div className="space-y-3">
                  {Object.entries(structureStatus.tasks).map(([taskId, task]) => (
                    <div key={taskId} className="border border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <div className={getTaskColor(task.completed)}>
                            {getTaskIcon(task.completed)}
                          </div>
                          <div>
                            <h4 className="font-medium text-gray-900">{task.name}</h4>
                            <p className="text-sm text-gray-600">{task.description}</p>
                          </div>
                        </div>
                        {!task.completed && (
                          <button
                            onClick={() => completeTask(taskId)}
                            disabled={completingTask === taskId}
                            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md disabled:opacity-50 disabled:cursor-not-allowed"
                          >
                            {completingTask === taskId ? (
                              <div className="flex items-center">
                                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                                处理中...
                              </div>
                            ) : (
                              '完成任务'
                            )}
                          </button>
                        )}
                      </div>
                      {task.missing_fields && task.missing_fields.length > 0 && (
                        <div className="mt-3 pl-8">
                          <p className="text-sm text-gray-600 mb-1">缺少字段:</p>
                          <ul className="text-sm text-red-600 space-y-1">
                            {task.missing_fields.map((field, index) => (
                              <li key={index}>• {field}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* 建议 */}
              {structureStatus.recommendations && structureStatus.recommendations.length > 0 && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-blue-900 mb-3">建议</h3>
                  <ul className="text-blue-800 space-y-2">
                    {structureStatus.recommendations.map((recommendation, index) => (
                      <li key={index} className="flex items-start">
                        <span className="text-blue-600 mr-2">•</span>
                        <span>{recommendation}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* 操作按钮 */}
              <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
                <button
                  onClick={onClose}
                  className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300"
                >
                  关闭
                </button>
                <button
                  onClick={fetchStructureStatus}
                  className="px-4 py-2 text-blue-700 bg-blue-100 rounded-md hover:bg-blue-200"
                >
                  刷新状态
                </button>
                {onProceedToPendingAction && (
                  <button
                    onClick={() => {
                      checkAutoGenerationReadiness();
                      // 如果准备好了，会在checkAutoGenerationReadiness中调用onProceedToPendingAction
                    }}
                    className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 flex items-center"
                  >
                    <PlayIcon />
                    <span className="ml-2">完成结构检查后继续</span>
                  </button>
                )}
                {onProceedToAutoGeneration && !onProceedToPendingAction && (
                  <button
                    onClick={checkAutoGenerationReadiness}
                    className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 flex items-center"
                  >
                    <PlayIcon />
                    <span className="ml-2">开始自动生成</span>
                  </button>
                )}
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
} 