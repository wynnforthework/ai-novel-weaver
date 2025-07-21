'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft, BarChart3, TrendingUp, PieChart, Activity } from 'lucide-react';
import AppLayout from './layout/AppLayout';
import VisualizationView from './VisualizationView';

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: any;
}

interface VisualizationPageProps {
  novelId?: number;
  onBack?: () => void;
}

export default function VisualizationPage({ 
  novelId, 
  onBack 
}: VisualizationPageProps) {
  const searchParams = useSearchParams();
  const urlNovelId = searchParams.get('novelId');
  
  const finalNovelId = novelId || (urlNovelId ? parseInt(urlNovelId) : undefined);
  
  const [novel, setNovel] = useState<Novel | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 获取小说数据
  useEffect(() => {
    if (finalNovelId) {
      const fetchNovel = async () => {
        try {
          setIsLoading(true);
          const response = await fetch(`http://localhost:8000/api/v1/novels/${finalNovelId}`);
          
          if (response.ok) {
            const data = await response.json();
            setNovel(data);
          } else {
            setError('小说不存在或无法访问');
          }
        } catch (error) {
          console.error('Failed to fetch novel:', error);
          setError('获取小说数据失败');
        } finally {
          setIsLoading(false);
        }
      };

      fetchNovel();
    } else {
      setError('未指定小说ID');
      setIsLoading(false);
    }
  }, [finalNovelId]);

  const handleBack = () => {
    if (onBack) {
      onBack();
    } else {
      // 返回创作工作台
      window.location.href = `/?view=workbench&novelId=${finalNovelId}`;
    }
  };

  if (isLoading) {
    return (
      <AppLayout 
        navigationType="modern" 
        layoutType="page" 
        currentView="visualization"
      >
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="text-center space-y-4">
            <div className="w-8 h-8 animate-spin rounded-full border-2 border-primary border-t-transparent mx-auto" />
            <p className="text-muted-foreground">加载可视化数据中...</p>
          </div>
        </div>
      </AppLayout>
    );
  }

  if (error || !novel) {
    return (
      <AppLayout 
        navigationType="modern" 
        layoutType="page" 
        currentView="visualization"
      >
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="text-center space-y-4">
            <div className="text-red-500 text-6xl mb-4">⚠️</div>
            <h2 className="text-2xl font-bold text-gray-800 mb-2">加载失败</h2>
            <p className="text-gray-600 mb-4">{error}</p>
            <Button onClick={handleBack} variant="outline">
              返回
            </Button>
          </div>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout 
      navigationType="modern" 
      layoutType="page" 
      currentView="visualization"
      novelId={novel.id.toString()}
      novelTitle={novel.title}
    >
      <div className="space-y-6">
        {/* 页面头部 */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button
              variant="outline"
              size="sm"
              onClick={handleBack}
              className="gap-2"
            >
              <ArrowLeft className="w-4 h-4" />
              返回工作台
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
                <BarChart3 className="w-8 h-8" />
                可视化仪表盘
              </h1>
              <p className="text-muted-foreground mt-1">
                {novel.title} - 数据分析与可视化
              </p>
            </div>
          </div>
          
          {/* 小说信息 */}
          <div className="flex items-center gap-2">
            <Badge variant="outline" className="gap-2">
              小说ID: {novel.id}
            </Badge>
          </div>
        </div>

        {/* 概览卡片 */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">总章节数</p>
                  <p className="text-2xl font-bold">--</p>
                </div>
                <BarChart3 className="w-8 h-8 text-blue-600" />
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">总字数</p>
                  <p className="text-2xl font-bold">--</p>
                </div>
                <TrendingUp className="w-8 h-8 text-green-600" />
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">角色数量</p>
                  <p className="text-2xl font-bold">--</p>
                </div>
                <PieChart className="w-8 h-8 text-purple-600" />
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">完成度</p>
                  <p className="text-2xl font-bold">--%</p>
                </div>
                <Activity className="w-8 h-8 text-orange-600" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* 小说基本信息 */}
        <Card>
          <CardHeader>
            <CardTitle>小说信息</CardTitle>
            <CardDescription>
              基本信息和配置概览
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <Label className="text-sm font-medium text-muted-foreground">标题</Label>
                <p className="text-lg font-semibold">{novel.title}</p>
              </div>
              <div>
                <Label className="text-sm font-medium text-muted-foreground">创作理念</Label>
                <p className="text-sm">{novel.high_level_concept}</p>
              </div>
            </div>
            
            {novel.config && (
              <div>
                <Label className="text-sm font-medium text-muted-foreground">配置信息</Label>
                <div className="mt-2 p-3 bg-muted rounded-lg">
                  <pre className="text-xs overflow-auto">
                    {JSON.stringify(novel.config, null, 2)}
                  </pre>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* 可视化组件 */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BarChart3 className="w-5 h-5" />
              数据可视化
            </CardTitle>
            <CardDescription>
              小说结构、进度和统计数据的可视化展示
            </CardDescription>
          </CardHeader>
          <CardContent>
            <VisualizationView novelId={novel.id} />
          </CardContent>
        </Card>

        {/* 帮助信息 */}
        <Card className="bg-blue-50 border-blue-200">
          <CardContent className="pt-6">
            <div className="flex items-start gap-3">
              <BarChart3 className="w-5 h-5 text-blue-600 mt-0.5" />
              <div>
                <h3 className="font-semibold text-blue-900 mb-2">可视化说明</h3>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• <strong>章节分析</strong>：显示各章节的字数、结构和质量指标</li>
                  <li>• <strong>角色关系</strong>：展示角色之间的关系网络和重要性</li>
                  <li>• <strong>情节发展</strong>：分析故事情节的起伏和节奏变化</li>
                  <li>• <strong>写作进度</strong>：跟踪创作进度和时间分布</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}

// 临时的 Label 组件
function Label({ className, children }: { className?: string; children: React.ReactNode }) {
  return <label className={className}>{children}</label>;
}
