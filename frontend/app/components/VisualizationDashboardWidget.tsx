import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';

interface Novel {
  id: number;
  title: string;
}

interface VisualizationPreview {
  id: string;
  title: string;
  imageUrl: string;
  novelId: number;
  novelTitle: string;
  type: string;
  createdAt: string;
}

interface VisualizationDashboardWidgetProps {
  novels: Novel[];
  onRefresh?: () => void;
}

export default function VisualizationDashboardWidget({ novels, onRefresh }: VisualizationDashboardWidgetProps) {
  const router = useRouter();
  const [recentVisualizations, setRecentVisualizations] = useState<VisualizationPreview[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedNovelId, setSelectedNovelId] = useState<number | null>(null);

  // Fetch recent visualizations
  useEffect(() => {
    if (novels.length === 0) {
      setIsLoading(false);
      return;
    }

    const fetchRecentVisualizations = async () => {
      setIsLoading(true);
      setError(null);
      
      try {
        const url = selectedNovelId 
          ? `/api/v1/visualizations/recent?novelId=${selectedNovelId}&limit=6` 
          : '/api/v1/visualizations/recent?limit=6';
          
        const response = await fetch(url);
        
        if (!response.ok) {
          throw new Error(`Failed to fetch visualizations: ${response.statusText}`);
        }
        
        const data = await response.json();
        setRecentVisualizations(data);
      } catch (err) {
        console.error('Error fetching recent visualizations:', err);
        setError(err instanceof Error ? err.message : String(err));
        setRecentVisualizations([]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchRecentVisualizations();
  }, [novels, selectedNovelId]);

  // Handle novel selection
  const handleNovelSelect = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const novelId = e.target.value ? parseInt(e.target.value) : null;
    setSelectedNovelId(novelId);
  };

  // Handle visualization click
  const handleVisualizationClick = (visualization: VisualizationPreview) => {
    router.push(`/?view=editor&novelId=${visualization.novelId}&visualization=${visualization.type}`);
  };

  // Handle refresh button click
  const handleRefresh = () => {
    if (onRefresh) {
      onRefresh();
    }
    
    // Re-fetch visualizations
    const fetchRecentVisualizations = async () => {
      setIsLoading(true);
      setError(null);
      
      try {
        const url = selectedNovelId 
          ? `/api/v1/visualizations/recent?novelId=${selectedNovelId}&limit=6` 
          : '/api/v1/visualizations/recent?limit=6';
          
        const response = await fetch(url);
        
        if (!response.ok) {
          throw new Error(`Failed to fetch visualizations: ${response.statusText}`);
        }
        
        const data = await response.json();
        setRecentVisualizations(data);
      } catch (err) {
        console.error('Error fetching recent visualizations:', err);
        setError(err instanceof Error ? err.message : String(err));
        setRecentVisualizations([]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchRecentVisualizations();
  };

  // Format date
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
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
    <div className="bg-white p-6 rounded-lg shadow-sm">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-bold">可视化仪表盘</h2>
        <div className="flex items-center space-x-2">
          <select
            value={selectedNovelId?.toString() || ''}
            onChange={handleNovelSelect}
            className="border rounded-md px-2 py-1 text-sm"
          >
            <option value="">所有小说</option>
            {novels.map(novel => (
              <option key={novel.id} value={novel.id}>{novel.title}</option>
            ))}
          </select>
          <button
            onClick={handleRefresh}
            className="bg-blue-100 hover:bg-blue-200 text-blue-700 p-1 rounded-md"
            title="刷新"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
          </button>
        </div>
      </div>
      
      {isLoading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      ) : error ? (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      ) : recentVisualizations.length === 0 ? (
        <div className="text-center py-12 bg-gray-50 rounded-lg">
          <p className="text-gray-500">暂无可视化数据</p>
          <p className="text-sm text-gray-400 mt-2">在小说编辑页面的可视化标签页中创建可视化</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {recentVisualizations.map(viz => (
            <div
              key={viz.id}
              className="border rounded-md overflow-hidden cursor-pointer hover:shadow-md transition-shadow"
              onClick={() => handleVisualizationClick(viz)}
            >
              <div className="h-32 bg-gray-100 flex items-center justify-center overflow-hidden">
                {viz.imageUrl ? (
                  <img
                    src={viz.imageUrl}
                    alt={viz.title}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="text-gray-400 text-center p-4">
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8 mx-auto mb-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                    <span>无预览图</span>
                  </div>
                )}
              </div>
              <div className="p-2">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-medium text-sm truncate">{viz.title}</h3>
                    <p className="text-xs text-gray-500 truncate">{viz.novelTitle}</p>
                  </div>
                  <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
                    {getVisualizationTypeName(viz.type)}
                  </span>
                </div>
                <p className="text-xs text-gray-400 mt-1">{formatDate(viz.createdAt)}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}