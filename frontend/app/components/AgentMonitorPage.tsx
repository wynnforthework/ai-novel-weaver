'use client';

import { useState, useEffect } from 'react';
import { useSearchParams } from 'next/navigation';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft, Bot, Activity } from 'lucide-react';
import AgentMonitor from './AgentMonitor';
import ChapterProgressMonitor from './ChapterProgressMonitor';
import AppLayout from './layout/AppLayout';

interface AgentMonitorPageProps {
  taskId?: string;
  novelId?: number;
  onBack?: () => void;
}

export default function AgentMonitorPage({ 
  taskId, 
  novelId, 
  onBack 
}: AgentMonitorPageProps) {
  const searchParams = useSearchParams();
  const urlTaskId = searchParams.get('taskId');
  const urlNovelId = searchParams.get('novelId');
  
  const finalTaskId = taskId || urlTaskId || undefined;
  const finalNovelId = novelId || (urlNovelId ? parseInt(urlNovelId) : undefined);

  const [progress, setProgress] = useState<any>(null);
  const [startTime, setStartTime] = useState<Date | null>(null);

  // 获取进度数据
  useEffect(() => {
    if (finalTaskId) {
      const fetchProgress = async () => {
        try {
          const { apiFetch } = await import('../../lib/api-config');
          const response = await apiFetch(`/api/v1/auto-novel/progress/${finalTaskId}`);
          if (response.ok) {
            const data = await response.json();
            setProgress(data);

            // 设置开始时间（如果还没有设置的话）
            if (!startTime && data.start_time) {
              setStartTime(new Date(data.start_time));
            } else if (!startTime) {
              // 如果进度数据中没有开始时间，使用当前时间作为开始时间
              setStartTime(new Date());
            }
          }
        } catch (error) {
          console.error('Failed to fetch progress:', error);
        }
      };

      fetchProgress();
      const interval = setInterval(fetchProgress, 2000);
      return () => clearInterval(interval);
    }
  }, [finalTaskId]);

  const handleBack = () => {
    if (onBack) {
      onBack();
    } else {
      // 返回主页
      window.location.href = '/';
    }
  };

  return (
    <AppLayout 
      navigationType="modern" 
      layoutType="page" 
      currentView="agent_monitor"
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
              返回
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
                <Activity className="w-8 h-8" />
                智能体监控中心
              </h1>
              <p className="text-muted-foreground mt-1">
                实时监控AI智能体的执行状态和处理流程
              </p>
            </div>
          </div>
          
          {/* 状态指示器 */}
          <div className="flex items-center gap-2">
            {finalTaskId && (
              <Badge variant="outline" className="gap-2">
                <Bot className="w-3 h-3" />
                任务ID: {finalTaskId.slice(0, 8)}...
              </Badge>
            )}
            {finalNovelId && (
              <Badge variant="outline" className="gap-2">
                小说ID: {finalNovelId}
              </Badge>
            )}
          </div>
        </div>

        {/* 章节进度监控 */}
        {finalTaskId && progress && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Bot className="w-5 h-5" />
                生成进度监控
              </CardTitle>
              <CardDescription>
                实时显示小说生成的章节进度和时间统计
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ChapterProgressMonitor
                progress={progress ? {
                  current_chapter: progress.current_chapter || 1,
                  total_chapters: progress.total_chapters || 50,
                  completed_chapters: progress.current_chapter ? progress.current_chapter - 1 : 0,
                  percentage: progress.percentage || 0,
                  current_chapter_title: `第${progress.current_chapter || 1}章`,
                  current_stage: progress.stage
                } : null}
                startTime={startTime || undefined}
                isGenerating={!progress?.completed}
                onComplete={() => {
                  console.log('Generation completed');
                }}
              />
            </CardContent>
          </Card>
        )}

        {/* 智能体执行监控 */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Activity className="w-5 h-5" />
              智能体执行监控
            </CardTitle>
            <CardDescription>
              监控所有AI智能体的执行状态、输入输出和连接关系
            </CardDescription>
          </CardHeader>
          <CardContent>
            <AgentMonitor
              taskId={finalTaskId || undefined}
              novelId={finalNovelId}
              isVisible={true}
            />
          </CardContent>
        </Card>

        {/* 帮助信息 */}
        <Card className="bg-blue-50 border-blue-200">
          <CardContent className="pt-6">
            <div className="flex items-start gap-3">
              <Bot className="w-5 h-5 text-blue-600 mt-0.5" />
              <div>
                <h3 className="font-semibold text-blue-900 mb-2">监控说明</h3>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• <strong>流程图视图</strong>：显示智能体之间的连接关系和执行流程</li>
                  <li>• <strong>时间线视图</strong>：按时间顺序显示智能体的执行历史</li>
                  <li>• <strong>阶段视图</strong>：按处理阶段分组显示智能体状态</li>
                  <li>• <strong>详细信息</strong>：查看智能体的输入输出数据和错误信息</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
