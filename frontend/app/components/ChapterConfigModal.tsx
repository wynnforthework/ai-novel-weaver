import React, { useState, useEffect } from 'react';

interface ChapterConfigModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (title: string, summary: string, wordCountMin: number, wordCountMax: number) => void;
  initialConfig?: {
    title?: string;
    summary?: string;
    wordCountMin?: number;
  };
  isRegenerating?: boolean;
  isSubmitting?: boolean;
}

const ChapterConfigModal: React.FC<ChapterConfigModalProps> = ({
  isOpen,
  onClose,
  onSubmit,
  initialConfig = {},
  isRegenerating = false,
  isSubmitting = false
}) => {
  const [title, setTitle] = useState(initialConfig.title || '');
  const [summary, setSummary] = useState(initialConfig.summary || '');
  const [wordCountMin, setWordCountMin] = useState(initialConfig.wordCountMin || 1000);

  useEffect(() => {
    if (isOpen) {
      setTitle(initialConfig.title || '');
      setSummary(initialConfig.summary || '');
      setWordCountMin(initialConfig.wordCountMin || 1000);
    }
  }, [isOpen, initialConfig]);

  const handleSubmit = () => {
    if (summary.trim()) {
      // 传递0作为wordCountMax，表示不使用最大值限制
      onSubmit(title, summary, wordCountMin, 0);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md">
        <h2 className="text-xl font-bold mb-4">
          {isRegenerating ? '重新生成章节' : '创建新章节'}
        </h2>
        
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            章节标题
          </label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="章节标题（可选）"
          />
        </div>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            章节大纲 *
          </label>
          <textarea
            value={summary}
            onChange={(e) => setSummary(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            rows={4}
            placeholder="请输入章节大纲..."
            required
          />
        </div>

        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            最少字数
          </label>
          <input
            type="number"
            value={wordCountMin}
            onChange={(e) => setWordCountMin(Number(e.target.value))}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            min="100"
            max="50000"
          />
          <p className="text-sm text-gray-500 mt-1">
            章节字数将大于等于此值
          </p>
        </div>

        <div className="flex justify-end space-x-3">
          <button
            onClick={onClose}
            className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50"
            disabled={isSubmitting}
          >
            取消
          </button>
          <button
            onClick={handleSubmit}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
            disabled={!summary.trim() || isSubmitting}
          >
            {isSubmitting ? '处理中...' : (isRegenerating ? '重新生成' : '创建章节')}
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChapterConfigModal; 