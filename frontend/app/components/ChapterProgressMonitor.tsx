'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { 
  Clock, 
  CheckCircle, 
  FileText, 
  Timer,
  BookOpen,
  Zap,
  Target,
  TrendingUp
} from 'lucide-react';

interface ChapterProgress {
  current_chapter: number;
  total_chapters: number;
  completed_chapters: number;
  percentage: number;
  estimated_time_remaining?: number;
  average_time_per_chapter?: number;
  current_chapter_title?: string;
  current_stage?: string;
}

interface ChapterProgressMonitorProps {
  progress: ChapterProgress | null;
  startTime?: Date;
  isGenerating: boolean;
  onComplete?: () => void;
}

export default function ChapterProgressMonitor({ 
  progress, 
  startTime, 
  isGenerating,
  onComplete 
}: ChapterProgressMonitorProps) {
  const [elapsedTime, setElapsedTime] = useState(0);
  const [estimatedTotal, setEstimatedTotal] = useState<number | null>(null);

  // 计时器
  useEffect(() => {
    if (!isGenerating || !startTime) return;

    const interval = setInterval(() => {
      const now = new Date();
      const elapsed = Math.floor((now.getTime() - startTime.getTime()) / 1000);
      setElapsedTime(elapsed);
    }, 1000);

    return () => clearInterval(interval);
  }, [isGenerating, startTime]);

  // 估算总时间
  useEffect(() => {
    if (progress && progress.average_time_per_chapter && progress.total_chapters) {
      const estimated = progress.average_time_per_chapter * progress.total_chapters;
      setEstimatedTotal(estimated);
    }
  }, [progress]);

  const formatTime = (seconds: number): string => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  const getProgressColor = (percentage: number): string => {
    if (percentage < 25) return 'bg-red-500';
    if (percentage < 50) return 'bg-orange-500';
    if (percentage < 75) return 'bg-yellow-500';
    return 'bg-green-500';
  };

  const getStageIcon = (stage?: string) => {
    switch (stage) {
      case 'blueprint':
        return <FileText className="w-4 h-4" />;
      case 'chapter_content':
        return <Zap className="w-4 h-4" />;
      case 'validation':
        return <CheckCircle className="w-4 h-4" />;
      default:
        return <BookOpen className="w-4 h-4" />;
    }
  };

  if (!progress) {
    return (
      <Card className="w-full">
        <CardContent className="pt-6">
          <div className="text-center text-muted-foreground">
            等待生成开始...
          </div>
        </CardContent>
      </Card>
    );
  }

  const progressPercentage = progress.percentage || 0;
  const remainingChapters = progress.total_chapters - progress.completed_chapters;
  const estimatedRemaining = progress.estimated_time_remaining || 
    (progress.average_time_per_chapter ? progress.average_time_per_chapter * remainingChapters : null);

  return (
    <div className="space-y-4">
      {/* 主要进度卡片 */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Target className="w-5 h-5" />
            章节生成进度
          </CardTitle>
          <CardDescription>
            正在生成第 {progress.current_chapter} 章，共 {progress.total_chapters} 章
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* 主进度条 */}
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span>总体进度</span>
              <span className="font-medium">{progressPercentage.toFixed(1)}%</span>
            </div>
            <Progress 
              value={progressPercentage} 
              className="h-3"
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>{progress.completed_chapters} 已完成</span>
              <span>{remainingChapters} 剩余</span>
            </div>
          </div>

          {/* 当前章节信息 */}
          {progress.current_chapter_title && (
            <div className="p-3 bg-muted rounded-lg">
              <div className="flex items-center gap-2 mb-2">
                {getStageIcon(progress.current_stage)}
                <span className="font-medium">当前章节</span>
                {progress.current_stage && (
                  <Badge variant="outline">{progress.current_stage}</Badge>
                )}
              </div>
              <div className="text-sm">
                第{progress.current_chapter}章: {progress.current_chapter_title}
              </div>
            </div>
          )}

          {/* 时间统计 */}
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-sm font-medium">
                <Timer className="w-4 h-4" />
                已用时间
              </div>
              <div className="text-2xl font-bold text-primary">
                {formatTime(elapsedTime)}
              </div>
            </div>
            
            {estimatedRemaining && (
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-sm font-medium">
                  <Clock className="w-4 h-4" />
                  预计剩余
                </div>
                <div className="text-2xl font-bold text-muted-foreground">
                  {formatTime(Math.floor(estimatedRemaining))}
                </div>
              </div>
            )}
          </div>

          <Separator />

          {/* 详细统计 */}
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-green-600">
                {progress.completed_chapters}
              </div>
              <div className="text-xs text-muted-foreground">已完成章节</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-blue-600">
                {progress.current_chapter}
              </div>
              <div className="text-xs text-muted-foreground">当前章节</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-orange-600">
                {remainingChapters}
              </div>
              <div className="text-xs text-muted-foreground">剩余章节</div>
            </div>
          </div>

          {/* 平均速度 */}
          {progress.average_time_per_chapter && (
            <div className="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
              <div className="flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-blue-600" />
                <span className="text-sm font-medium text-blue-800">平均生成速度</span>
              </div>
              <div className="text-sm font-bold text-blue-600">
                {formatTime(Math.floor(progress.average_time_per_chapter))}/章
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* 完成提示 */}
      {progressPercentage >= 100 && onComplete && (
        <Card className="bg-green-50 border-green-200">
          <CardContent className="pt-6">
            <div className="text-center space-y-4">
              <div className="text-green-600">
                <CheckCircle className="w-12 h-12 mx-auto mb-2" />
                <h3 className="text-lg font-semibold">生成完成！</h3>
                <p className="text-sm">
                  总共生成了 {progress.total_chapters} 章节，用时 {formatTime(elapsedTime)}
                </p>
              </div>
              <Button onClick={onComplete} className="gap-2">
                <BookOpen className="w-4 h-4" />
                查看完整小说
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
