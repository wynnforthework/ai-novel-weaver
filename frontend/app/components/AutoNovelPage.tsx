'use client';

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  Zap,
  Lightbulb,
  BookOpen,
  Users,
  MapPin,
  Clock,
  Sparkles,
  RefreshCw,
  Play,
  Save,
  Eye,
  Bot
} from 'lucide-react';
import AppLayout from './layout/AppLayout';

interface AutoNovelPageProps {
  onBack?: () => void;
}

interface NovelConfig {
  title: string;
  concept: string;
  genre: string;
  style: string;
  target_chapters: number;
  language: string;
}

interface CreativeIdea {
  id: string;
  type: 'character' | 'plot' | 'setting' | 'theme';
  title: string;
  description: string;
  tags: string[];
  generated_at: string;
}

interface GenerationProgress {
  stage: string;
  current_chapter?: number;
  total_chapters?: number;
  percentage?: number;
  novel_id?: number;
  message?: string;
  result?: {
    error?: string;
    success?: boolean;
  };
}

export default function AutoNovelPage({ onBack }: AutoNovelPageProps) {
  const [activeTab, setActiveTab] = useState('create');
  const [isGenerating, setIsGenerating] = useState(false);
  const [progress, setProgress] = useState<GenerationProgress | null>(null);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [novelId, setNovelId] = useState<number | null>(null);
  const [startTime, setStartTime] = useState<Date | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [novelConfig, setNovelConfig] = useState<NovelConfig>({
    title: '',
    concept: '',
    genre: '奇幻',
    style: '第三人称',
    target_chapters: 3,
    language: 'zh'
  });
  
  const [creativeIdeas, setCreativeIdeas] = useState<CreativeIdea[]>([]);
  const [selectedIdeas, setSelectedIdeas] = useState<string[]>([]);
  const [ideaPrompt, setIdeaPrompt] = useState('');

  // 监控生成进度
  useEffect(() => {
    let interval: NodeJS.Timeout;
    let retryCount = 0; // 将retryCount移到外层作用域
    let isMounted = true; // 添加组件挂载状态检查
    const maxRetries = 3;

    console.log('进度监控useEffect触发:', { isGenerating, taskId }); // 调试日志

    if (isGenerating && taskId) {
      const fetchProgress = async () => {
        if (!isMounted) return; // 检查组件是否仍然挂载

        try {
          const controller = new AbortController();
          const timeoutId = setTimeout(() => controller.abort(), 15000); // 增加到15秒超时

          const response = await fetch(`/api/v1/auto-novel/progress/${taskId}`, {
            signal: controller.signal,
            headers: {
              'Cache-Control': 'no-cache',
              'Pragma': 'no-cache'
            }
          });

          clearTimeout(timeoutId);

          if (!isMounted) return; // 再次检查组件状态

          if (response.ok) {
            const data = await response.json();
            setProgress(data);
            setError(null); // 清除之前的错误
            retryCount = 0; // 重置重试计数

            console.log('进度更新:', data); // 添加调试日志

            if (data.stage === 'completed') {
              setIsGenerating(false);
              setNovelId(data.novel_id);

              // 生成完成后跳转到工作台
              setTimeout(() => {
                window.location.href = `/?view=workbench&novelId=${data.novel_id}`;
              }, 2000);
            } else if (data.stage === 'failed' || data.stage === 'error') {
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
            } else if (data.stage === 'not_found') {
              // 任务不存在，可能已过期
              console.warn('任务不存在或已过期:', taskId);
              retryCount++;
              if (retryCount >= maxRetries) {
                setIsGenerating(false);
                setError('任务已过期或不存在，请重新开始生成');
              }
            }
          } else {
            console.warn('进度查询响应错误:', response.status, response.statusText);
            retryCount++;
            if (retryCount >= maxRetries && isMounted) {
              setIsGenerating(false);
              setError(`无法获取生成进度: HTTP ${response.status}`);
            }
          }
        } catch (error) {
          console.error('Error fetching progress:', error);

          // 如果是AbortError且组件已卸载，不需要处理
          if (error instanceof Error && error.name === 'AbortError' && !isMounted) {
            return;
          }

          retryCount++;

          if (error instanceof Error && error.name === 'AbortError') {
            console.warn('进度查询超时，重试中...');
          }

          if (retryCount >= maxRetries && isMounted) {
            setIsGenerating(false);
            const errorMsg = error instanceof Error ? error.message : '网络连接异常';
            setError(`网络连接异常: ${errorMsg}`);
          }
        }
      };

      // 立即执行一次，然后设置定时器
      fetchProgress();
      interval = setInterval(fetchProgress, 3000); // 改为3秒间隔，减少服务器压力
    }

    return () => {
      isMounted = false; // 标记组件已卸载
      if (interval) clearInterval(interval);
    };
  }, [isGenerating, taskId]);

  // 重置生成状态
  const resetGenerationState = () => {
    setIsGenerating(false);
    setProgress(null);
    setTaskId(null);
    setError(null);
    setStartTime(null);
    setNovelId(null);
  };

  // 停止生成
  const stopGeneration = () => {
    console.log('用户停止生成');
    resetGenerationState();
  };

  // 生成创意想法
  const generateIdeas = async (type: string) => {
    setIsGenerating(true);
    try {
      // 模拟API调用
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      const newIdeas: CreativeIdea[] = [
        {
          id: `${type}_${Date.now()}_1`,
          type: type as any,
          title: type === 'character' ? '神秘的魔法师' : 
                type === 'plot' ? '失落的古代遗迹' :
                type === 'setting' ? '浮空之城' : '善恶的边界',
          description: type === 'character' ? '一位隐居在森林深处的老魔法师，掌握着失传的古老魔法' :
                      type === 'plot' ? '主角意外发现了一座隐藏在迷雾中的古代遗迹，里面藏着改变世界的秘密' :
                      type === 'setting' ? '一座漂浮在云端的神秘城市，居住着拥有飞行能力的种族' :
                      '在这个世界里，善与恶的界限变得模糊，英雄与反派的身份可能随时互换',
          tags: type === 'character' ? ['魔法', '智者', '隐居'] :
               type === 'plot' ? ['冒险', '秘密', '古代'] :
               type === 'setting' ? ['奇幻', '飞行', '神秘'] :
               ['哲学', '道德', '复杂'],
          generated_at: new Date().toISOString()
        },
        {
          id: `${type}_${Date.now()}_2`,
          type: type as any,
          title: type === 'character' ? '年轻的盗贼' : 
                type === 'plot' ? '时间循环的诅咒' :
                type === 'setting' ? '地下城市' : '友谊与背叛',
          description: type === 'character' ? '一个技艺高超但内心善良的年轻盗贼，专门偷取恶人的财富' :
                      type === 'plot' ? '主角被困在同一天的时间循环中，必须找到打破诅咒的方法' :
                      type === 'setting' ? '一个建在地下洞穴系统中的庞大城市，由各种地底种族共同居住' :
                      '深厚的友谊面临严峻考验，背叛与原谅成为故事的核心主题',
          tags: type === 'character' ? ['盗贼', '正义', '年轻'] :
               type === 'plot' ? ['时间', '循环', '诅咒'] :
               type === 'setting' ? ['地下', '多种族', '洞穴'] :
               ['友谊', '背叛', '情感'],
          generated_at: new Date().toISOString()
        }
      ];
      
      setCreativeIdeas(prev => [...prev, ...newIdeas]);
    } catch (error) {
      console.error('生成创意失败:', error);
    } finally {
      setIsGenerating(false);
    }
  };

  // 生成自定义创意
  const generateCustomIdea = async () => {
    if (!ideaPrompt.trim()) return;
    
    setIsGenerating(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      const newIdea: CreativeIdea = {
        id: `custom_${Date.now()}`,
        type: 'theme',
        title: '自定义创意',
        description: `基于"${ideaPrompt}"的创意想法：这是一个充满想象力的概念，可以发展成为引人入胜的故事元素。`,
        tags: ['自定义', '创意', '原创'],
        generated_at: new Date().toISOString()
      };
      
      setCreativeIdeas(prev => [newIdea, ...prev]);
      setIdeaPrompt('');
    } catch (error) {
      console.error('生成自定义创意失败:', error);
    } finally {
      setIsGenerating(false);
    }
  };

  // 创建小说 - 使用一键写小说API
  const handleCreateNovel = async () => {
    if (!novelConfig.title.trim() || !novelConfig.concept.trim()) {
      setError('请填写小说标题和概念');
      return;
    }

    console.log('开始生成小说...'); // 调试日志

    // 重置所有状态
    resetGenerationState();
    setIsGenerating(true);
    setStartTime(new Date());

    try {
      // 构建创意描述
      let ideaDescription = novelConfig.concept;

      // 添加选中的创意元素
      if (selectedIdeas.length > 0) {
        const selectedIdeaDetails = creativeIdeas.filter((idea: CreativeIdea) => selectedIdeas.includes(idea.id));
        const ideaTexts = selectedIdeaDetails.map((idea: CreativeIdea) => `${idea.title}: ${idea.description}`);
        ideaDescription += '\n\n创意元素:\n' + ideaTexts.join('\n');
      }

      // 添加配置信息
      ideaDescription += `\n\n小说配置:
- 类型: ${novelConfig.genre}
- 风格: ${novelConfig.style}
- 目标章数: ${novelConfig.target_chapters}章
- 语言: ${novelConfig.language}`;

      const response = await fetch('/api/v1/auto-novel/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          idea: ideaDescription,
          target_chapters: novelConfig.target_chapters,
          auto_create_content: true,
          title: novelConfig.title
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setTaskId(data.task_id);
        console.log('Auto novel generation started:', data);
      } else {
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
    } catch (error) {
      console.error('Error starting novel generation:', error);
      setError(`启动小说生成失败: ${error instanceof Error ? error.message : String(error)}`);
      setIsGenerating(false);
    }
  };

  const toggleIdeaSelection = (ideaId: string) => {
    setSelectedIdeas(prev => 
      prev.includes(ideaId) 
        ? prev.filter(id => id !== ideaId)
        : [...prev, ideaId]
    );
  };

  return (
    <AppLayout 
      navigationType="modern" 
      layoutType="container"
      className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100"
    >
      <div className="max-w-6xl mx-auto space-y-6">
        {/* 页面头部 */}
        <div className="text-center space-y-4">
          <div className="flex items-center justify-center gap-3">
            <div className="p-3 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full">
              <Zap className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              AI 一键写小说
            </h1>
          </div>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            结合创意孵化与智能创作，让AI帮助您构思和创作精彩的小说作品
          </p>
        </div>

        {/* 主要内容 */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-2 mb-8">
            <TabsTrigger value="create" className="gap-2">
              <BookOpen className="w-4 h-4" />
              创作小说
            </TabsTrigger>
            <TabsTrigger value="ideas" className="gap-2">
              <Lightbulb className="w-4 h-4" />
              创意孵化
            </TabsTrigger>
          </TabsList>

          {/* 创作小说标签页 */}
          <TabsContent value="create" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* 基本配置 */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BookOpen className="w-5 h-5" />
                    小说配置
                  </CardTitle>
                  <CardDescription>
                    设置您的小说基本信息和创作参数
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="title">小说标题</Label>
                    <Input
                      id="title"
                      value={novelConfig.title}
                      onChange={(e) => setNovelConfig(prev => ({ ...prev, title: e.target.value }))}
                      placeholder="输入您的小说标题"
                    />
                  </div>
                  
                  <div className="space-y-2">
                    <Label htmlFor="concept">故事概念</Label>
                    <Textarea
                      id="concept"
                      value={novelConfig.concept}
                      onChange={(e) => setNovelConfig(prev => ({ ...prev, concept: e.target.value }))}
                      placeholder="描述您的故事核心概念和主要情节"
                      rows={4}
                    />
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="genre">类型</Label>
                      <select
                        id="genre"
                        value={novelConfig.genre}
                        onChange={(e) => setNovelConfig(prev => ({ ...prev, genre: e.target.value }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="奇幻">奇幻</option>
                        <option value="科幻">科幻</option>
                        <option value="悬疑">悬疑</option>
                        <option value="言情">言情</option>
                        <option value="历史">历史</option>
                        <option value="现实">现实</option>
                      </select>
                    </div>
                    
                    <div className="space-y-2">
                      <Label htmlFor="style">叙述风格</Label>
                      <select
                        id="style"
                        value={novelConfig.style}
                        onChange={(e) => setNovelConfig(prev => ({ ...prev, style: e.target.value }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="第一人称">第一人称</option>
                        <option value="第三人称">第三人称</option>
                        <option value="全知视角">全知视角</option>
                      </select>
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <Label htmlFor="target_chapters">目标章数</Label>
                    <Input
                      id="target_chapters"
                      type="number"
                      min="1"
                      max="100"
                      value={novelConfig.target_chapters}
                      onChange={(e) => setNovelConfig(prev => ({ ...prev, target_chapters: parseInt(e.target.value) || 3 }))}
                      placeholder="请输入目标章数"
                      className="w-full"
                    />
                    <p className="text-sm text-gray-500">建议：短篇3-5章，中篇10-20章，长篇30章以上</p>
                  </div>
                </CardContent>
              </Card>

              {/* 已选创意 */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Sparkles className="w-5 h-5" />
                    已选创意
                    {selectedIdeas.length > 0 && (
                      <Badge variant="secondary">{selectedIdeas.length}</Badge>
                    )}
                  </CardTitle>
                  <CardDescription>
                    从创意孵化中选择的元素将融入您的小说
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {selectedIdeas.length === 0 ? (
                    <div className="text-center py-8 text-gray-500">
                      <Lightbulb className="w-12 h-12 mx-auto mb-4 opacity-50" />
                      <p>还没有选择创意元素</p>
                      <p className="text-sm">切换到"创意孵化"标签页生成和选择创意</p>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      {selectedIdeas.map(ideaId => {
                        const idea = creativeIdeas.find(i => i.id === ideaId);
                        if (!idea) return null;
                        
                        return (
                          <div key={ideaId} className="p-3 bg-blue-50 rounded-lg border border-blue-200">
                            <div className="flex items-start justify-between">
                              <div className="flex-1">
                                <h4 className="font-medium text-blue-900">{idea.title}</h4>
                                <p className="text-sm text-blue-700 mt-1">{idea.description}</p>
                                <div className="flex gap-1 mt-2">
                                  {idea.tags.map(tag => (
                                    <Badge key={tag} variant="outline" className="text-xs">
                                      {tag}
                                    </Badge>
                                  ))}
                                </div>
                              </div>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => toggleIdeaSelection(ideaId)}
                                className="text-blue-600 hover:text-blue-800"
                              >
                                移除
                              </Button>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>

            {/* 错误提示 */}
            {error && (
              <Card className="bg-red-50 border-red-200">
                <CardContent className="pt-6">
                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0">
                      <div className="w-8 h-8 bg-red-100 rounded-full flex items-center justify-center">
                        <span className="text-red-600 text-lg">⚠️</span>
                      </div>
                    </div>
                    <div className="flex-1">
                      <h3 className="text-red-800 font-semibold mb-2">生成失败</h3>
                      <p className="text-red-700 text-sm leading-relaxed">{error}</p>
                      <div className="mt-4 flex gap-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => setError(null)}
                          className="text-red-700 border-red-300 hover:bg-red-100"
                        >
                          关闭
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setError(null);
                            setIsGenerating(false);
                            setProgress(null);
                            setTaskId(null);
                          }}
                          className="text-red-700 border-red-300 hover:bg-red-100"
                        >
                          重新开始
                        </Button>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* 创建按钮 */}
            <div className="flex justify-center">
              <Button
                onClick={handleCreateNovel}
                disabled={!novelConfig.title || !novelConfig.concept || isGenerating}
                size="lg"
                className="gap-2 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700"
              >
                {isGenerating ? (
                  <>
                    <RefreshCw className="w-5 h-5 animate-spin" />
                    生成中...
                  </>
                ) : (
                  <>
                    <Play className="w-5 h-5" />
                    开始创作小说
                  </>
                )}
              </Button>
            </div>

            {/* 生成进度 */}
            {isGenerating && progress && (
              <Card className="bg-blue-50 border-blue-200">
                <CardContent className="pt-6">
                  <div className="space-y-4">
                    <div className="text-center">
                      <h3 className="text-lg font-semibold text-blue-800 mb-2">
                        AI正在创作您的小说...
                      </h3>
                      <p className="text-blue-600">
                        {progress.stage === 'generating_structure' && '正在构建小说结构...'}
                        {progress.stage === 'generating_content' && `正在生成内容... (${progress.current_chapter}/${progress.total_chapters})`}
                        {progress.stage === 'completed' && '生成完成！即将跳转...'}
                        {progress.stage === 'failed' && (progress.result?.error || progress.message || '生成失败')}
                      </p>
                    </div>

                    {progress.percentage !== undefined && (
                      <div className="space-y-2">
                        <div className="flex justify-between text-sm text-blue-600">
                          <span>进度</span>
                          <span>{Math.round(progress.percentage)}%</span>
                        </div>
                        <div className="w-full bg-blue-200 rounded-full h-2">
                          <div
                            className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                            style={{ width: `${progress.percentage}%` }}
                          ></div>
                        </div>
                      </div>
                    )}

                    {startTime && (
                      <div className="text-center text-sm text-blue-600">
                        <Clock className="w-4 h-4 inline mr-1" />
                        已用时: {Math.floor((new Date().getTime() - startTime.getTime()) / 1000)}秒
                      </div>
                    )}

                    {/* 智能体监控按钮 */}
                    {novelId && (
                      <div className="text-center pt-4 border-t border-blue-200">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => window.location.href = `/?view=agent_monitor&novelId=${novelId}`}
                          className="gap-2 bg-white hover:bg-blue-50"
                        >
                          <Bot className="w-4 h-4" />
                          查看智能体监控
                        </Button>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* 创意孵化标签页 */}
          <TabsContent value="ideas" className="space-y-6">
            {/* 创意生成器 */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => generateIdeas('character')}>
                <CardContent className="pt-6 text-center">
                  <Users className="w-8 h-8 mx-auto mb-3 text-green-600" />
                  <h3 className="font-semibold mb-2">角色创意</h3>
                  <p className="text-sm text-gray-600">生成有趣的角色设定</p>
                </CardContent>
              </Card>
              
              <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => generateIdeas('plot')}>
                <CardContent className="pt-6 text-center">
                  <BookOpen className="w-8 h-8 mx-auto mb-3 text-blue-600" />
                  <h3 className="font-semibold mb-2">情节创意</h3>
                  <p className="text-sm text-gray-600">生成引人入胜的情节</p>
                </CardContent>
              </Card>
              
              <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => generateIdeas('setting')}>
                <CardContent className="pt-6 text-center">
                  <MapPin className="w-8 h-8 mx-auto mb-3 text-purple-600" />
                  <h3 className="font-semibold mb-2">设定创意</h3>
                  <p className="text-sm text-gray-600">生成独特的世界设定</p>
                </CardContent>
              </Card>
              
              <Card className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => generateIdeas('theme')}>
                <CardContent className="pt-6 text-center">
                  <Sparkles className="w-8 h-8 mx-auto mb-3 text-orange-600" />
                  <h3 className="font-semibold mb-2">主题创意</h3>
                  <p className="text-sm text-gray-600">生成深刻的主题思考</p>
                </CardContent>
              </Card>
            </div>

            {/* 自定义创意输入 */}
            <Card>
              <CardHeader>
                <CardTitle>自定义创意</CardTitle>
                <CardDescription>
                  输入您的想法，让AI帮您扩展和完善
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4">
                  <Input
                    value={ideaPrompt}
                    onChange={(e) => setIdeaPrompt(e.target.value)}
                    placeholder="输入您的创意想法..."
                    className="flex-1"
                    onKeyDown={(e) => e.key === 'Enter' && generateCustomIdea()}
                  />
                  <Button 
                    onClick={generateCustomIdea}
                    disabled={!ideaPrompt.trim() || isGenerating}
                    className="gap-2"
                  >
                    {isGenerating ? (
                      <RefreshCw className="w-4 h-4 animate-spin" />
                    ) : (
                      <Sparkles className="w-4 h-4" />
                    )}
                    生成
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* 创意列表 */}
            {creativeIdeas.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>创意库</CardTitle>
                  <CardDescription>
                    点击创意卡片来选择或取消选择，已选择的创意将用于小说创作
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {creativeIdeas.map(idea => (
                      <div
                        key={idea.id}
                        className={`p-4 rounded-lg border-2 cursor-pointer transition-all ${
                          selectedIdeas.includes(idea.id)
                            ? 'border-blue-500 bg-blue-50'
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                        onClick={() => toggleIdeaSelection(idea.id)}
                      >
                        <div className="flex items-start justify-between mb-2">
                          <h4 className="font-semibold">{idea.title}</h4>
                          <Badge variant={
                            idea.type === 'character' ? 'default' :
                            idea.type === 'plot' ? 'secondary' :
                            idea.type === 'setting' ? 'outline' : 'destructive'
                          }>
                            {idea.type === 'character' ? '角色' :
                             idea.type === 'plot' ? '情节' :
                             idea.type === 'setting' ? '设定' : '主题'}
                          </Badge>
                        </div>
                        <p className="text-sm text-gray-600 mb-3">{idea.description}</p>
                        <div className="flex gap-1">
                          {idea.tags.map(tag => (
                            <Badge key={tag} variant="outline" className="text-xs">
                              {tag}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </AppLayout>
  );
}
