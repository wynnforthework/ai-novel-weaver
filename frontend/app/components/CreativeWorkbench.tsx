import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import AutoGenerationModal, { AutoGenerationConfig } from './AutoGenerationModal';
import PipelineStatus from './PipelineStatus';
import ContextMenu, { useContextMenu } from './ContextMenu';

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
import SmartSuggestions from './workbench/SmartSuggestions';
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
        try {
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
                throw new Error(`Failed to create chapter: ${response.status} ${errorText}`);
            }

            const newChapter = await response.json();
            console.log('成功创建章节:', newChapter);
            onNovelUpdate();
        } catch (error) {
            console.error('Error creating chapter:', error);
            alert('创建章节失败，请重试');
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
    const handleSave = async () => {
        // 实现保存逻辑
        console.log('Saving...');
    };

    const handleNewChapter = () => {
        if (novel.volumes.length > 0 && novel.volumes[0].arcs.length > 0) {
            handleChapterCreate(novel.volumes[0].arcs[0].id);
        }
    };

    const handleToggleAI = () => {
        setAiChatOpen(!aiChatOpen);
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

    // 自动生成功能
    const startAutoGeneration = async (config: AutoGenerationConfig) => {
        console.log('开始自动生成，配置:', config);
        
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
        <div className="h-full flex flex-col bg-gray-50">
            {/* 顶部工具栏 */}
            <div className="h-14 bg-white border-b border-gray-200 flex items-center justify-between px-4 shadow-sm">
                <div className="flex items-center space-x-4">
                    <h1 className="text-xl font-bold text-gray-800">{novel.title}</h1>
                    <span className="text-sm text-gray-500">创作工作台</span>
                    <div className="flex items-center space-x-2">
                        <div className="w-20 bg-gray-200 rounded-full h-2">
                            <div
                                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                                style={{ width: `${calculateProgress()}%` }}
                            ></div>
                        </div>
                        <span className="text-xs text-gray-500">{Math.round(calculateProgress())}%</span>
                    </div>
                </div>
                <div className="flex items-center space-x-2">
                    <button
                        onClick={() => setIsAutoGenerationModalOpen(true)}
                        className="px-3 py-1 text-sm bg-purple-600 text-white rounded hover:bg-purple-700"
                        title="为当前小说生成新章节"
                    >
                        🤖 自动生成
                    </button>
                    <button className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700">
                        💾 保存
                    </button>
                    <button className="px-3 py-1 text-sm bg-gray-600 text-white rounded hover:bg-gray-700">
                        ⚙️ 设置
                    </button>
                </div>
            </div>

            {/* 主要内容区域 - 三栏布局 */}
            <div className="flex-1 flex overflow-hidden">

                {/* 左侧栏 - 创作导航与作品管理 */}
                <div className={`bg-white border-r border-gray-200 transition-all duration-300 ${leftPanelCollapsed ? 'w-12' : 'w-80'
                    }`}>
                    {/* 折叠按钮 */}
                    <div className="h-12 border-b border-gray-200 flex items-center justify-between px-4">
                        {!leftPanelCollapsed && <span className="font-medium text-gray-700">创作导航</span>}
                        <button
                            onClick={() => setLeftPanelCollapsed(!leftPanelCollapsed)}
                            className="p-1 hover:bg-gray-100 rounded"
                        >
                            {leftPanelCollapsed ? '→' : '←'}
                        </button>
                    </div>

                    {!leftPanelCollapsed && (
                        <div className="flex flex-col h-full">
                            {/* 当前作品信息区 */}
                            <div className="p-4 border-b border-gray-100">
                                <div className="flex items-center space-x-3">
                                    <div className="w-12 h-16 bg-gradient-to-br from-blue-400 to-purple-500 rounded flex items-center justify-center text-white text-xl">
                                        📖
                                    </div>
                                    <div className="flex-1">
                                        <h3 className="font-medium text-gray-800 truncate">{novel.title}</h3>
                                        <p className="text-xs text-gray-500 mt-1">
                                            {allChapters.length} 章节 • {allChapters.filter(c => c.content).length} 已完成
                                        </p>
                                        <div className="w-full bg-gray-200 rounded-full h-1.5 mt-2">
                                            <div
                                                className="bg-blue-600 h-1.5 rounded-full transition-all duration-300"
                                                style={{ width: `${calculateProgress()}%` }}
                                            ></div>
                                        </div>
                                    </div>
                                </div>
                            </div>

                            {/* 创作流程导航 */}
                            <div className="flex-1 overflow-y-auto">
                                <div className="p-2">
                                    <h4 className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-3">
                                        创作流程
                                    </h4>
                                    {Object.entries(stageConfig).map(([stage, config]) => (
                                        <button
                                            key={stage}
                                            onClick={() => setCurrentStage(stage as CreativeStage)}
                                            className={`w-full text-left p-3 rounded-lg mb-2 transition-colors ${currentStage === stage
                                                    ? 'bg-blue-50 border border-blue-200 text-blue-700'
                                                    : 'hover:bg-gray-50 text-gray-700'
                                                }`}
                                        >
                                            <div className="flex items-center space-x-3">
                                                <span className="text-lg">{config.icon}</span>
                                                <div className="flex-1">
                                                    <div className="font-medium">{config.title}</div>
                                                    <div className="text-xs text-gray-500 mt-1">{config.description}</div>
                                                </div>
                                            </div>
                                        </button>
                                    ))}
                                </div>

                                {/* 最近编辑章节 */}
                                <div className="p-2 border-t border-gray-100">
                                    <h4 className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-3">
                                        最近编辑
                                    </h4>
                                    {allChapters.slice(-5).reverse().map((chapter) => (
                                        <button
                                            key={chapter.id}
                                            onClick={() => handleChapterSelect(chapter.id)}
                                            className={`w-full text-left p-2 rounded hover:bg-gray-50 mb-1 ${selectedChapterId === chapter.id ? 'bg-blue-50 border border-blue-200' : ''
                                                }`}
                                        >
                                            <div className="text-sm font-medium text-gray-800 truncate">
                                                第{chapter.id}章 {chapter.title || '未命名'}
                                            </div>
                                            <div className="text-xs text-gray-500">
                                                {chapter.content ? '已完成' : chapter.summary ? '仅章纲' : '待编写'}
                                            </div>
                                        </button>
                                    ))}
                                </div>
                            </div>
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
                                <h2 className="font-semibold text-gray-800">{stageConfig[currentStage].title}</h2>
                                <p className="text-xs text-gray-500">{stageConfig[currentStage].description}</p>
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
                                onChapterUpdate={handleChapterUpdate}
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

                {/* 右侧栏 - 辅助工具与AI助手 */}
                <div className={`bg-white border-l border-gray-200 transition-all duration-300 ${rightPanelCollapsed ? 'w-12' : 'w-80'
                    }`}>
                    {/* 折叠按钮 */}
                    <div className="h-12 border-b border-gray-200 flex items-center justify-between px-4">
                        <button
                            onClick={() => setRightPanelCollapsed(!rightPanelCollapsed)}
                            className="p-1 hover:bg-gray-100 rounded"
                        >
                            {rightPanelCollapsed ? '←' : '→'}
                        </button>
                        {!rightPanelCollapsed && <span className="font-medium text-gray-700">AI助手</span>}
                    </div>

                    {!rightPanelCollapsed && (
                        <div className="flex flex-col h-full">
                            {/* AI助手聊天面板 */}
                            {aiChatOpen && (
                                <div className="flex-1 flex flex-col border-b border-gray-200">
                                    <div className="flex-1 overflow-y-auto p-4 space-y-3">
                                        {aiMessages.length === 0 && (
                                            <div className="text-center text-gray-500 text-sm">
                                                <p>👋 你好！我是你的AI创作助手</p>
                                                <p className="mt-2">我可以帮助你：</p>
                                                <ul className="mt-2 text-xs space-y-1">
                                                    <li>• 扩展创意想法</li>
                                                    <li>• 完善角色设定</li>
                                                    <li>• 优化情节结构</li>
                                                    <li>• 修改文本内容</li>
                                                </ul>
                                            </div>
                                        )}

                                        {aiMessages.map((message, index) => (
                                            <div
                                                key={index}
                                                className={`p-3 rounded-lg ${message.role === 'user'
                                                        ? 'bg-blue-100 text-blue-800 ml-4'
                                                        : 'bg-gray-100 text-gray-800 mr-4'
                                                    }`}
                                            >
                                                <div className="text-sm whitespace-pre-wrap">
                                                    {message.content}
                                                </div>
                                            </div>
                                        ))}

                                        {isAiThinking && (
                                            <div className="bg-gray-100 text-gray-800 mr-4 p-3 rounded-lg">
                                                <div className="flex items-center space-x-2">
                                                    <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-gray-600"></div>
                                                    <span className="text-sm">AI正在思考...</span>
                                                </div>
                                            </div>
                                        )}
                                    </div>

                                    <div className="p-4 border-t border-gray-100">
                                        <div className="flex space-x-2">
                                            <input
                                                type="text"
                                                value={aiInput}
                                                onChange={(e) => setAiInput(e.target.value)}
                                                onKeyPress={(e) => e.key === 'Enter' && handleAiChat()}
                                                className="flex-1 px-3 py-2 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-blue-500"
                                                placeholder="输入你的问题..."
                                            />
                                            <button
                                                onClick={handleAiChat}
                                                disabled={isAiThinking || !aiInput.trim()}
                                                className="px-3 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400"
                                            >
                                                发送
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* 小说结构导航 */}
                            <div className={`${aiChatOpen ? 'h-64' : 'flex-1'} overflow-y-auto p-4`}>
                                <h4 className="text-sm font-medium text-gray-700 mb-3">小说结构</h4>
                                <div className="space-y-2">
                                    {novel.volumes.map((volume) => (
                                        <div key={volume.id} className="border border-gray-200 rounded">
                                            <div className="p-2 bg-gray-50 font-medium text-sm">
                                                📚 {volume.title}
                                            </div>
                                            {volume.arcs.map((arc) => (
                                                <div key={arc.id} className="border-t border-gray-100">
                                                    <div className="p-2 bg-gray-25 text-sm font-medium text-gray-700">
                                                        📖 {arc.title}
                                                    </div>
                                                    <div className="space-y-1 p-2">
                                                        {arc.chapters.map((chapter) => (
                                                            <button
                                                                key={chapter.id}
                                                                onClick={() => handleChapterSelect(chapter.id)}
                                                                className={`block w-full text-left text-xs p-2 rounded transition-colors ${selectedChapterId === chapter.id
                                                                        ? 'bg-blue-100 text-blue-700'
                                                                        : 'text-gray-600 hover:text-blue-600 hover:bg-blue-50'
                                                                    }`}
                                                            >
                                                                <div className="flex items-center justify-between">
                                                                    <span>第{chapter.id}章 {chapter.title || '未命名'}</span>
                                                                    <span className={`w-2 h-2 rounded-full ${chapter.content ? 'bg-green-400' :
                                                                            chapter.summary ? 'bg-yellow-400' : 'bg-gray-300'
                                                                        }`}></span>
                                                                </div>
                                                            </button>
                                                        ))}
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* 快速工具 */}
                            <div className="p-4 border-t border-gray-100">
                                <h4 className="text-sm font-medium text-gray-700 mb-3">快速工具</h4>
                                <div className="space-y-2">
                                    <button
                                        onClick={() => {
                                            // 可以打开可视化面板或切换到可视化视图
                                            router.push(`/?view=editor&novelId=${novel.id}&visualization=dashboard`);
                                        }}
                                        className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-50 rounded flex items-center space-x-2"
                                    >
                                        <span>📊</span>
                                        <span>可视化图表</span>
                                    </button>
                                    <button
                                        onClick={() => setCurrentStage(CreativeStage.PREVIEW_READING)}
                                        className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-50 rounded flex items-center space-x-2"
                                    >
                                        <span>📝</span>
                                        <span>预览阅读</span>
                                    </button>
                                    <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-50 rounded flex items-center space-x-2">
                                        <span>🎯</span>
                                        <span>角色资料</span>
                                    </button>
                                    <button
                                        onClick={() => {
                                            // 创建一个模态框来显示导出管理器
                                            setShowExportModal(true);
                                        }}
                                        className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-50 rounded flex items-center space-x-2"
                                    >
                                        <span>📤</span>
                                        <span>导出作品</span>
                                    </button>
                                </div>
                            </div>

                        </div>
                    )}

                    {/* 智能建议 */}
                    {!aiChatOpen && (
                    <div className="border-t border-gray-100">
                        <SmartSuggestions
                        novel={novel}
                        currentChapter={selectedChapter}
                        currentStage={currentStage}
                        />
                    </div>
                    )}

                </div>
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
                onSave={handleSave}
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
