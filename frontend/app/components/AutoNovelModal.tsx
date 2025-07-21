'use client';

import { useState, useEffect } from 'react';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Zap, Download, BookOpen, X, AlertCircle, Bot } from 'lucide-react';
import ChapterProgressMonitor from './ChapterProgressMonitor';

interface GenerationProgress {
  stage: string;
  message: string;
  current_chapter?: number;
  total_chapters?: number;
  percentage?: number;
  novel_id?: number;
}

interface AutoNovelModalProps {
  isOpen: boolean;
  onClose: () => void;
  onNovelCreated?: (novelId: number) => void;
}

export default function AutoNovelModal({ isOpen, onClose, onNovelCreated }: AutoNovelModalProps) {
  const [idea, setIdea] = useState('');
  const [targetChapters, setTargetChapters] = useState(50);
  const [autoCreateContent, setAutoCreateContent] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);
  const [progress, setProgress] = useState<GenerationProgress | null>(null);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [novelId, setNovelId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [startTime, setStartTime] = useState<Date | null>(null);
  const [showAgentMonitor, setShowAgentMonitor] = useState(false);

  // 轮询进度
  useEffect(() => {
    let interval: NodeJS.Timeout;

    if (isGenerating && taskId) {
      interval = setInterval(async () => {
        try {
          const response = await fetch(`/api/v1/auto-novel/progress/${taskId}`);
          if (response.ok) {
            const data = await response.json();
            setProgress(data);

            if (data.stage === 'completed') {
              setIsGenerating(false);
              if (data.novel_id) {
                setNovelId(data.novel_id);
                if (onNovelCreated) {
                  onNovelCreated(data.novel_id);
                }
              }
              clearInterval(interval);
            } else if (data.stage === 'failed') {
              setIsGenerating(false);
              // 显示更具体的错误信息
              const errorMsg = data.result?.error || data.message || '生成失败，请重试';
              setError(errorMsg);

              // 记录详细错误信息到控制台
              console.error('小说生成失败:', {
                stage: data.stage,
                error: data.result?.error,
                message: data.message,
                fullData: data
              });

              clearInterval(interval);
            }
          }
        } catch (err) {
          console.error('Failed to fetch progress:', err);
        }
      }, 2000);
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isGenerating, taskId, onNovelCreated]);

  const handleGenerate = async () => {
    if (!idea.trim()) {
      setError('请输入您的想法');
      return;
    }

    setIsGenerating(true);
    setError(null);
    setProgress(null);
    setTaskId(null);
    setStartTime(new Date());

    try {
      const response = await fetch('/api/v1/auto-novel/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          idea: idea.trim(),
          target_chapters: targetChapters,
          auto_create_content: autoCreateContent,
        }),
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error('API Error:', response.status, errorText);

        // 尝试解析错误响应
        let errorMessage = `API Error ${response.status}`;
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorText;
        } catch {
          errorMessage = errorText || `HTTP ${response.status} 错误`;
        }

        throw new Error(errorMessage);
      }

      const result = await response.json();
      setTaskId(result.task_id);

    } catch (err) {
      setError(err instanceof Error ? err.message : '生成失败，请重试');
      setIsGenerating(false);
    }
  };

  const handleClose = () => {
    if (!isGenerating) {
      setIdea('');
      setTargetChapters(50);
      setAutoCreateContent(true);
      setProgress(null);
      setError(null);
      setTaskId(null);
      setNovelId(null);
      setStartTime(null);
      setShowAgentMonitor(false);
      onClose();
    }
  };

  const getCurrentProgressPercentage = () => {
    if (!progress) return 0;
    if (progress.percentage !== undefined) return progress.percentage;
    if (progress.current_chapter && progress.total_chapters) {
      return (progress.current_chapter / progress.total_chapters) * 100;
    }
    return 0;
  };

  const downloadNovel = async () => {
    if (!novelId) return;

    try {
      const response = await fetch(`/api/v1/auto-novel/download/${novelId}`);
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `novel_${novelId}.txt`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      }
    } catch (err) {
      console.error('Failed to download novel:', err);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={handleClose}>
      <DialogContent className="dialog-responsive max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-responsive-lg">
            <Zap className="w-5 h-5 sm:w-6 sm:h-6" />
            一键写小说
          </DialogTitle>
          <DialogDescription className="text-responsive-base">
            输入您的创意想法，AI将自动生成完整的小说
          </DialogDescription>
        </DialogHeader>

        {!isGenerating ? (
          <div className="space-y-6">
            <div className="space-y-2">
              <Label htmlFor="idea">您的想法 *</Label>
              <Textarea
                id="idea"
                value={idea}
                onChange={(e) => setIdea(e.target.value)}
                placeholder="请输入您的小说想法，比如：一个程序员穿越到修仙世界，用编程思维修炼..."
                rows={4}
                maxLength={500}
                className="resize-none"
              />
              <p className="text-xs text-muted-foreground">
                {idea.length}/500 字符
              </p>
            </div>

            <div className="space-y-2">
              <Label htmlFor="targetChapters">目标章节数</Label>
              <Input
                type="number"
                id="targetChapters"
                value={targetChapters}
                onChange={(e) => setTargetChapters(parseInt(e.target.value) || 50)}
                min="10"
                max="200"
              />
              <p className="text-xs text-muted-foreground">
                建议10-200章，每章约3000字
              </p>
            </div>

            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="autoCreateContent"
                checked={autoCreateContent}
                onChange={(e) => setAutoCreateContent(e.target.checked)}
                className="rounded border-gray-300"
              />
              <Label htmlFor="autoCreateContent" className="text-sm font-normal">
                自动生成正文内容
              </Label>
            </div>

            <Card className="bg-blue-50 border-blue-200">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm text-blue-800">生成流程</CardTitle>
              </CardHeader>
              <CardContent>
                <ol className="text-sm text-blue-700 space-y-1">
                  <li>1. 初始化小说配置和结构</li>
                  <li>2. 逐章生成内容 (显示章节进度)</li>
                  <li>3. 导出为TXT文件</li>
                </ol>
              </CardContent>
            </Card>

            <Card className="bg-yellow-50 border-yellow-200">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm text-yellow-800 flex items-center gap-2">
                  <AlertCircle className="w-4 h-4" />
                  注意事项
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="text-sm text-yellow-700 space-y-1">
                  <li>• 生成过程可能需要10-30分钟，请耐心等待</li>
                  <li>• 生成期间请不要关闭页面</li>
                  <li>• 建议先用较少章节数测试效果</li>
                  <li>• 生成完成后可以手动编辑和完善</li>
                </ul>
              </CardContent>
            </Card>

            {error && (
              <Card className="bg-destructive/10 border-destructive/20">
                <CardContent className="pt-6">
                  <div className="flex items-center space-x-2 mb-2">
                    <X className="w-4 h-4 text-destructive" />
                    <span className="text-destructive font-medium">生成失败</span>
                  </div>
                  <p className="text-destructive text-sm mb-3">{error}</p>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setError(null)}
                  >
                    关闭错误信息
                  </Button>
                </CardContent>
              </Card>
            )}

            <div className="flex flex-col sm:flex-row justify-end gap-3 pt-4">
              <Button
                variant="outline"
                onClick={handleClose}
                className="btn-mobile order-2 sm:order-1"
              >
                取消
              </Button>
              <Button
                onClick={handleGenerate}
                disabled={!idea.trim()}
                className="gap-2 btn-mobile order-1 sm:order-2"
              >
                <Zap className="w-4 h-4" />
                开始生成
              </Button>
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {/* 章节进度监控 */}
            <ChapterProgressMonitor
              progress={progress ? {
                current_chapter: progress.current_chapter || 1,
                total_chapters: progress.total_chapters || targetChapters,
                completed_chapters: progress.current_chapter ? progress.current_chapter - 1 : 0,
                percentage: getCurrentProgressPercentage(),
                current_chapter_title: `第${progress.current_chapter || 1}章`,
                current_stage: progress.stage
              } : null}
              startTime={startTime || undefined}
              isGenerating={isGenerating}
              onComplete={() => {
                // 生成完成后的处理
              }}
            />

            {/* 基本进度信息 */}
            <Card>
              <CardContent className="pt-6">
                <div className="text-center space-y-4">
                  <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-primary mx-auto"></div>
                  <div>
                    <h3 className="text-lg font-semibold mb-2">正在生成您的小说...</h3>
                    <p className="text-muted-foreground">{progress?.message || '准备开始...'}</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* 智能体监控按钮 */}
            <div className="flex justify-center">
              <Button
                variant="outline"
                onClick={() => {
                  const url = `/agent-monitor?taskId=${taskId}&novelId=${novelId || ''}`;
                  window.open(url, '_blank');
                }}
                className="gap-2"
                disabled={!taskId}
              >
                <Bot className="w-4 h-4" />
                打开智能体监控
              </Button>
            </div>

            {progress?.stage === 'completed' && (
              <Card className="bg-green-50 border-green-200">
                <CardContent className="pt-6">
                  <div className="text-center space-y-4">
                    <div className="text-green-600">
                      <BookOpen className="w-12 h-12 mx-auto mb-2" />
                      <h3 className="text-lg font-semibold">小说生成完成！</h3>
                      <p className="text-sm">您的小说已经成功生成</p>
                    </div>
                    <div className="flex gap-3 justify-center">
                      <Button onClick={downloadNovel} className="gap-2">
                        <Download className="w-4 h-4" />
                        下载小说
                      </Button>
                      <Button variant="outline" onClick={handleClose}>
                        关闭
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}