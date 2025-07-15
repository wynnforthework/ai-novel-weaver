import React, { useState, useEffect } from 'react';

// 导入小说数据结构
interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

interface Arc {
  id: number;
  title: string;
  summary: string;
  chapters: Chapter[];
}

interface Volume {
  id: number;
  title: string;
  blueprint: string;
  arcs: Arc[];
}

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

// 质量指标接口
interface QualityMetrics {
  novel_id: number;
  overall_score: number;
  dimension_scores: {
    [key: string]: number;
  };
  validation_results: {
    [key: string]: {
      score: number;
      feedback: string;
      details: string[];
    };
  };
  last_updated: string;
}

// Pipeline状态接口
interface PipelineStatus {
  novel_id: number;
  status: 'idle' | 'running' | 'completed' | 'failed';
  current_stage?: string;
  progress: number;
  stages_completed: string[];
  stages_remaining: string[];
  error_message?: string;
  execution_history: Array<{
    stage: string;
    agent: string;
    success: boolean;
    executed_at: string;
    feedback?: string;
  }>;
  started_at?: string;
}

interface QualityScoreViewProps {
  novelId: number;
  novelTitle: string;
  onBack: () => void;
}

// 简单的SVG图标组件
const TrendingUpIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
  </svg>
);

const CheckCircleIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const AlertCircleIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const ActivityIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
  </svg>
);

const BarChartIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
  </svg>
);

const ClockIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const BookOpenIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
  </svg>
);

const DocumentTextIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
  </svg>
);

const CollectionIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
  </svg>
);

