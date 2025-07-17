import React, { useState, useEffect } from 'react';
import ErrorBoundary from './workbench/ErrorBoundary';
import { WorkbenchProvider } from './workbench/WorkbenchProvider';
import CreativeWorkbench from './CreativeWorkbench';
import OnboardingGuide from './workbench/OnboardingGuide';
import { Volume } from './NovelView';

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: {
    language: string;
    word_count_min: number;
    word_count_max: number;
  };
  volumes: Volume[];
}

interface CreativeWorkbenchAppProps {
  initialNovel: Novel;
}

export default function CreativeWorkbenchApp({ initialNovel }: CreativeWorkbenchAppProps) {
  const [novel, setNovel] = useState<Novel>(initialNovel);
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  // 检查是否需要显示引导
  useEffect(() => {
    const hasCompletedOnboarding = localStorage.getItem('workbench-onboarding-completed');
    const hasSkippedOnboarding = localStorage.getItem('workbench-onboarding-skipped');
    
    if (!hasCompletedOnboarding && !hasSkippedOnboarding) {
      // 延迟显示引导，让用户先看到界面
      setTimeout(() => {
        setShowOnboarding(true);
      }, 1000);
    }
  }, []);

  // 更新小说数据
  const handleNovelUpdate = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(`/api/v1/novels/${novel.id}`);
      if (response.ok) {
        const updatedNovel = await response.json();
        setNovel(updatedNovel);
      }
    } catch (error) {
      console.error('Failed to update novel:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ErrorBoundary>
      <WorkbenchProvider>
        <div className="h-screen overflow-hidden">
          {/* 加载指示器 */}
          {isLoading && (
            <div className="fixed top-4 right-4 z-40">
              <div className="bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg flex items-center space-x-2">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                <span className="text-sm">同步中...</span>
              </div>
            </div>
          )}

          {/* 主要工作台 */}
          <CreativeWorkbench 
            novel={novel} 
            onNovelUpdate={handleNovelUpdate}
          />

          {/* 新手引导 */}
          <OnboardingGuide
            isOpen={showOnboarding}
            onClose={() => setShowOnboarding(false)}
            onComplete={() => setShowOnboarding(false)}
          />
        </div>
      </WorkbenchProvider>
    </ErrorBoundary>
  );
}
