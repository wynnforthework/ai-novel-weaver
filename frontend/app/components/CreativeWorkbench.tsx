import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import AutoGenerationModal, { AutoGenerationConfig } from './AutoGenerationModal';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Separator } from '@/components/ui/separator';
import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';
import {
  ChevronLeft,
  ChevronRight,
  Bot,
  BarChart3,
  BookOpen,
  Activity
} from 'lucide-react';


// Import existing components that we'll integrate
import NovelTabs from './NovelTabs';
import VisualizationView from './VisualizationView';

// Import new workbench components
import IdeaIncubator from './workbench/IdeaIncubator';
import NovelDesignCenter from './workbench/NovelDesignCenter';
import ChapterManager from './workbench/ChapterManager';
import ContentEditor from './workbench/ContentEditor';

import PreviewReader from './workbench/PreviewReader';
import ExportManager from './workbench/ExportManager';

// 添加导入
import KeyboardShortcuts, { ShortcutHelp } from './workbench/KeyboardShortcuts';
import EnhancedContextMenu from './workbench/EnhancedContextMenu';

// Types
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
    arcId?: number;
    volumeId?: number;
    word_count?: number;
    status?: string;
}

interface CreativeWorkbenchProps {
    novel: Novel;
    onNovelUpdate: () => void;
}

// 创作阶段枚举
enum CreativeStage {
    IDEA_INCUBATION = 'idea_incubation',
    NOVEL_DESIGN = 'novel_design',
    CHAPTER_MANAGEMENT = 'chapter_management',
    CONTENT_CREATION = 'content_creation',
    PREVIEW_READING = 'preview_reading'
}

