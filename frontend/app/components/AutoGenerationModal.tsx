'use client';

import { useState } from 'react';

export interface AutoGenerationConfig {
  mode: 'count' | 'infinite';
  targetCount?: number;
  autoCreateContent: boolean;
  delayBetweenChapters: number;
}

interface AutoGenerationModalProps {
  isOpen: boolean;
  onClose: () => void;
  onStart: (config: AutoGenerationConfig) => void;
  isRunning: boolean;
}

export default function AutoGenerationModal({ isOpen, onClose, onStart, isRunning }: AutoGenerationModalProps) {
  const [config, setConfig] = useState<AutoGenerationConfig>({
    mode: 'count',
    targetCount: 5,
    autoCreateContent: true,
    delayBetweenChapters: 2000, // 2秒延迟
  });

  const handleSubmit = () => {
    console.log('[自动生成模态框] 提交配置:', config);
    onStart(config);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex justify-center items-center z-50">
      <div className="bg-white p-8 rounded-lg shadow-2xl w-full max-w-lg">
        <h2 className="text-2xl font-bold mb-6">自动生成章节</h2>
        
        <div className="space-y-6">
          {/* 生成模式 */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">生成模式</label>
            <div className="space-y-2">
              <label className="flex items-center">
                <input
                  type="radio"
                  name="mode"
                  value="count"
                  checked={config.mode === 'count'}
                  onChange={(e) => setConfig({ ...config, mode: e.target.value as 'count' | 'infinite' })}
                  className="mr-2"
                />
                <span>生成指定数量的章节</span>
              </label>
              <label className="flex items-center">
                <input
                  type="radio"
                  name="mode"
                  value="infinite"
                  checked={config.mode === 'infinite'}
                  onChange={(e) => setConfig({ ...config, mode: e.target.value as 'count' | 'infinite' })}
                  className="mr-2"
                />
                <span>持续生成直到手动停止</span>
              </label>
            </div>
          </div>

          {/* 目标数量 */}
          {config.mode === 'count' && (
            <div>
              <label htmlFor="targetCount" className="block text-sm font-medium text-gray-700 mb-2">
                目标章节数量
              </label>
              <input
                type="number"
                id="targetCount"
                min="1"
                max="50"
                value={config.targetCount || 5}
                onChange={(e) => setConfig({ ...config, targetCount: parseInt(e.target.value) })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          )}

          {/* 自动创建正文 */}
          <div>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={config.autoCreateContent}
                onChange={(e) => setConfig({ ...config, autoCreateContent: e.target.checked })}
                className="mr-2"
              />
              <span className="text-sm text-gray-700">自动创建正文（如果关闭，只会创建章纲）</span>
            </label>
          </div>

          {/* 延迟设置 */}
          <div>
            <label htmlFor="delay" className="block text-sm font-medium text-gray-700 mb-2">
              章节间延迟（毫秒）
            </label>
            <select
              id="delay"
              value={config.delayBetweenChapters}
              onChange={(e) => setConfig({ ...config, delayBetweenChapters: parseInt(e.target.value) })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value={1000}>1秒</option>
              <option value={2000}>2秒</option>
              <option value={3000}>3秒</option>
              <option value={5000}>5秒</option>
              <option value={10000}>10秒</option>
            </select>
            <p className="text-xs text-gray-500 mt-1">
              建议设置适当延迟以避免API限制
            </p>
          </div>

          {/* 提示信息 */}
          <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
            <h4 className="text-sm font-medium text-blue-800 mb-2">工作流程：</h4>
            <ul className="text-sm text-blue-700 space-y-1">
              <li>1. 检查最后一章的状态</li>
              <li>2. 如果没有章纲，创建章纲</li>
              <li>3. 如果有章纲但没有正文且开启了自动创建正文，创建正文</li>
              <li>4. 如果章节完整，创建下一章的章纲</li>
              <li>5. 重复以上步骤直到达到目标或手动停止</li>
            </ul>
          </div>
        </div>

        <div className="flex justify-end space-x-4 mt-8">
          <button
            onClick={onClose}
            className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300"
            disabled={isRunning}
          >
            取消
          </button>
          <button
            onClick={handleSubmit}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400"
            disabled={isRunning}
          >
            开始自动生成
          </button>
        </div>
      </div>
    </div>
  );
} 