'use client';

import React, { useState, useEffect, useCallback } from 'react';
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

  // 安全的时间计算函数
  const calculateElapsedTime = (start: Date | null): number => {
    if (!start) return 0;
    const currentTime = Date.now();
    const startTimeValue = start.getTime();
    const elapsedSeconds = Math.floor((currentTime - startTimeValue) / 1000);
    // 防止显示异常的时间（如负数或过大的数字）
    return elapsedSeconds >= 0 && elapsedSeconds < 86400 ? elapsedSeconds : 0;
  };

  // 组件挂载时确保状态清洁
  useEffect(() => {
    console.log('🔄 AutoNovelPage组件挂载，重置状态');
    resetGenerationState();
  }, []); // 空依赖数组，只在组件挂载时执行一次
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

  // 完成弹窗状态
  const [showCompletionModal, setShowCompletionModal] = useState(false);
  const [completionData, setCompletionData] = useState<{
    novelTitle: string;
    totalChapters: number;
    generationTime: number;
    novelId: number;
  } | null>(null);

  // WebSocket连接状态
  const [wsConnection, setWsConnection] = useState<WebSocket | null>(null);

  // 建立WebSocket连接
  const connectWebSocket = useCallback((taskId: string) => {
    console.log(`🔌 建立WebSocket连接，任务ID: ${taskId}`);

    // 关闭现有连接
    if (wsConnection) {
      wsConnection.close();
    }

    // 创建新的WebSocket连接
    const wsUrl = `ws://localhost:8000/api/v1/ws/progress/${taskId}`;
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log('✅ WebSocket连接已建立');
      setWsConnection(ws);
    };

    ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        console.log('📨 收到WebSocket消息:', message);

        if (message.type === 'progress' && message.data) {
          const progressData = message.data;
          setProgress(progressData);

          // 如果有novel_id且还没设置，立即设置以便显示智能体监控按钮
          if (progressData.novel_id && !novelId) {
            setNovelId(progressData.novel_id);
          }

          // 处理不同的生成阶段
          if (progressData.stage === 'completed') {
            setIsGenerating(false);
            setNovelId(progressData.novel_id);

            // 优先使用后端提供的准确时间，否则使用前端计算的时间
            const backendTime = progressData.total_elapsed_time || progressData.result?.total_time;
            const frontendTime = calculateElapsedTime(startTime);

            console.log('⏱️ WebSocket时间计算:', {
              frontendTime,
              backendTime,
              startTime: startTime?.getTime()
            }); // 调试日志

            const generationTime = backendTime ? Math.round(backendTime) : frontendTime;

            // 设置完成数据并显示弹窗
            setCompletionData({
              novelTitle: progressData.novel_title || progressData.result?.novel_title || novelConfig.title || '未命名小说',
              totalChapters: progressData.total_chapters || progressData.result?.total_chapters || novelConfig.target_chapters,
              generationTime: generationTime,
              novelId: progressData.novel_id
            });
            setShowCompletionModal(true);

            // 关闭WebSocket连接
            ws.close();
          } else if (progressData.stage === 'failed' || progressData.stage === 'error') {
            setIsGenerating(false);
            const errorMsg = progressData.result?.error || progressData.message || '生成失败，请重试';
            setError(errorMsg);

            // 关闭WebSocket连接
            ws.close();
          } else if (progressData.stage === 'stopped') {
            setIsGenerating(false);
            setError('生成已停止');
            console.log('任务已被停止');

            // 关闭WebSocket连接
            ws.close();
          }
        } else if (message.type === 'connection') {
          console.log('🔗 WebSocket连接确认:', message.message);
        } else if (message.type === 'heartbeat') {
          console.log('💓 收到心跳包');
        }
      } catch (error) {
        console.error('❌ 解析WebSocket消息失败:', error);
      }
    };

    ws.onerror = (error) => {
      console.error('❌ WebSocket连接错误:', error);
    };

    ws.onclose = (event) => {
      console.log('🔌 WebSocket连接已关闭:', event.code, event.reason);
      setWsConnection(null);
    };

    return ws;
  }, [wsConnection, startTime, novelConfig]);

  // 监控生成进度（保留作为WebSocket的备用方案，暂时禁用）
  useEffect(() => {
    // 现在使用WebSocket，暂时禁用HTTP轮询
    return;

    /* HTTP轮询备用代码（已禁用）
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
          const timeoutId = setTimeout(() => controller.abort(), 30000); // 减少到30秒，避免代理超时

          const response = await fetch(`/api/v1/auto-novel/progress/${taskId}`, {
            signal: controller.signal,
            headers: {
              'Cache-Control': 'no-cache',
              'Pragma': 'no-cache',
              'Connection': 'keep-alive'
            }
          });

          clearTimeout(timeoutId);

          if (!isMounted) return; // 再次检查组件状态

          if (response.ok) {
            const data = await response.json();
            setProgress(data);
            setError(null); // 清除之前的错误
            retryCount = 0; // 重置重试计数

            // 如果有novel_id且还没设置，立即设置以便显示智能体监控按钮
            if (data.novel_id && !novelId) {
              setNovelId(data.novel_id);
            }

            console.log('进度更新:', data); // 添加调试日志

            if (data.stage === 'completed') {
              setIsGenerating(false);
              setNovelId(data.novel_id);

              // 优先使用后端提供的准确时间，否则使用前端计算的时间
              const backendTime = data.total_elapsed_time || data.result?.total_time;
              const frontendTime = calculateElapsedTime(startTime);

              console.log('⏱️ HTTP轮询时间计算:', {
                frontendTime,
                backendTime,
                startTime: startTime?.getTime()
              }); // 调试日志

              const generationTime = backendTime ? Math.round(backendTime) : frontendTime;

              // 设置完成数据并显示弹窗
              setCompletionData({
                novelTitle: data.novel_title || novelConfig.title || '未命名小说',
                totalChapters: data.total_chapters || novelConfig.target_chapters,
                generationTime: generationTime,
                novelId: data.novel_id
              });
              setShowCompletionModal(true);
            } else if (data.stage === 'failed' || data.stage === 'error') {
              setIsGenerating(false);
              // 显示更具体的错误信息
              const errorMsg = data.result?.error || data.message || '生成失败，请重试';
              setError(errorMsg);
            } else if (data.stage === 'stopped') {
              setIsGenerating(false);
              setError('生成已停止');
              console.log('任务已被停止');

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

          // 如果是AbortError或连接错误，这在LLM生成过程中是正常的，不计入重试次数
          if (error instanceof Error && (
            error.name === 'AbortError' ||
            error.message.includes('socket hang up') ||
            error.message.includes('ECONNRESET') ||
            error.message.includes('Failed to fetch')
          )) {
            console.warn('进度查询连接中断，这在LLM生成过程中是正常的，将重试...');
            setTimeout(() => {
              if (isMounted) fetchProgress();
            }, 5000); // 增加到5秒后重试，给后端更多时间
            return;
          }

          // 只有非AbortError才增加重试计数
          retryCount++;

          if (retryCount >= maxRetries) {
            if (isMounted) {
              setIsGenerating(false);
              let errorMsg = '网络连接异常';
              if (error instanceof Error) {
                if (error.message.includes('Failed to fetch')) {
                  errorMsg = '网络连接失败，请检查网络状态';
                } else {
                  errorMsg = error.message;
                }
              }
              setError(`${errorMsg}，已重试${maxRetries}次`);
            }
          } else {
            // 重试前等待一段时间
            console.log(`进度获取失败，将重试 (${retryCount}/${maxRetries}):`, error);
            setTimeout(() => {
              if (isMounted) fetchProgress();
            }, 3000); // 增加重试间隔到3秒
          }
        }
      };

      // 立即执行一次，然后设置定时器
      fetchProgress();
      interval = setInterval(fetchProgress, 12000); // 改为12秒间隔，减少连接压力
    }

    return () => {
      isMounted = false; // 标记组件已卸载
      if (interval) clearInterval(interval);
    };
    */ // 结束HTTP轮询备用代码注释
  }, [isGenerating, taskId]);

  // 组件卸载时清理WebSocket连接
  useEffect(() => {
    return () => {
      if (wsConnection) {
        wsConnection.close();
      }
    };
  }, [wsConnection]);

  // 重置生成状态
  const resetGenerationState = () => {
    console.log('🔄 重置生成状态，清除startTime'); // 调试日志
    setIsGenerating(false);
    setProgress(null);
    setTaskId(null);
    setError(null);
    setStartTime(null);
    setNovelId(null);

    // 关闭WebSocket连接
    if (wsConnection) {
      wsConnection.close();
      setWsConnection(null);
    }
  };

  // 停止生成
  const stopGeneration = async () => {
    console.log('用户停止生成');

    if (taskId) {
      try {
        // 调用后端API停止任务
        const response = await fetch(`/api/v1/auto-novel/stop/${taskId}`, {
          method: 'POST'
        });

        if (response.ok) {
          console.log('任务停止成功');
        } else {
          console.warn('停止任务失败，但将重置前端状态');
        }
      } catch (error) {
        console.error('停止任务请求失败:', error);
      }
    }

    // 重置前端状态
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

  // 创建小说 - 使用一键成书API
  const handleCreateNovel = async () => {
    if (!novelConfig.title.trim() || !novelConfig.concept.trim()) {
      setError('请填写小说标题和概念');
      return;
    }

    console.log('开始一键成书...'); // 调试日志

    // 重置所有状态
    resetGenerationState();

    // 确保状态重置后再设置新的开始时间
    const newStartTime = new Date();
    console.log('⏰ 设置新的开始时间:', newStartTime.getTime()); // 调试日志
    setIsGenerating(true);
    setStartTime(newStartTime);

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

      // 创建AbortController用于超时控制
      const controller = new AbortController();
      const timeoutId = setTimeout(() => {
        controller.abort();
        console.log('请求超时，已取消');
      }, 30000); // 30秒超时，因为这是启动任务的请求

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
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (response.ok) {
        const data = await response.json();
        setTaskId(data.task_id);
        console.log('Auto novel generation started:', data);

        // 建立WebSocket连接监听进度
        connectWebSocket(data.task_id);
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

      // 处理不同类型的错误
      let errorMessage = '启动小说生成失败';

      if (error instanceof Error) {
        if (error.name === 'AbortError') {
          errorMessage = '请求超时，请检查网络连接后重试';
        } else if (error.message.includes('Failed to fetch')) {
          errorMessage = '网络连接失败，请检查网络状态';
        } else if (error.message.includes('NetworkError')) {
          errorMessage = '网络错误，请稍后重试';
        } else {
          errorMessage = `启动失败: ${error.message}`;
        }
      } else {
        errorMessage = `启动失败: ${String(error)}`;
      }

      setError(errorMessage);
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
              AI 一键成书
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
            <div className="flex justify-center gap-3">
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

              {isGenerating && (
                <Button
                  onClick={stopGeneration}
                  size="lg"
                  variant="outline"
                  className="gap-2 border-red-300 text-red-600 hover:bg-red-50"
                >
                  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <rect x="6" y="6" width="8" height="8" rx="1"/>
                  </svg>
                  停止生成
                </Button>
              )}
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
                        {!progress.stage && '正在初始化生成任务...'}
                      </p>
                      <p className="text-sm text-blue-500 mt-2">
                        💡 小说生成是一个复杂的过程，通常需要2-5分钟，请耐心等待...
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
                        已用时: {calculateElapsedTime(startTime)}秒
                      </div>
                    )}

                    {/* 智能体监控按钮 */}
                    {(novelId || progress?.novel_id) && (
                      <div className="text-center pt-4 border-t border-blue-200">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            const targetNovelId = novelId || progress?.novel_id;
                            window.location.href = `/?view=agent_monitor&novelId=${targetNovelId}`;
                          }}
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

      {/* 完成弹窗 */}
      {showCompletionModal && completionData && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-8 max-w-md w-full mx-4 shadow-2xl">
            <div className="text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>

              <h3 className="text-2xl font-bold text-gray-900 mb-2">🎉 小说生成完成！</h3>

              <div className="space-y-3 mb-6 text-left">
                <div className="flex justify-between">
                  <span className="text-gray-600">小说名称：</span>
                  <span className="font-medium">{completionData.novelTitle}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">生成章数：</span>
                  <span className="font-medium">{completionData.totalChapters} 章</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">耗时：</span>
                  <span className="font-medium">
                    {Math.floor(completionData.generationTime / 60)}分{completionData.generationTime % 60}秒
                  </span>
                </div>
              </div>

              <div className="space-y-3">
                <Button
                  onClick={() => {
                    window.location.href = `/?view=workbench&novelId=${completionData.novelId}`;
                  }}
                  className="w-full bg-blue-600 hover:bg-blue-700"
                >
                  进入工作台
                </Button>

                <div className="flex gap-2">
                  <Button
                    onClick={() => setShowCompletionModal(false)}
                    variant="outline"
                    className="flex-1"
                  >
                    留在当前页面
                  </Button>

                  <Button
                    onClick={async () => {
                      try {
                        const response = await fetch(`/api/v1/novels/${completionData.novelId}/export/txt`);
                        if (response.ok) {
                          const blob = await response.blob();
                          const url = window.URL.createObjectURL(blob);
                          const a = document.createElement('a');
                          a.href = url;
                          a.download = `${completionData.novelTitle}.txt`;
                          document.body.appendChild(a);
                          a.click();
                          window.URL.revokeObjectURL(url);
                          document.body.removeChild(a);
                        } else {
                          alert('导出失败，请稍后重试');
                        }
                      } catch (error) {
                        console.error('Export error:', error);
                        alert('导出失败，请稍后重试');
                      }
                    }}
                    variant="outline"
                    className="flex-1"
                  >
                    导出TXT
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </AppLayout>
  );
}
