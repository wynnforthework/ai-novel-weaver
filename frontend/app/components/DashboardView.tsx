import React, { useState, useEffect } from 'react';
import VisualizationDashboardWidget from './VisualizationDashboardWidget';

interface Novel {
  id: number;
  title: string;
}

interface DashboardViewProps {
  novels?: Novel[];
  isLoading?: boolean;
}

export default function DashboardView({ novels = [], isLoading = false }: DashboardViewProps) {
  const [recentNovels, setRecentNovels] = useState<Novel[]>([]);
  
  // Fetch recent novels if not provided
  useEffect(() => {
    if (!Array.isArray(novels) || novels.length === 0) {
      fetch("http://localhost:8000/api/v1/novels/debug/simple")
        .then((res) => res.json())
        .then((data) => {
          setRecentNovels(data);
        })
        .catch((err) => {
          console.error("Failed to fetch novels:", err);
          setRecentNovels([]);
        });
    } else {
      setRecentNovels(novels);
    }
  }, [novels]);

  return (
    <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">可视化仪表盘</h1>
        
        {isLoading ? (
          <div className="text-center p-10">加载中...</div>
        ) : (
          <div className="space-y-8">
            <VisualizationDashboardWidget 
              novels={recentNovels}
              onRefresh={() => {
                // Refresh novels data
                fetch("http://localhost:8000/api/v1/novels/debug/simple")
                  .then((res) => res.json())
                  .then((data) => {
                    setRecentNovels(data);
                  })
                  .catch((err) => {
                    console.error("Failed to fetch novels:", err);
                  });
              }}
            />
            
            {/* Additional dashboard widgets can be added here */}
            <div className="bg-white p-6 rounded-lg shadow-sm">
              <h2 className="text-xl font-bold mb-4">创作统计</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <h3 className="text-lg font-semibold text-blue-700">总字数</h3>
                  <p className="text-3xl font-bold mt-2">
                    {Array.isArray(recentNovels) && recentNovels.length > 0 ? 
                      `${(Math.random() * 100000).toFixed(0)}` : 
                      '0'}
                  </p>
                </div>
                <div className="bg-green-50 p-4 rounded-lg">
                  <h3 className="text-lg font-semibold text-green-700">完成章节</h3>
                  <p className="text-3xl font-bold mt-2">
                    {Array.isArray(recentNovels) && recentNovels.length > 0 ? 
                      `${(Math.random() * 50).toFixed(0)}` : 
                      '0'}
                  </p>
                </div>
                <div className="bg-purple-50 p-4 rounded-lg">
                  <h3 className="text-lg font-semibold text-purple-700">创作天数</h3>
                  <p className="text-3xl font-bold mt-2">
                    {Array.isArray(recentNovels) && recentNovels.length > 0 ? 
                      `${(Math.random() * 30).toFixed(0)}` : 
                      '0'}
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}