export default function CreativeWorkbench({ novel, onNovelUpdate }: CreativeWorkbenchProps) {
    console.log('CreativeWorkbench rendered with novel:', novel.id, novel.title);
    const router = useRouter();
    const [currentStage, setCurrentStage] = useState<CreativeStage>(CreativeStage.CONTENT_CREATION);
    const [leftPanelCollapsed, setLeftPanelCollapsed] = useState(false);
    const [rightPanelCollapsed, setRightPanelCollapsed] = useState(false);
    const [selectedChapterId, setSelectedChapterId] = useState<number | null>(null);
    const [selectedChapter, setSelectedChapter] = useState<Chapter | null>(null);

    // AI助手状态
    const [aiChatOpen, setAiChatOpen] = useState(false);
    const [aiMessages, setAiMessages] = useState<Array<{ role: string, content: string }>>([]);
    const [aiInput, setAiInput] = useState('');
    const [isAiThinking, setIsAiThinking] = useState(false);

    // 自动生成相关状态
    const [isAutoGenerationModalOpen, setIsAutoGenerationModalOpen] = useState(false);
    const [isAutoGenerating, setIsAutoGenerating] = useState(false);

    // 章节创建状态
    const [isCreatingChapter, setIsCreatingChapter] = useState(false);

    // 获取所有章节的扁平化列表
    const allChapters = novel.volumes.flatMap(volume =>
        volume.arcs.flatMap(arc =>
            arc.chapters.map(chapter => ({
                ...chapter,
                arcId: arc.id,
                volumeId: volume.id
            }))
        )
    );
    console.log('All chapters for novel', novel.id, ':', allChapters.length);
    // 创作阶段配置
    const stageConfig = {
        [CreativeStage.IDEA_INCUBATION]: {
            title: '创意孵化',
            icon: '💡',
            description: '从想法到故事框架'
        },
        [CreativeStage.NOVEL_DESIGN]: {
            title: '小说设计',
            icon: '📋',
            description: '世界观、角色、大纲设计'
        },
        [CreativeStage.CHAPTER_MANAGEMENT]: {
            title: '章节管理',
            icon: '📚',
            description: '章节结构与进度管理'
        },
        [CreativeStage.CONTENT_CREATION]: {
            title: '内容创作',
            icon: '✍️',
            description: '章节内容编写与优化'
        },
        [CreativeStage.PREVIEW_READING]: {
            title: '作品预览',
            icon: '👁️',
            description: '阅读预览与最终检查'
        }
    };

    // 获取章节的实际编号（基于顺序而不是ID）
    const getChapterNumber = (chapterId: number) => {
        // 按照章节在小说中的实际顺序排序，然后找到索引
        const sortedChapters = [...allChapters].sort((a, b) => {
            // 首先按卷排序，然后按弧线排序，最后按章节ID排序
            if (a.volumeId !== b.volumeId) {
                return a.volumeId - b.volumeId;
            }
            if (a.arcId !== b.arcId) {
                return a.arcId - b.arcId;
            }
            return a.id - b.id;
        });

        const index = sortedChapters.findIndex(c => c.id === chapterId);
        return index + 1;
    };

    // 处理章节选择
    const handleChapterSelect = (chapterId: number) => {
        const chapter = allChapters.find(c => c.id === chapterId);
        setSelectedChapterId(chapterId);
        setSelectedChapter(chapter || null);
        setCurrentStage(CreativeStage.CONTENT_CREATION);
    };

    // 处理章节更新
    const handleChapterUpdate = (updatedChapter: Chapter) => {
        setSelectedChapter(updatedChapter);
        onNovelUpdate();
    };

    // 处理创建章节
    const handleChapterCreate = async (arcId: number) => {
        if (isCreatingChapter) {
            console.log('章节创建中，请稍候...');
            return;
        }

        setIsCreatingChapter(true);
        try {
            console.log(`开始创建章节，弧线ID: ${arcId}`);

            const response = await fetch(`/api/v1/chapters/arcs/${arcId}/chapters`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    word_count_min: novel.config?.word_count_min || 1000,
                    word_count_max: novel.config?.word_count_max || 3000
                }),
            });

            if (!response.ok) {
                const errorText = await response.text();
                console.error('创建章节失败:', errorText);

                // 提供更详细的错误信息
                let errorMessage = '创建章节失败';
                if (response.status === 401) {
                    errorMessage = 'API认证失败，请检查API密钥配置';
                } else if (response.status === 500) {
                    errorMessage = '服务器内部错误，请稍后重试';
                } else {
                    errorMessage = `创建失败 (${response.status}): ${errorText}`;
                }

                throw new Error(errorMessage);
            }

            const newChapter = await response.json();
            console.log('成功创建章节:', newChapter);
            onNovelUpdate();

            // 可选：自动选择新创建的章节
            if (newChapter.id) {
                setSelectedChapterId(newChapter.id);
                setCurrentStage(CreativeStage.CONTENT_CREATION);
            }

        } catch (error) {
            console.error('Error creating chapter:', error);
            const errorMessage = error instanceof Error ? error.message : '创建章节失败，请重试';
            alert(errorMessage);
        } finally {
            setIsCreatingChapter(false);
        }
    };

    // 处理创意扩展结果
    const handleIdeaExpanded = (expandedIdea: any) => {
        // 切换到小说设计阶段，并应用扩展的创意
        setCurrentStage(CreativeStage.NOVEL_DESIGN);
        // 这里可以将扩展的创意数据传递给小说设计组件
    };



    // AI助手对话
    const handleAiChat = async () => {
        if (!aiInput.trim()) return;

        const userMessage = { role: 'user', content: aiInput };
        setAiMessages(prev => [...prev, userMessage]);
        setAiInput('');
        setIsAiThinking(true);

        try {
            const response = await fetch('/api/v1/ai/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    messages: [...aiMessages, userMessage],
                    context: {
                        novel_id: novel.id,
                        current_stage: currentStage,
                        selected_chapter: selectedChapterId
                    }
                }),
            });

            if (!response.ok) {
                throw new Error('AI chat failed');
            }

            const result = await response.json();
            setAiMessages(prev => [...prev, { role: 'assistant', content: result.content }]);
        } catch (error) {
            console.error('AI chat error:', error);
            setAiMessages(prev => [...prev, { role: 'assistant', content: '抱歉，我现在无法回应。请稍后再试。' }]);
        } finally {
            setIsAiThinking(false);
        }
    };

    // 计算创作进度
    const calculateProgress = () => {
        const totalChapters = allChapters.length;
        const completedChapters = allChapters.filter(c => c.content && c.content.trim()).length;
        return totalChapters > 0 ? (completedChapters / totalChapters) * 100 : 0;
    };
    // 在现有状态后添加
    const [showExportModal, setShowExportModal] = useState(false);
    const [showShortcutHelp, setShowShortcutHelp] = useState(false);
    const [contextMenu, setContextMenu] = useState<{
        x: number;
        y: number;
        items: any[];
        visible: boolean;
    }>({
        x: 0,
        y: 0,
        items: [],
        visible: false
    });

    // 在return语句前添加快捷键处理函数

    const handleNewChapter = () => {
        if (novel.volumes.length > 0 && novel.volumes[0].arcs.length > 0) {
            handleChapterCreate(novel.volumes[0].arcs[0].id);
        }
    };

    const handleToggleAI = () => {
        setAiChatOpen(!aiChatOpen);
    };



    const handleVisualization = () => {
        // 打开独立的可视化页面
        const url = `/?view=visualization&novelId=${novel.id}`;
        window.open(url, '_blank');
    };

    const handleTogglePreview = () => {
        setCurrentStage(CreativeStage.PREVIEW_READING);
    };

    const handleExport = () => {
        setShowExportModal(true);
    };

    const handleSearch = () => {
        // 实现搜索功能
        console.log('Search...');
    };

    // 自动生成功能（章节级别）
    const startAutoGeneration = async (config: AutoGenerationConfig) => {
        console.log('开始自动生成章节，配置:', config);

        let generatedCount = 0;
        const maxCount = config.mode === 'count' ? (config.targetCount || 5) : 999;
        let shouldContinue = true;

        while (generatedCount < maxCount && shouldContinue) {
            try {
                console.log(`正在生成第 ${generatedCount + 1} 章，目标: ${maxCount} 章`);

                // 获取最后一个arc的ID用于创建新章节
                const lastVolume = novel.volumes[novel.volumes.length - 1];
                const lastArc = lastVolume?.arcs[lastVolume.arcs.length - 1];

                if (!lastArc) {
                    console.error('没有找到可用的故事线');
                    alert('没有找到可用的故事线，请先创建小说结构');
                    break;
                }

                console.log(`使用故事线 ID: ${lastArc.id} 创建章节`);

                // 创建章节大纲
                const outlineResponse = await fetch(`/api/v1/chapters/arcs/${lastArc.id}/chapters/outline`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        word_count_min: novel.config?.word_count_min || 1000,
                        word_count_max: novel.config?.word_count_max || 3000
                    }),
                });

                if (!outlineResponse.ok) {
                    const errorText = await outlineResponse.text();
                    console.error('创建章节大纲失败:', errorText);
                    throw new Error(`创建章节大纲失败: ${outlineResponse.status} ${errorText}`);
                }

                const newChapter = await outlineResponse.json();
                console.log('创建了新章节大纲:', newChapter.id, newChapter.title);

                // 如果配置了自动创建内容，则创建正文
                if (config.autoCreateContent) {
                    console.log(`为章节 ${newChapter.id} 创建正文内容`);
                    const contentResponse = await fetch(`/api/v1/chapters/${newChapter.id}/content`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            word_count_min: novel.config?.word_count_min || 1000,
                            word_count_max: novel.config?.word_count_max || 3000
                        }),
                    });

                    if (!contentResponse.ok) {
                        const errorText = await contentResponse.text();
                        console.warn('创建章节内容失败:', errorText);
                    } else {
                        console.log('创建了章节内容');
                    }
                }

                generatedCount++;
                console.log(`已生成 ${generatedCount} 章，目标 ${maxCount} 章`);

                // 更新小说数据
                onNovelUpdate();

                // 延迟后继续下一章
                if (generatedCount < maxCount) {
                    console.log(`等待 ${config.delayBetweenChapters}ms 后继续...`);
                    await new Promise(resolve => setTimeout(resolve, config.delayBetweenChapters));
                }

            } catch (error) {
                console.error('自动生成过程中出错:', error);
                alert(`自动生成失败: ${error}`);
                shouldContinue = false;
                break;
            }
        }

        setIsAutoGenerating(false);
        console.log(`自动生成完成，共生成 ${generatedCount} 章`);

        if (generatedCount > 0) {
            alert(`自动生成完成！成功生成了 ${generatedCount} 章`);
        }
    };

    return (
        <div className="h-full flex flex-col bg-background">
            {/* 顶部工具栏 */}
            <div className="h-14 bg-card border-b flex items-center justify-between px-6 shadow-sm">
                <div className="flex items-center gap-4">
                    <div className="flex items-center gap-2">
                        <Progress value={calculateProgress()} className="h-2 w-24" />
                        <span className="text-xs text-muted-foreground font-medium">
                            {Math.round(calculateProgress())}%
                        </span>
                    </div>
                    <Badge variant="outline" className="text-xs">
                        {allChapters.length} 章节
                    </Badge>
                </div>

                <div className="flex items-center gap-2">
                    <Button
                        variant="outline"
                        size="sm"
                        onClick={() => setIsAutoGenerationModalOpen(true)}
                        className="gap-2"
                        title="为当前小说生成新章节"
                    >
                        <Bot className="w-4 h-4" />
                        <span className="hidden sm:inline">自动生成</span>
                    </Button>

                    <Button
                        variant="outline"
                        size="sm"
                        onClick={() => window.location.href = `/?view=agent_monitor&novelId=${novel.id}`}
                        className="gap-2"
                        title="查看智能体监控页面"
                    >
                        <Activity className="w-4 h-4" />
                        <span className="hidden sm:inline">智能体监控</span>
                    </Button>

                    <Button
                        variant="outline"
                        size="sm"
                        onClick={handleVisualization}
                        className="gap-2"
                        title="查看小说可视化图表"
                    >
                        <BarChart3 className="w-4 h-4" />
                        <span className="hidden sm:inline">可视化</span>
                    </Button>

                </div>
            </div>

            {/* 主要内容区域 - 三栏布局 */}
            <div className="flex-1 flex overflow-hidden">

                {/* 左侧栏 - 创作导航与作品管理 */}
                <div className={cn(
                    "bg-card border-r transition-all duration-300 flex flex-col",
                    leftPanelCollapsed ? 'w-12' : 'w-80'
                )}>
                    {/* 折叠按钮 */}
                    <div className="h-12 border-b flex items-center justify-between px-4">
                        {!leftPanelCollapsed && (
                            <span className="font-medium text-foreground">创作导航</span>
                        )}
                        <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => setLeftPanelCollapsed(!leftPanelCollapsed)}
                            className="h-8 w-8 p-0"
                        >
                            {leftPanelCollapsed ? (
                                <ChevronRight className="w-4 h-4" />
                            ) : (
                                <ChevronLeft className="w-4 h-4" />
                            )}
                        </Button>
                    </div>

                    {!leftPanelCollapsed && (
                        <div className="flex flex-col h-full">
                            {/* 当前作品信息区 */}
                            <Card className="m-4 mb-2">
                                <CardContent className="pt-4">
                                    <div className="flex items-center gap-3">
                                        <div className="w-12 h-16 bg-gradient-to-br from-primary to-purple-500 rounded flex items-center justify-center text-primary-foreground text-xl">
                                            <BookOpen className="w-6 h-6" />
                                        </div>
                                        <div className="flex-1 min-w-0">
                                            <h3 className="font-medium text-foreground truncate">{novel.title}</h3>
                                            <p className="text-xs text-muted-foreground mt-1">
                                                {allChapters.length} 章节 • {allChapters.filter(c => c.content).length} 已完成
                                            </p>
                                            <Progress value={calculateProgress()} className="h-1.5 mt-2" />
                                        </div>
                                    </div>
                                </CardContent>
                            </Card>

                            {/* 创作流程导航 */}
                            <ScrollArea className="flex-1">
                                <div className="p-4 space-y-4">
                                    <div>
                                        <h4 className="text-xs font-medium text-muted-foreground uppercase tracking-wide mb-3">
                                            创作流程
                                        </h4>
                                        <div className="space-y-2">
                                            {Object.entries(stageConfig).map(([stage, config]) => (
                                                <Button
                                                    key={stage}
                                                    variant={currentStage === stage ? "default" : "ghost"}
                                                    onClick={() => setCurrentStage(stage as CreativeStage)}
                                                    className="w-full justify-start gap-3 h-auto p-3"
                                                >
                                                    <span className="text-lg">{config.icon}</span>
                                                    <div className="flex-1 text-left">
                                                        <div className="font-medium">{config.title}</div>
                                                        <div className="text-xs opacity-70 mt-1">{config.description}</div>
                                                    </div>
                                                </Button>
                                            ))}
                                        </div>
                                    </div>

                                    <Separator />

                                    {/* 最近编辑章节 */}
                                    <div>
                                        <h4 className="text-xs font-medium text-muted-foreground uppercase tracking-wide mb-3">
                                            最近编辑
                                        </h4>
                                        <div className="space-y-1">
                                            {allChapters.slice(-5).reverse().map((chapter) => (
                                                <Button
                                                    key={chapter.id}
                                                    variant={selectedChapterId === chapter.id ? "secondary" : "ghost"}
                                                    onClick={() => handleChapterSelect(chapter.id)}
                                                    className="w-full justify-start h-auto p-2"
                                                >
                                                    <div className="flex-1 text-left">
                                                        <div className="text-sm font-medium truncate">
                                                            第{getChapterNumber(chapter.id)}章 {chapter.title || '未命名'}
                                                        </div>
                                                        <div className="text-xs text-muted-foreground">
                                                            {chapter.content ? (
                                                                <Badge variant="default" className="text-xs h-4">已完成</Badge>
                                                            ) : chapter.summary ? (
                                                                <Badge variant="secondary" className="text-xs h-4">仅章纲</Badge>
                                                            ) : (
                                                                <Badge variant="outline" className="text-xs h-4">待编写</Badge>
                                                            )}
                                                        </div>
                                                    </div>
                                                </Button>
                                            ))}
                                        </div>
                                    </div>
                                </div>
                            </ScrollArea>
                        </div>
                    )}
                </div>

                {/* 中央区域 - 主要工作区 */}
                <div className="flex-1 flex flex-col bg-white">
                    {/* 工作区标题栏 */}
                    <div className="h-12 border-b border-gray-200 flex items-center justify-between px-6">
                        <div className="flex items-center space-x-3">
                            <span className="text-2xl">{stageConfig[currentStage].icon}</span>
                            <div>
                                <h2 className="font-semibold text-gray-800">
                                    {currentStage === CreativeStage.CONTENT_CREATION && selectedChapter
                                        ? `内容创作 - ${selectedChapter.title}`
                                        : stageConfig[currentStage].title
                                    }
                                </h2>
                                <p className="text-xs text-gray-500">
                                    {currentStage === CreativeStage.CONTENT_CREATION && selectedChapter
                                        ? `正在编辑第${getChapterNumber(selectedChapter.id)}章`
                                        : stageConfig[currentStage].description
                                    }
                                </p>
                            </div>
                        </div>
                        <div className="flex items-center space-x-2">
                            <button
                                onClick={() => setAiChatOpen(!aiChatOpen)}
                                className={`px-3 py-1 text-sm rounded transition-colors ${aiChatOpen
                                        ? 'bg-purple-600 text-white'
                                        : 'bg-purple-100 text-purple-700 hover:bg-purple-200'
                                    }`}
                            >
                                🤖 AI助手
                            </button>
                        </div>
                    </div>

                    {/* 动态内容区域 */}
                    <div className="flex-1 overflow-hidden">
                        {currentStage === CreativeStage.IDEA_INCUBATION && (
                            <div className="h-full overflow-y-auto p-6">
                                <IdeaIncubator
                                    novelId={novel.id}
                                    onIdeaExpanded={handleIdeaExpanded}
                                />
                            </div>
                        )}

                        {currentStage === CreativeStage.NOVEL_DESIGN && (
                            <div className="h-full overflow-y-auto p-6">
                                <NovelDesignCenter
                                    novel={novel}
                                    onNovelUpdate={onNovelUpdate}
                                />
                            </div>
                        )}

                        {currentStage === CreativeStage.CHAPTER_MANAGEMENT && (
                            <div className="h-full overflow-y-auto p-6">
                                <ChapterManager
                                    chapters={allChapters}
                                    onChapterSelect={handleChapterSelect}
                                    onChapterCreate={handleChapterCreate}
                                    onChapterUpdate={onNovelUpdate}
                                />
                            </div>
                        )}

                        {currentStage === CreativeStage.CONTENT_CREATION && (
                            <ContentEditor
                                chapter={selectedChapter}
                                chapters={allChapters}
                                onChapterUpdate={handleChapterUpdate}
                                onChapterSelect={handleChapterSelect}
                                onChapterCreate={handleChapterCreate}
                                isCreatingChapter={isCreatingChapter}
                                onClose={() => {
                                    setSelectedChapter(null);
                                    setSelectedChapterId(null);
                                }}
                            />
                        )}

                        {currentStage === CreativeStage.PREVIEW_READING && (
                            <PreviewReader
                                novel={novel}
                                onChapterSelect={handleChapterSelect}
                                onExport={() => setShowExportModal(true)}
                            />
                        )}



                    </div>
                </div>

                {/* 右侧栏 - AI助手 */}
                {aiChatOpen && (
                    <div className={`bg-white border-l border-gray-200 transition-all duration-300 w-80 flex flex-col`}>
                        {/* AI助手标题栏 */}
                        <div className="h-12 border-b border-gray-200 flex items-center justify-between px-4 flex-shrink-0">
                            <div className="flex items-center space-x-2">
                                <span className="text-lg">🤖</span>
                                <span className="font-medium text-gray-700">AI助手</span>
                            </div>
                            <button
                                onClick={() => setAiChatOpen(false)}
                                className="p-1 hover:bg-gray-100 rounded text-gray-500 hover:text-gray-700"
                            >
                                ✕
                            </button>
                        </div>

                        {/* AI助手聊天区域 */}
                        <div className="flex flex-col flex-1 min-h-0">
                            {/* 聊天消息区域 */}
                            <div className="flex-1 overflow-y-auto p-4 space-y-4 min-h-0">
                                {aiMessages.length === 0 ? (
                                    <div className="text-center text-gray-500 py-8">
                                        <div className="text-4xl mb-4">🤖</div>
                                        <h3 className="text-lg font-semibold mb-2">AI创作助手</h3>
                                        <p className="text-sm">
                                            我是您的AI创作助手，可以帮助您：
                                        </p>
                                        <ul className="text-sm mt-2 space-y-1">
                                            <li>• 扩展创意和故事框架</li>
                                            <li>• 优化章节内容和情节</li>
                                            <li>• 提供写作建议和灵感</li>
                                            <li>• 回答创作相关问题</li>
                                        </ul>
                                        <p className="text-sm mt-4 text-gray-400">
                                            请在下方输入您的问题或需求
                                        </p>
                                    </div>
                                ) : (
                                    aiMessages.map((message, index) => (
                                        <div
                                            key={index}
                                            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                                        >
                                            <div
                                                className={`max-w-xs px-3 py-2 rounded-lg ${
                                                    message.role === 'user'
                                                        ? 'bg-blue-600 text-white'
                                                        : 'bg-gray-100 text-gray-800'
                                                }`}
                                            >
                                                <p className="text-sm">{message.content}</p>
                                            </div>
                                        </div>
                                    ))
                                )}
                                {isAiThinking && (
                                    <div className="flex justify-start">
                                        <div className="bg-gray-100 text-gray-800 max-w-xs px-3 py-2 rounded-lg">
                                            <div className="flex items-center space-x-2">
                                                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-gray-600"></div>
                                                <span className="text-sm">AI正在思考...</span>
                                            </div>
                                        </div>
                                    </div>
                                )}
                            </div>

                            {/* 输入区域 */}
                            <div className="border-t border-gray-200 p-4 flex-shrink-0">
                                <div className="flex space-x-2">
                                    <input
                                        type="text"
                                        value={aiInput}
                                        onChange={(e) => setAiInput(e.target.value)}
                                        onKeyDown={(e) => e.key === 'Enter' && handleAiChat()}
                                        placeholder="输入您的问题或需求..."
                                        className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                                        disabled={isAiThinking}
                                    />
                                    <button
                                        onClick={handleAiChat}
                                        disabled={!aiInput.trim() || isAiThinking}
                                        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
                                    >
                                        发送
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            {/* 自动生成模态框 */}
            {isAutoGenerationModalOpen && (
                <AutoGenerationModal
                    isOpen={isAutoGenerationModalOpen}
                    onClose={() => setIsAutoGenerationModalOpen(false)}
                    onStart={async (config) => {
                        setIsAutoGenerating(true);
                        setIsAutoGenerationModalOpen(false);
                        
                        try {
                            // 开始自动生成流程
                            await startAutoGeneration(config);
                        } catch (error) {
                            console.error('自动生成失败:', error);
                            alert('自动生成失败，请重试');
                            setIsAutoGenerating(false);
                        }
                    }}
                    isRunning={isAutoGenerating}
                />
            )}


            {/* 导出模态框 */}
            {showExportModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
                        <div className="p-4 border-b border-gray-200 flex items-center justify-between">
                            <h3 className="text-lg font-semibold">导出作品</h3>
                            <button
                                onClick={() => setShowExportModal(false)}
                                className="text-gray-500 hover:text-gray-700"
                            >
                                ✕
                            </button>
                        </div>
                        <ExportManager novel={novel} />
                    </div>
                </div>
            )}

            {/* 快捷键系统 */}
            <KeyboardShortcuts
                onSave={() => console.log('Save shortcut pressed')}
                onNewChapter={handleNewChapter}
                onToggleAI={handleToggleAI}
                onTogglePreview={handleTogglePreview}
                onExport={handleExport}
                onSearch={handleSearch}
            />

            {/* 快捷键帮助 */}
            <ShortcutHelp
                isOpen={showShortcutHelp}
                onClose={() => setShowShortcutHelp(false)}
            />

            {/* 增强上下文菜单 */}
            <EnhancedContextMenu
                x={contextMenu.x}
                y={contextMenu.y}
                items={contextMenu.items}
                visible={contextMenu.visible}
                onClose={() => setContextMenu(prev => ({ ...prev, visible: false }))}
            />

        </div>
    );
}
