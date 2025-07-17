import React, { useState } from 'react';

interface VisualizationShareDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onShare: (options: Record<string, any>) => void;
  visualizationType: string;
  title: string;
  isSharing: boolean;
  shareUrl?: string;
}

export default function VisualizationShareDialog({
  isOpen,
  onClose,
  onShare,
  visualizationType,
  title,
  isSharing,
  shareUrl
}: VisualizationShareDialogProps) {
  const [shareOptions, setShareOptions] = useState<Record<string, any>>({
    includeTitle: true,
    expiresIn: '7d'
  });

  if (!isOpen) return null;

  // Handle option change
  const handleOptionChange = (optionName: string, value: any) => {
    setShareOptions({
      ...shareOptions,
      [optionName]: value
    });
  };

  // Handle share button click
  const handleShareClick = () => {
    onShare(shareOptions);
  };

  // Handle copy link button click
  const handleCopyLink = () => {
    if (shareUrl) {
      navigator.clipboard.writeText(shareUrl);
      alert('链接已复制到剪贴板');
    }
  };

  // Get visualization type name
  const getVisualizationTypeName = (type: string) => {
    const typeNames: Record<string, string> = {
      'novel_structure': '小说结构',
      'character_relationships': '角色关系',
      'timeline': '时间线',
      'world_map': '世界地图',
      'character_arcs': '角色弧线',
      'theme_analysis': '主题分析',
      'dashboard': '综合仪表盘'
    };
    
    return typeNames[type] || type;
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-lg p-6 w-full max-w-md">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-semibold">分享可视化</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        
        <div className="mb-4">
          <p className="text-gray-600 mb-1">可视化类型</p>
          <p className="font-medium">{getVisualizationTypeName(visualizationType)}</p>
        </div>
        
        <div className="mb-4">
          <p className="text-gray-600 mb-1">标题</p>
          <p className="font-medium">{title}</p>
        </div>
        
        {shareUrl ? (
          <div className="mb-6">
            <p className="text-gray-600 mb-2">分享链接</p>
            <div className="flex">
              <input
                type="text"
                value={shareUrl}
                readOnly
                className="border rounded-l p-2 w-full bg-gray-50"
              />
              <button
                onClick={handleCopyLink}
                className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-r"
              >
                复制
              </button>
            </div>
          </div>
        ) : (
          <>
            <div className="mb-6">
              <p className="text-gray-600 mb-2">分享选项</p>
              <div className="space-y-2">
                <label className="flex items-center">
                  <input
                    type="checkbox"
                    checked={shareOptions.includeTitle}
                    onChange={(e) => handleOptionChange('includeTitle', e.target.checked)}
                    className="mr-2"
                  />
                  包含标题
                </label>
                <div>
                  <label className="block text-sm mb-1">有效期</label>
                  <select
                    value={shareOptions.expiresIn}
                    onChange={(e) => handleOptionChange('expiresIn', e.target.value)}
                    className="border rounded p-2 w-full"
                  >
                    <option value="1d">1天</option>
                    <option value="7d">7天</option>
                    <option value="30d">30天</option>
                    <option value="never">永久</option>
                  </select>
                </div>
              </div>
            </div>
            
            <div className="flex justify-end">
              <button
                onClick={onClose}
                className="bg-gray-200 hover:bg-gray-300 text-gray-800 font-semibold py-2 px-4 rounded-md mr-2"
              >
                取消
              </button>
              <button
                onClick={handleShareClick}
                disabled={isSharing}
                className="bg-purple-600 hover:bg-purple-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
              >
                {isSharing ? '分享中...' : '生成分享链接'}
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}