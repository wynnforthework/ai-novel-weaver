'use client';

import React from 'react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';
import { BookOpen, Edit, Trash2 } from 'lucide-react';

interface NovelCardProps {
  novel: {
    id: number;
    title: string;
    high_level_concept: string;
    config: {
      language: string;
      word_count_min: number;
      word_count_max: number;
    };
    volumes?: any[];
  };
  onEdit?: (novelId: number) => void;
  onDelete?: (novelId: number) => void;
  onView?: (novelId: number) => void;
  onWorkbench?: (novelId: number) => void;
  className?: string;
}

export default function NovelCard({
  novel,
  onEdit,
  onDelete,
  onView,
  onWorkbench,
  className
}: NovelCardProps) {
  // 计算进度（基于章节完成度）
  const calculateProgress = () => {
    if (!novel.volumes || novel.volumes.length === 0) return 0;

    let totalChapters = 0;
    let completedChapters = 0;

    novel.volumes.forEach((volume: any) => {
      if (volume.arcs) {
        volume.arcs.forEach((arc: any) => {
          if (arc.chapters) {
            totalChapters += arc.chapters.length;
            completedChapters += arc.chapters.filter((chapter: any) =>
              chapter.content && chapter.content.trim().length > 0
            ).length;
          }
        });
      }
    });

    return totalChapters > 0 ? (completedChapters / totalChapters) * 100 : 0;
  };

  const progress = calculateProgress();

  return (
    <Card className={cn(
      "group hover:shadow-lg transition-all duration-200 hover:-translate-y-1",
      "border-border/50 hover:border-border",
      className
    )}>
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-2">
          <div className="flex-1 min-w-0">
            <CardTitle className="text-lg font-semibold line-clamp-2 group-hover:text-primary transition-colors">
              {novel.title}
            </CardTitle>
          </div>
          <BookOpen className="w-5 h-5 text-muted-foreground group-hover:text-primary transition-colors" />
        </div>
      </CardHeader>

      <CardContent className="pb-4">
        <CardDescription className="line-clamp-3 text-sm leading-relaxed h-16 overflow-hidden">
          {novel.high_level_concept}
        </CardDescription>
        
        {progress > 0 && (
          <div className="mt-4 space-y-2">
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>创作进度</span>
              <span>{Math.round(progress)}%</span>
            </div>
            <Progress value={progress} className="h-2" />
          </div>
        )}
      </CardContent>

      <CardFooter className="pt-0 flex flex-col gap-3">
        {/* 主要操作按钮 */}
        <Button
          onClick={() => onWorkbench?.(novel.id)}
          className="w-full gap-2 btn-mobile"
          size="sm"
        >
          <Edit className="w-4 h-4" />
          <span className="hidden sm:inline">创作工作台</span>
          <span className="sm:hidden">工作台</span>
        </Button>

        {/* 次要操作 */}
        <div className="flex justify-between items-center w-full text-xs text-muted-foreground">
          <span>{novel.volumes?.length || 0} 卷</span>
          <div className="flex gap-1">
            {onEdit && (
              <Button
                onClick={() => onEdit(novel.id)}
                variant="ghost"
                size="sm"
                className="h-8 w-8 p-0 hover:text-primary btn-mobile"
              >
                <Edit className="w-3 h-3" />
              </Button>
            )}
            {onDelete && (
              <Button
                onClick={() => onDelete(novel.id)}
                variant="ghost"
                size="sm"
                className="h-8 w-8 p-0 hover:text-destructive btn-mobile"
              >
                <Trash2 className="w-3 h-3" />
              </Button>
            )}
          </div>
        </div>
      </CardFooter>
    </Card>
  );
}
