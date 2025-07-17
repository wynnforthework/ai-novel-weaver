import React, { useState } from 'react';

interface VisualizationExportDialogProps {
  isOpen: boolean;
  onClose: () => void;
  onExport: (format: string, options: Record<string, any>) => void;
  visualizationType: string;
  title: string;
  isExporting: boolean;
}

export default function VisualizationExportDialog({
  isOpen,
  onClose,
  onExport,
  visualizationType,
  title,
  isExporting
}: VisualizationExportDialogProps) {
  const [selectedFormat, setSelectedFormat] = useState<string>('png');
  const [exportOptions, setExportOptions] = useState<Record<string, any>>({
    quality: 'high',
    includeTitle: true,
    includeBorder: false
  });

  if (!isOpen) return null;

  // Handle format selection
  const handleFormatChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSelectedFormat(e.target.value);
  };

  // Handle option change
  const handleOptionChange = (optionName: string, value: any) => {
    setExportOptions({
      ...exportOptions,
      [optionName]: value
    });
  };

  // Handle export button click
  const handleExportClick = () => {
    onExport(selectedFormat, exportOptions);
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
          <h2 className="text-xl font-semibold">导出可视化</h2>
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
        
        <div className="mb-4">
          <p className="text-gray-600 mb-2">导出格式</p>
          <div className="flex space-x-4">
            <label className="flex items-center">
              <input
                type="radio"
                name="format"
                value="png"
                checked={selectedFormat === 'png'}
                onChange={handleFormatChange}
                className="mr-2"
              />
              PNG
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                name="format"
                value="pdf"
                checked={selectedFormat === 'pdf'}
                onChange={handleFormatChange}
                className="mr-2"
              />
              PDF
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                name="format"
                value="svg"
                checked={selectedFormat === 'svg'}
                onChange={handleFormatChange}
                className="mr-2"
              />
              SVG
            </label>
          </div>
        </div>
        
        <div className="mb-6">
          <p className="text-gray-600 mb-2">导出选项</p>
          <div className="space-y-2">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={exportOptions.includeTitle}
                onChange={(e) => handleOptionChange('includeTitle', e.target.checked)}
                className="mr-2"
              />
              包含标题
            </label>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={exportOptions.includeBorder}
                onChange={(e) => handleOptionChange('includeBorder', e.target.checked)}
                className="mr-2"
              />
              包含边框
            </label>
            <div>
              <label className="block text-sm mb-1">质量</label>
              <select
                value={exportOptions.quality}
                onChange={(e) => handleOptionChange('quality', e.target.value)}
                className="border rounded p-2 w-full"
              >
                <option value="low">低</option>
                <option value="medium">中</option>
                <option value="high">高</option>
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
            onClick={handleExportClick}
            disabled={isExporting}
            className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
          >
            {isExporting ? '导出中...' : '导出'}
          </button>
        </div>
      </div>
    </div>
  );
}