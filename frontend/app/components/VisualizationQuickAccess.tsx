import React from 'react';
import { useRouter } from 'next/navigation';
import { Novel } from './VisualizationView';

interface VisualizationQuickAccessProps {
  novel: Novel;
}

export default function VisualizationQuickAccess({ novel }: VisualizationQuickAccessProps) {
  const router = useRouter();

  // Handle visualization selection
  const handleVisualizationSelect = (visualizationType: string) => {
    router.push(`/?view=editor&novelId=${novel.id}&visualization=${visualizationType}`);
  };

  // Visualization types with icons and colors
  const visualizationTypes = [
    { id: 'novel_structure', name: '小说结构', icon: '📊', color: 'bg-green-100 text-green-800', description: '可视化小说的章节和卷结构' },
    { id: 'character_relationships', name: '角色关系', icon: '👥', color: 'bg-purple-100 text-purple-800', description: '可视化角色之间的关系网络' },
    { id: 'timeline', name: '时间线', icon: '⏱️', color: 'bg-yellow-100 text-yellow-800', description: '可视化故事的时间线和事件' },
    { id: 'world_map', name: '世界地图', icon: '🗺️', color: 'bg-indigo-100 text-indigo-800', description: '可视化故事的地理位置和设定' },
    { id: 'character_arcs', name: '角色弧线', icon: '📉', color: 'bg-red-100 text-red-800', description: '可视化角色在故事中的发展轨迹' },
    { id: 'theme_analysis', name: '主题分析', icon: '🔍', color: 'bg-blue-100 text-blue-800', description: '可视化故事中的主题和元素' },
    { id: 'dashboard', name: '综合仪表盘', icon: '📈', color: 'bg-teal-100 text-teal-800', description: '包含所有可视化的综合视图' }
  ];

  return (
    <div className="mb-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
      <h3 className="text-lg font-semibold text-blue-800 mb-2">可视化工具</h3>
      <p className="text-sm text-blue-700 mb-4">
        使用可视化工具来探索和分析您的小说结构、角色关系、时间线等。右键点击小说标题或章节可以快速访问特定的可视化选项。
      </p>
      <div className="grid grid-cols-2 md:grid-cols-3 gap-3" role="list" aria-label="快速访问可视化工具">
        {visualizationTypes.map(item => (
          <button
            key={item.id}
            onClick={() => handleVisualizationSelect(item.id)}
            className="flex items-center p-3 rounded-lg border border-gray-200 bg-white hover:bg-gray-50 transition-colors"
            role="listitem"
            aria-label={`快速生成${item.name}可视化`}
            aria-describedby={`quick-desc-${item.id}`}
          >
            <span 
              className={`flex items-center justify-center w-8 h-8 rounded-full ${item.color} mr-3`}
              aria-hidden="true"
            >
              {item.icon}
            </span>
            <div className="text-left">
              <div className="font-medium">{item.name}</div>
              <div className="text-xs text-gray-500 mt-1" id={`quick-desc-${item.id}`}>{item.description}</div>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}