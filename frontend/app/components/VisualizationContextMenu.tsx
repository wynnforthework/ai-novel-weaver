import React from 'react';
import { useRouter } from 'next/navigation';
import { Chapter, Novel } from './VisualizationView';

interface VisualizationContextMenuProps {
  novel: Novel;
  chapter?: Chapter;
  onClose: () => void;
}

// Helper functions for generating menu items (not hooks)
const generateNovelVisualizationItems = (
  novel: Novel,
  handleNovelVisualization: (type: string) => void
) => [
    {
      id: 'novel_structure',
      label: '小说结构可视化',
      icon: '📊',
      onClick: () => handleNovelVisualization('novel_structure'),
    },
    {
      id: 'character_relationships',
      label: '角色关系可视化',
      icon: '👥',
      onClick: () => handleNovelVisualization('character_relationships'),
    },
    {
      id: 'timeline',
      label: '时间线可视化',
      icon: '⏱️',
      onClick: () => handleNovelVisualization('timeline'),
    },
    {
      id: 'world_map',
      label: '世界地图可视化',
      icon: '�️',
      onClick: () => handleNovelVisualization('world_map'),
    },
    {
      id: 'theme_analysis',
      label: '主题分析可视化',
      icon: '🔍',
      onClick: () => handleNovelVisualization('theme_analysis'),
    },
    {
      id: 'dashboard',
      label: '综合仪表盘',
      icon: '📈',
      onClick: () => handleNovelVisualization('dashboard'),
    },
  ];

// Helper function for chapter visualizations (not a hook)
const generateChapterVisualizationItems = (
  novel: Novel,
  chapterId: number,
  handleChapterVisualization: (type: string, id: number) => void
) => [
    {
      id: 'chapter_character_arcs',
      label: '角色弧线可视化',
      icon: '📉',
      onClick: () => handleChapterVisualization('character_arcs', chapterId),
    },
    {
      id: 'chapter_theme_analysis',
      label: '章节主题分析',
      icon: '🔍',
      onClick: () => handleChapterVisualization('theme_analysis', chapterId),
    },
  ];

export default function VisualizationContextMenu({
  novel,
  chapter,
  onClose,
}: VisualizationContextMenuProps) {
  const router = useRouter();

  // Generate visualization for the entire novel
  const handleNovelVisualization = (visualizationType: string) => {
    // Switch to the visualization tab with the selected type
    router.push(`/?view=editor&novelId=${novel.id}&visualization=${visualizationType}`);
    onClose();
  };

  // Generate visualization for a specific chapter
  const handleChapterVisualization = (visualizationType: string, chapterId: number) => {
    // Switch to the visualization tab with the selected type and chapter
    router.push(`/?view=editor&novelId=${novel.id}&visualization=${visualizationType}&chapterId=${chapterId}`);
    onClose();
  };

  // Generate menu items
  const novelItems = generateNovelVisualizationItems(novel, handleNovelVisualization);
  const chapterItems = chapter ? generateChapterVisualizationItems(novel, chapter.id, handleChapterVisualization) : [];

  return (
    <div className="bg-white rounded-md shadow-lg py-1 min-w-[200px] border border-gray-200">
      <div className="px-4 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider">
        可视化选项
      </div>

      {/* Novel-level visualizations */}
      {novelItems.map((item) => (
        <button
          key={item.id}
          onClick={item.onClick}
          className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 hover:text-gray-900 flex items-center"
        >
          <span className="mr-2">{item.icon}</span>
          {item.label}
        </button>
      ))}

      {/* Chapter-level visualizations */}
      {chapterItems.length > 0 && (
        <>
          <div className="border-t border-gray-200 my-1"></div>
          <div className="px-4 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider">
            章节可视化
          </div>
          {chapterItems.map((item) => (
            <button
              key={item.id}
              onClick={item.onClick}
              className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 hover:text-gray-900 flex items-center"
            >
              <span className="mr-2">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </>
      )}
    </div>
  );
}