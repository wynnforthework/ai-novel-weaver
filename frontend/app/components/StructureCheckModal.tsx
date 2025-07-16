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

// 图标组件
const CheckCircleIcon = () => (
  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
  </svg>
);

const XCircleIcon = () => (
  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
  </svg>
);

const AlertTriangleIcon = () => (
  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
  </svg>
);

const PlayIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
  </svg>
);

interface StructureCheckModalProps {
  novelId: number;
  novelTitle: string;
  isOpen: boolean;
  onClose: () => void;
  onProceedToAutoGeneration?: () => void;
  onProceedToPendingAction?: () => void;
}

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

  const checkAutoGenerationReadiness = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/structure/novels/${novelId}/auto-generation-readiness`);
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
        // 结构不完整，阻止继续操作
        alert('小说结构尚未完整，无法进行此操作。请先到小说蓝图页面完成结构生成。');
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
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-900">结构完整性检查</h2>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-2">《{novelTitle}》</h3>
            <p className="text-gray-600 text-sm">
              检查小说结构是否完整，确保可以进行下一步操作。
            </p>
          </div>

          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <span className="ml-2 text-gray-600">正在检查结构状态...</span>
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
                <h3 className="text-lg font-semibold text-gray-900 mb-4">结构化任务状态</h3>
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
                        <div className="text-sm">
                          {task.completed ? (
                            <span className="text-green-600 font-medium">已完成</span>
                          ) : (
                            <span className="text-red-600 font-medium">未完成</span>
                          )}
                        </div>
                      </div>
                      
                      {!task.completed && task.missing_fields.length > 0 && (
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
                  <div className="mt-3 p-3 bg-blue-100 rounded-md">
                    <p className="text-sm text-blue-800">
                      💡 建议：前往小说蓝图页面使用"自动生成结构"功能完成结构初始化
                    </p>
                  </div>
                </div>
              )}

              {/* 操作按钮 */}
              <div className="flex justify-end space-x-3">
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
                {structureStatus.overall_completion >= 0.75 && (
                  <button
                    onClick={checkAutoGenerationReadiness}
                    className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 flex items-center"
                  >
                    <PlayIcon />
                    <span className="ml-2">继续操作</span>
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