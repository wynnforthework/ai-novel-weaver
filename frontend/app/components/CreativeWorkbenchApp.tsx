import React, { useState, useEffect } from 'react';
import ErrorBoundary from './workbench/ErrorBoundary';
import { WorkbenchProvider } from './workbench/WorkbenchProvider';
import CreativeWorkbench from './CreativeWorkbench';
import OnboardingGuide from './workbench/OnboardingGuide';
import ModernNavigation from './layout/ModernNavigation';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';
import { Loader2, HelpCircle, Save } from 'lucide-react';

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

  // 计算创作进度
  const calculateProgress = () => {
    if (!novel.volumes || novel.volumes.length === 0) return 0;

    let totalChapters = 0;
    let completedChapters = 0;

    novel.volumes.forEach(volume => {
      volume.arcs.forEach(arc => {
        totalChapters += arc.chapters.length;
        completedChapters += arc.chapters.filter(chapter => chapter.content && chapter.content.trim()).length;
      });
    });

    return totalChapters > 0 ? (completedChapters / totalChapters) * 100 : 0;
  };

  // 保存功能
  const handleSave = async () => {
    setIsLoading(true);
    try {
      // 这里可以添加保存逻辑
      await new Promise(resolve => setTimeout(resolve, 1000)); // 模拟保存
      console.log('Novel saved successfully');
    } catch (error) {
      console.error('Failed to save novel:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ErrorBoundary>
      <WorkbenchProvider>
        <div className="h-screen overflow-hidden bg-background">
          {/* 现代化导航栏 */}
          <ModernNavigation
            currentView="workbench"
            novelId={novel.id.toString()}
            novelTitle={novel.title}
          />

          {/* 加载指示器 */}
          {isLoading && (
            <Card className="fixed top-20 right-4 z-40 shadow-lg">
              <CardContent className="pt-4">
                <div className="flex items-center gap-3">
                  <Loader2 className="w-4 h-4 animate-spin text-primary" />
                  <span className="text-sm font-medium">同步中...</span>
                </div>
              </CardContent>
            </Card>
          )}

          {/* 主要工作台容器 */}
          <div className="h-[calc(100vh-4rem)] flex flex-col">
            {/* 工作台标题栏 */}
            <div className="h-14 bg-card border-b flex items-center justify-between px-6 shadow-sm">
              <div className="flex items-center gap-4">
                <div>
                  <h1 className="text-xl font-bold text-foreground">{novel.title}</h1>
                  <p className="text-sm text-muted-foreground">创作工作台</p>
                </div>
                <Badge variant="outline" className="text-xs">
                  {novel.config.language === 'chinese' ? '中文' : novel.config.language}
                </Badge>
              </div>

              <div className="flex items-center gap-3">
                {/* 进度指示 */}
                <div className="flex items-center gap-2 min-w-[120px]">
                  <Progress value={calculateProgress()} className="h-2 flex-1" />
                  <span className="text-xs text-muted-foreground font-medium">
                    {Math.round(calculateProgress())}%
                  </span>
                </div>

                {/* 工具按钮 */}
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setShowOnboarding(true)}
                  className="gap-2"
                >
                  <HelpCircle className="w-4 h-4" />
                  <span className="hidden sm:inline">帮助</span>
                </Button>

                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleSave}
                  disabled={isLoading}
                  className="gap-2"
                >
                  <Save className="w-4 h-4" />
                  <span className="hidden sm:inline">保存</span>
                </Button>
              </div>
            </div>

            {/* 主要工作台 */}
            <div className="flex-1 overflow-hidden">
              <CreativeWorkbench
                novel={novel}
                onNovelUpdate={handleNovelUpdate}
              />
            </div>
          </div>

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
