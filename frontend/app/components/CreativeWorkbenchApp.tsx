import React, { useState, useEffect } from 'react';
import ErrorBoundary from './workbench/ErrorBoundary';
import { WorkbenchProvider } from './workbench/WorkbenchProvider';
import CreativeWorkbench from './CreativeWorkbench';
import OnboardingGuide from './workbench/OnboardingGuide';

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
interface Volume {
  id: number;
  title: string;
  blueprint: string;
  arcs: Arc[];
}

interface Arc {
  id: number;
  title: string;
  summary: string;
  chapters: Chapter[];
}

interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}
interface CreativeWorkbenchAppProps {
  initialNovel: Novel;
  onNovelUpdate: () => void;
  initialStage?: string;
}

enum CreativeStage {
  IDEA_INCUBATION = 'idea_incubation',
  BOOK_ANALYSIS = 'book_analysis',
  // Add more stages as needed
}

const CreativeWorkbenchApp = ({ initialNovel, onNovelUpdate, initialStage }: CreativeWorkbenchAppProps) => {
  const [novel, setNovel] = useState<Novel>(initialNovel);
  const [currentStage, setCurrentStage] = useState<CreativeStage>(() => {
    if (initialStage === 'book_analysis') {
      return CreativeStage.BOOK_ANALYSIS;
    }
    return CreativeStage.IDEA_INCUBATION;
  });
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  // 关键修复：当initialNovel变化时，更新本地状态
  useEffect(() => {
    console.log('CreativeWorkbenchApp: initialNovel changed', initialNovel);
    setNovel(initialNovel);
  }, [initialNovel]);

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
      console.log('Updating novel data for ID:', novel.id);
      const response = await fetch(`http://localhost:8000/api/v1/novels/${novel.id}`);
      if (response.ok) {
        const updatedNovel = await response.json();
        console.log('Novel updated:', updatedNovel);
        setNovel(updatedNovel);
      } else {
        console.error('Failed to fetch novel:', response.status, response.statusText);
        // 如果单个小说接口失败，尝试从列表接口获取
        const listResponse = await fetch('http://localhost:8000/api/v1/novels/debug/simple');
        if (listResponse.ok) {
          const novels = await listResponse.json();
          const updatedNovel = novels.find((n: Novel) => n.id === novel.id);
          if (updatedNovel) {
            console.log('Novel updated from list:', updatedNovel);
            setNovel(updatedNovel);
          }
        }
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

export default CreativeWorkbenchApp;