export default function QualityScoreView({ novelId, novelTitle, onBack }: QualityScoreViewProps) {
  const [novel, setNovel] = useState<Novel | null>(null);
  const [metrics, setMetrics] = useState<QualityMetrics | null>(null);
  const [pipelineStatus, setPipelineStatus] = useState<PipelineStatus | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'overview' | 'content' | 'analysis'>('overview');

  // 获取小说详细信息
  const fetchNovelDetails = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/novels/debug/simple`);
      if (!response.ok) {
        throw new Error('Failed to fetch novel details');
      }
      const novels = await response.json();
      const novelData = novels.find((n: Novel) => n.id === novelId);
      if (!novelData) {
        throw new Error('Novel not found');
      }
      setNovel(novelData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch novel details');
    }
  };

  // 获取质量指标
  const fetchQualityMetrics = async () => {
    try {
      const response = await fetch(`/api/v1/pipeline/novels/${novelId}/quality`);
      if (!response.ok) {
        throw new Error('Failed to fetch quality metrics');
      }
      const data = await response.json();
      setMetrics(data);
    } catch (err) {
      console.error('Failed to fetch quality metrics:', err);
    }
  };

  // 获取Pipeline状态
  const fetchPipelineStatus = async () => {
    try {
      const response = await fetch(`/api/v1/pipeline/novels/${novelId}/pipeline/status`);
      if (!response.ok) {
        throw new Error('Failed to fetch pipeline status');
      }
      const data = await response.json();
      setPipelineStatus(data);
    } catch (err) {
      console.error('Failed to fetch pipeline status:', err);
    }
  };

  // 初始化数据
  useEffect(() => {
    const loadData = async () => {
      setIsLoading(true);
      await Promise.all([fetchNovelDetails(), fetchQualityMetrics(), fetchPipelineStatus()]);
      setIsLoading(false);
    };
    loadData();
  }, [novelId]);

  // 计算统计信息
  const getNovelStats = () => {
    if (!novel) return null;

    const allChapters = novel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters);
    const totalWords = allChapters.reduce((sum, chapter) => sum + (chapter.content?.length || 0), 0);
    const completedChapters = allChapters.filter(chapter => chapter.content && chapter.content.trim() !== '').length;
    const chaptersWithSummary = allChapters.filter(chapter => chapter.summary && chapter.summary.trim() !== '').length;

    return {
      totalChapters: allChapters.length,
      completedChapters,
      chaptersWithSummary,
      totalWords,
      totalVolumes: novel.volumes.length,
      totalArcs: novel.volumes.reduce((sum, v) => sum + v.arcs.length, 0),
      averageWordsPerChapter: completedChapters > 0 ? Math.round(totalWords / completedChapters) : 0,
      completionRate: allChapters.length > 0 ? Math.round((completedChapters / allChapters.length) * 100) : 0
    };
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBackgroundColor = (score: number) => {
    if (score >= 0.8) return 'bg-green-50 border-green-200';
    if (score >= 0.6) return 'bg-yellow-50 border-yellow-200';
    return 'bg-red-50 border-red-200';
  };

  const formatDimensionName = (dimension: string) => {
    const nameMap: { [key: string]: string } = {
      'plot_coherence': '情节连贯性',
      'character_development': '人物发展',
      'world_building': '世界构建',
      'pacing': '节奏控制',
      'dialogue_quality': '对话质量',
      'emotional_impact': '情感冲击',
      'theme_development': '主题发展',
      'writing_style': '写作风格',
      'consistency': '一致性',
      'engagement': '读者参与度'
    };
    return nameMap[dimension] || dimension.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  const formatStage = (stage: string) => {
    const stageMap: { [key: string]: string } = {
      'blueprint_generation': '蓝图生成',
      'arc_outline': '弧线大纲',
      'chapter_summary': '章节摘要',
      'content_creation': '内容创作',
      'validation': '内容验证',
      'improvement': '质量改进',
      'memory_update': '记忆更新',
      'evaluation': '效果评估'
    };
    return stageMap[stage] || stage.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  const getChapterStatus = (chapter: Chapter) => {
    if (!chapter.summary || chapter.summary.trim() === '') {
      return { status: 'no_outline', label: '无大纲', color: 'bg-gray-100 text-gray-600' };
    } else if (!chapter.content || chapter.content.trim() === '') {
      return { status: 'outline_only', label: '仅大纲', color: 'bg-yellow-100 text-yellow-600' };
    } else {
      return { status: 'complete', label: '已完成', color: 'bg-green-100 text-green-600' };
    }
  };

  if (isLoading) {
    return (
      <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
        <div className="max-w-6xl mx-auto">
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <span className="ml-3 text-gray-600">正在加载小说信息...</span>
          </div>
        </div>
      </main>
    );
  }

  if (error) {
    return (
      <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
        <div className="max-w-6xl mx-auto">
          <div className="flex justify-between items-center mb-6">
            <h1 className="text-3xl font-bold">《{novelTitle}》详细信息</h1>
            <button onClick={onBack} className="px-4 py-2 bg-white rounded-md hover:bg-gray-200 border">
              返回
            </button>
          </div>
          <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
            <AlertCircleIcon />
            <h2 className="text-xl font-semibold text-red-800 mb-2">加载失败</h2>
            <p className="text-red-600">{error}</p>
          </div>
        </div>
      </main>
    );
  }

  const stats = getNovelStats();

  return (
    <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">《{novelTitle}》详细信息</h1>
          <button onClick={onBack} className="px-4 py-2 bg-white rounded-md hover:bg-gray-200 border">
            返回
          </button>
        </div>

        {/* 标签导航 */}
        <div className="mb-6">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8">
              <button
                onClick={() => setActiveTab('overview')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'overview'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                概览信息
              </button>
              <button
                onClick={() => setActiveTab('content')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'content'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                内容结构
              </button>
              <button
                onClick={() => setActiveTab('analysis')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'analysis'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                质量分析
              </button>
            </nav>
          </div>
        </div>

        {/* 概览信息标签 */}
        {activeTab === 'overview' && novel && stats && (
          <div className="space-y-6">
            {/* 基本信息 */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center gap-3 mb-4">
                <BookOpenIcon />
                <h2 className="text-xl font-semibold">基本信息</h2>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-medium text-gray-900 mb-2">小说概念</h3>
                  <p className="text-gray-600 leading-relaxed">{novel.high_level_concept}</p>
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 mb-2">创作配置</h3>
                  <div className="space-y-1 text-sm">
                    <p><span className="text-gray-500">语言:</span> {novel.config.language}</p>
                    <p><span className="text-gray-500">字数范围:</span> {novel.config.word_count_min} - {novel.config.word_count_max}</p>
                  </div>
                </div>
              </div>
            </div>

            {/* 统计信息 */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center gap-3 mb-4">
                <BarChartIcon />
                <h2 className="text-xl font-semibold">统计信息</h2>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <div className="text-2xl font-bold text-blue-600">{stats.totalWords.toLocaleString()}</div>
                  <div className="text-sm text-gray-600">总字数</div>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <div className="text-2xl font-bold text-green-600">{stats.completedChapters}</div>
                  <div className="text-sm text-gray-600">已完成章节</div>
                </div>
                <div className="text-center p-4 bg-yellow-50 rounded-lg">
                  <div className="text-2xl font-bold text-yellow-600">{stats.totalChapters}</div>
                  <div className="text-sm text-gray-600">总章节数</div>
                </div>
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <div className="text-2xl font-bold text-purple-600">{stats.completionRate}%</div>
                  <div className="text-sm text-gray-600">完成度</div>
                </div>
              </div>
              <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-500">总卷数:</span>
                  <span className="font-medium">{stats.totalVolumes}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">总弧数:</span>
                  <span className="font-medium">{stats.totalArcs}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">平均章节字数:</span>
                  <span className="font-medium">{stats.averageWordsPerChapter}</span>
                </div>
              </div>
            </div>

            {/* 进度条 */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center gap-3 mb-4">
                <TrendingUpIcon />
                <h2 className="text-xl font-semibold">创作进度</h2>
              </div>
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">章节完成度</span>
                    <span className="text-sm text-gray-500">{stats.completedChapters}/{stats.totalChapters}</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div 
                      className="bg-blue-600 h-2 rounded-full"
                      style={{ width: `${stats.completionRate}%` }}
                    />
                  </div>
                </div>
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">大纲完成度</span>
                    <span className="text-sm text-gray-500">{stats.chaptersWithSummary}/{stats.totalChapters}</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div 
                      className="bg-green-600 h-2 rounded-full"
                      style={{ width: `${stats.totalChapters > 0 ? (stats.chaptersWithSummary / stats.totalChapters) * 100 : 0}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* 内容结构标签 */}
        {activeTab === 'content' && novel && (
          <div className="space-y-6">
            {novel.volumes.map((volume, volumeIndex) => (
              <div key={volume.id} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-3 mb-4">
                  <CollectionIcon />
                  <h2 className="text-xl font-semibold">第 {volumeIndex + 1} 卷: {volume.title}</h2>
                </div>
                
                {volume.blueprint && (
                  <div className="mb-4 p-4 bg-gray-50 rounded-lg">
                    <h3 className="font-medium text-gray-900 mb-2">卷蓝图</h3>
                    <p className="text-gray-600 text-sm whitespace-pre-wrap">{volume.blueprint}</p>
                  </div>
                )}

                <div className="space-y-4">
                  {volume.arcs.map((arc, arcIndex) => (
                    <div key={arc.id} className="border border-gray-200 rounded-lg p-4">
                      <h3 className="font-medium text-gray-900 mb-2">
                        弧线 {arcIndex + 1}: {arc.title}
                      </h3>
                      {arc.summary && (
                        <p className="text-gray-600 text-sm mb-3">{arc.summary}</p>
                      )}
                      
                      <div className="space-y-2">
                        {arc.chapters.map((chapter, chapterIndex) => {
                          const status = getChapterStatus(chapter);
                          return (
                            <div key={chapter.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                              <div className="flex-1">
                                <div className="flex items-center gap-2">
                                  <span className="font-medium text-gray-900">
                                    第 {chapterIndex + 1} 章: {chapter.title}
                                  </span>
                                  <span className={`text-xs px-2 py-1 rounded ${status.color}`}>
                                    {status.label}
                                  </span>
                                </div>
                                {chapter.summary && (
                                  <p className="text-sm text-gray-600 mt-1">{chapter.summary}</p>
                                )}
                              </div>
                              <div className="text-sm text-gray-500 ml-4">
                                {chapter.content ? `${chapter.content.length} 字` : '0 字'}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* 质量分析标签 */}
        {activeTab === 'analysis' && (
          <div className="space-y-6">
            {/* 总体评分 */}
            {metrics && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-3 mb-4">
                  <TrendingUpIcon />
                  <h2 className="text-xl font-semibold">总体评分</h2>
                </div>
                <div className="text-center">
                  <div className={`text-6xl font-bold ${getScoreColor(metrics.overall_score)} mb-2`}>
                    {Math.round(metrics.overall_score * 100)}%
                  </div>
                  <p className="text-gray-600">
                    最后更新: {new Date(metrics.last_updated).toLocaleString()}
                  </p>
                </div>
              </div>
            )}

            {/* 各维度评分 */}
            {metrics && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-3 mb-4">
                  <BarChartIcon />
                  <h2 className="text-xl font-semibold">各维度评分</h2>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {Object.entries(metrics.dimension_scores).map(([dimension, score]) => (
                    <div key={dimension} className={`p-4 rounded-lg border-2 ${getScoreBackgroundColor(score)}`}>
                      <div className="text-center">
                        <div className={`text-3xl font-bold ${getScoreColor(score)} mb-1`}>
                          {Math.round(score * 100)}%
                        </div>
                        <div className="text-sm text-gray-700 font-medium">
                          {formatDimensionName(dimension)}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 详细验证结果 */}
            {metrics && metrics.validation_results && Object.keys(metrics.validation_results).length > 0 && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-3 mb-4">
                  <CheckCircleIcon />
                  <h2 className="text-xl font-semibold">详细验证结果</h2>
                </div>
                <div className="space-y-4">
                  {Object.entries(metrics.validation_results).map(([category, result]) => (
                    <div key={category} className="border border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <h3 className="font-medium text-gray-900">
                          {formatDimensionName(category)}
                        </h3>
                        <span className={`text-lg font-semibold ${getScoreColor(result.score)}`}>
                          {Math.round(result.score * 100)}%
                        </span>
                      </div>
                      <p className="text-gray-600 mb-2">{result.feedback}</p>
                      {result.details && result.details.length > 0 && (
                        <div className="bg-gray-50 rounded-md p-3">
                          <ul className="text-sm text-gray-700 space-y-1">
                            {result.details.map((detail, index) => (
                              <li key={index} className="flex items-start">
                                <span className="text-gray-400 mr-2">•</span>
                                <span>{detail}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Pipeline状态 */}
            {pipelineStatus && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center gap-3 mb-4">
                  <ActivityIcon />
                  <h2 className="text-xl font-semibold">AI处理状态</h2>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-medium text-gray-900">当前状态</span>
                    </div>
                    <p className={`text-lg font-semibold ${
                      pipelineStatus.status === 'completed' ? 'text-green-600' :
                      pipelineStatus.status === 'running' ? 'text-blue-600' :
                      pipelineStatus.status === 'failed' ? 'text-red-600' :
                      'text-gray-600'
                    }`}>
                      {pipelineStatus.status === 'completed' ? '已完成' :
                       pipelineStatus.status === 'running' ? '运行中' :
                       pipelineStatus.status === 'failed' ? '失败' :
                       '空闲'}
                    </p>
                    {pipelineStatus.current_stage && (
                      <p className="text-sm text-gray-600 mt-1">
                        当前阶段: {formatStage(pipelineStatus.current_stage)}
                      </p>
                    )}
                  </div>

                  <div className="bg-gray-50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-medium text-gray-900">处理进度</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-3 mb-2">
                      <div 
                        className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                        style={{ width: `${pipelineStatus.progress * 100}%` }}
                      />
                    </div>
                    <p className="text-sm text-gray-600">
                      {Math.round(pipelineStatus.progress * 100)}% 完成
                    </p>
                  </div>

                  <div className="bg-gray-50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-medium text-gray-900">阶段进度</span>
                    </div>
                    <p className="text-lg font-semibold text-gray-900">
                      {pipelineStatus.stages_completed.length} / {pipelineStatus.stages_completed.length + pipelineStatus.stages_remaining.length}
                    </p>
                    <p className="text-sm text-gray-600">已完成阶段</p>
                  </div>
                </div>

                {/* 执行历史 */}
                {pipelineStatus.execution_history && pipelineStatus.execution_history.length > 0 && (
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h3 className="font-medium text-gray-900 mb-3">最近执行历史</h3>
                    <div className="space-y-2 max-h-48 overflow-y-auto">
                      {pipelineStatus.execution_history.slice(-10).reverse().map((entry, index) => (
                        <div key={index} className="flex items-center gap-3 text-sm">
                          <div className={`w-2 h-2 rounded-full ${entry.success ? 'bg-green-500' : 'bg-red-500'}`} />
                          <span className="text-gray-700 font-medium">
                            {formatStage(entry.stage)}
                          </span>
                          <span className="text-gray-500">
                            - {entry.agent}
                          </span>
                          <span className="text-gray-400 ml-auto">
                            {new Date(entry.executed_at).toLocaleTimeString()}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* 空状态提示 */}
            {!metrics && !pipelineStatus && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12 text-center">
                <ClockIcon />
                <h2 className="text-xl font-semibold text-gray-600 mb-2">暂无评分数据</h2>
                <p className="text-gray-500">
                  请先运行AI处理流水线来生成质量评分数据
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  );
} 