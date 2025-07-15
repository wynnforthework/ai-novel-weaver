import React, { useState, useEffect } from 'react';

// 导入小说数据结构
interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
  word_count?: number;
  has_content?: boolean;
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
    target_word_count?: number;
    chapters_per_arc?: number;
    main_plot?: string;
    key_characters?: string;
    world_setting?: string;
    themes?: string;
    global_outline?: string;
  };
  volumes: Volume[];
}

// 结构概览接口
interface StructureOverview {
  novel_id: number;
  novel_title: string;
  concept: string;
  config: Novel['config'];
  statistics: {
    total_volumes: number;
    total_arcs: number;
    total_chapters: number;
    completed_chapters: number;
    total_words: number;
    completion_rate: number;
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

// 配置编辑模态框
interface ConfigEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  config: Novel['config'];
  onSave: (config: Novel['config']) => void;
}

function ConfigEditModal({ isOpen, onClose, config, onSave }: ConfigEditModalProps) {
  const [editedConfig, setEditedConfig] = useState(config);

  useEffect(() => {
    setEditedConfig(config);
  }, [config]);

  const handleSave = () => {
    onSave(editedConfig);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-2xl max-h-[80vh] overflow-y-auto">
        <h2 className="text-xl font-bold mb-4">编辑小说配置</h2>
        
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              目标字数
            </label>
            <input
              type="number"
              value={editedConfig.target_word_count || 100000}
              onChange={(e) => setEditedConfig({...editedConfig, target_word_count: parseInt(e.target.value)})}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                每章最少字数
              </label>
              <input
                type="number"
                value={editedConfig.word_count_min}
                onChange={(e) => setEditedConfig({...editedConfig, word_count_min: parseInt(e.target.value)})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                每章最多字数
              </label>
              <input
                type="number"
                value={editedConfig.word_count_max}
                onChange={(e) => setEditedConfig({...editedConfig, word_count_max: parseInt(e.target.value)})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              每个情节段章节数
            </label>
            <input
              type="number"
              value={editedConfig.chapters_per_arc || 10}
              onChange={(e) => setEditedConfig({...editedConfig, chapters_per_arc: parseInt(e.target.value)})}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              语言
            </label>
            <select
              value={editedConfig.language}
              onChange={(e) => setEditedConfig({...editedConfig, language: e.target.value})}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="Chinese">中文</option>
              <option value="English">English</option>
            </select>
          </div>
        </div>
        
        <div className="flex justify-end space-x-3 mt-6">
          <button
            onClick={onClose}
            className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50"
          >
            取消
          </button>
          <button
            onClick={handleSave}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            保存
          </button>
        </div>
      </div>
    </div>
  );
}

// 大纲编辑模态框
interface OutlineEditModalProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  content: string;
  onSave: (content: string) => void;
}

function OutlineEditModal({ isOpen, onClose, title, content, onSave }: OutlineEditModalProps) {
  const [editedContent, setEditedContent] = useState(content);

  useEffect(() => {
    setEditedContent(content);
  }, [content]);

  const handleSave = () => {
    onSave(editedContent);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-4xl max-h-[80vh] overflow-y-auto">
        <h2 className="text-xl font-bold mb-4">编辑{title}</h2>
        
        <textarea
          value={editedContent}
          onChange={(e) => setEditedContent(e.target.value)}
          className="w-full h-96 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
          placeholder={`请输入${title}内容...`}
        />
        
        <div className="flex justify-end space-x-3 mt-6">
          <button
            onClick={onClose}
            className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50"
          >
            取消
          </button>
          <button
            onClick={handleSave}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            保存
          </button>
        </div>
      </div>
    </div>
  );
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

const SettingsIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
  </svg>
);

const EditIcon = () => (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
  </svg>
);

const PlusIcon = () => (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
  </svg>
);

export default function QualityScoreView({ novelId, novelTitle, onBack }: QualityScoreViewProps) {
  const [structureOverview, setStructureOverview] = useState<StructureOverview | null>(null);
  const [metrics, setMetrics] = useState<QualityMetrics | null>(null);
  const [pipelineStatus, setPipelineStatus] = useState<PipelineStatus | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'structure' | 'analysis'>('structure');
  
  // 模态框状态
  const [isConfigModalOpen, setIsConfigModalOpen] = useState(false);
  const [isOutlineModalOpen, setIsOutlineModalOpen] = useState(false);
  const [outlineModalData, setOutlineModalData] = useState<{
    title: string;
    content: string;
    type: 'global' | 'volume' | 'arc';
    targetId?: number;
  }>({ title: '', content: '', type: 'global' });
  
  // 操作状态
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  // 获取小说结构概览
  const fetchStructureOverview = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/structure/novels/${novelId}/structure-overview`);
      if (!response.ok) {
        throw new Error('Failed to fetch structure overview');
      }
      const data = await response.json();
      setStructureOverview(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch structure overview');
    }
  };

  // 获取质量指标
  const fetchQualityMetrics = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/pipeline/novels/${novelId}/quality`);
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
      const response = await fetch(`http://localhost:8000/api/v1/pipeline/novels/${novelId}/pipeline/status`);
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
      await Promise.all([fetchStructureOverview(), fetchQualityMetrics(), fetchPipelineStatus()]);
      setIsLoading(false);
    };
    loadData();
  }, [novelId]);

  // 保存配置
  const handleSaveConfig = async (config: Novel['config']) => {
    setIsSaving(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/structure/novels/${novelId}/config`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          target_word_count: config.target_word_count,
          word_count_min: config.word_count_min,
          word_count_max: config.word_count_max,
          language: config.language,
          chapters_per_arc: config.chapters_per_arc,
        }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to save config');
      }
      
      await fetchStructureOverview(); // 重新获取数据
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to save config');
    } finally {
      setIsSaving(false);
    }
  };

  // 保存大纲
  const handleSaveOutline = async (content: string) => {
    setIsSaving(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/structure/novels/${novelId}/outline`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          outline_type: outlineModalData.type,
          target_id: outlineModalData.targetId,
          content: content,
        }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to save outline');
      }
      
      await fetchStructureOverview(); // 重新获取数据
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to save outline');
    } finally {
      setIsSaving(false);
    }
  };

  // 自动生成结构
  const handleAutoGenerate = async () => {
    if (!structureOverview) return;
    
    const targetWordCount = structureOverview.config.target_word_count || 100000;
    const chaptersPerArc = structureOverview.config.chapters_per_arc || 5;
    
    setIsGenerating(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/structure/novels/${novelId}/auto-generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          target_word_count: targetWordCount,
          chapters_per_arc: chaptersPerArc,
          force_regenerate: false,
        }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to auto-generate structure');
      }
      
      const result = await response.json();
      alert(`结构生成成功！预计生成 ${result.result.estimated_volumes} 卷，${result.result.estimated_chapters} 章节`);
      
      await fetchStructureOverview(); // 重新获取数据
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to auto-generate structure');
    } finally {
      setIsGenerating(false);
    }
  };

  // 打开大纲编辑模态框
  const openOutlineModal = (type: 'global' | 'volume' | 'arc', title: string, content: string, targetId?: number) => {
    setOutlineModalData({ type, title, content, targetId });
    setIsOutlineModalOpen(true);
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
    const dimensionMap: { [key: string]: string } = {
      'plot_consistency': '情节一致性',
      'character_development': '人物发展',
      'world_building': '世界构建',
      'pacing': '节奏控制',
      'dialogue_quality': '对话质量',
      'narrative_voice': '叙述声音',
      'theme_development': '主题发展',
      'emotional_impact': '情感冲击',
      'technical_quality': '技术质量',
      'reader_engagement': '读者参与度'
    };
    return dimensionMap[dimension] || dimension;
  };

  const formatStage = (stage: string) => {
    const stageMap: { [key: string]: string } = {
      'blueprint': '蓝图生成',
      'arc_outline': '情节段大纲',
      'chapter_summary': '章节摘要',
      'chapter_content': '章节内容',
      'validation': '内容验证',
      'improvement': '内容改进',
      'memory_update': '记忆更新',
      'evaluation': '质量评估'
    };
    return stageMap[stage] || stage;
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
                onClick={() => setActiveTab('structure')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'structure'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                结构管理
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

        {/* 结构管理标签 */}
        {activeTab === 'structure' && structureOverview && (
          <div className="space-y-6">
            {/* 基本信息和配置 */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <BookOpenIcon />
                  <h2 className="text-xl font-semibold">基本信息</h2>
                </div>
                <button
                  onClick={() => setIsConfigModalOpen(true)}
                  className="flex items-center gap-2 px-3 py-1.5 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  <SettingsIcon />
                  编辑配置
                </button>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-medium text-gray-900 mb-2">小说概念</h3>
                  <p className="text-gray-600 leading-relaxed">{structureOverview.concept}</p>
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 mb-2">创作配置</h3>
                  <div className="space-y-1 text-sm">
                    <p><span className="text-gray-500">目标字数:</span> {structureOverview.config.target_word_count?.toLocaleString() || '未设置'}</p>
                    <p><span className="text-gray-500">每章字数:</span> {structureOverview.config.word_count_min} - {structureOverview.config.word_count_max}</p>
                    <p><span className="text-gray-500">每段章节数:</span> {structureOverview.config.chapters_per_arc || 5}</p>
                    <p><span className="text-gray-500">语言:</span> {structureOverview.config.language}</p>
                  </div>
                </div>
              </div>
            </div>

            {/* 统计信息 */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <BarChartIcon />
                  <h2 className="text-xl font-semibold">统计信息</h2>
                </div>
                <button
                  onClick={handleAutoGenerate}
                  disabled={isGenerating}
                  className="flex items-center gap-2 px-3 py-1.5 text-sm bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50"
                >
                  <PlusIcon />
                  {isGenerating ? '生成中...' : '自动生成结构'}
                </button>
              </div>
              
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <div className="text-2xl font-bold text-blue-600">{structureOverview.statistics.total_words.toLocaleString()}</div>
                  <div className="text-sm text-gray-600">总字数</div>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <div className="text-2xl font-bold text-green-600">{structureOverview.statistics.completed_chapters}</div>
                  <div className="text-sm text-gray-600">已完成章节</div>
                </div>
                <div className="text-center p-4 bg-yellow-50 rounded-lg">
                  <div className="text-2xl font-bold text-yellow-600">{structureOverview.statistics.total_chapters}</div>
                  <div className="text-sm text-gray-600">总章节数</div>
                </div>
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <div className="text-2xl font-bold text-purple-600">{structureOverview.statistics.completion_rate.toFixed(1)}%</div>
                  <div className="text-sm text-gray-600">完成度</div>
                </div>
              </div>
            </div>

            {/* 全书大纲 */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <DocumentTextIcon />
                  <h2 className="text-xl font-semibold">全书大纲</h2>
                </div>
                <button
                  onClick={() => openOutlineModal('global', '全书大纲', structureOverview.config.global_outline || '')}
                  className="flex items-center gap-2 px-3 py-1.5 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  <EditIcon />
                  编辑大纲
                </button>
              </div>
              
              <div className="bg-gray-50 rounded-lg p-4">
                <p className="text-gray-700 whitespace-pre-wrap">
                  {structureOverview.config.global_outline || '暂无全书大纲，点击编辑按钮添加...'}
                </p>
              </div>
            </div>

            {/* 分卷和情节段结构 */}
            <div className="space-y-6">
              {structureOverview.volumes.map((volume, volumeIndex) => (
                <div key={volume.id} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <CollectionIcon />
                      <h2 className="text-xl font-semibold">第 {volumeIndex + 1} 卷: {volume.title}</h2>
                    </div>
                    <button
                      onClick={() => openOutlineModal('volume', `第${volumeIndex + 1}卷大纲`, volume.blueprint || '', volume.id)}
                      className="flex items-center gap-2 px-3 py-1.5 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700"
                    >
                      <EditIcon />
                      编辑卷大纲
                    </button>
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
                        <div className="flex items-center justify-between mb-2">
                          <h3 className="font-medium text-gray-900">
                            弧线 {arcIndex + 1}: {arc.title}
                          </h3>
                          <button
                            onClick={() => openOutlineModal('arc', `第${volumeIndex + 1}卷第${arcIndex + 1}情节段大纲`, arc.summary || '', arc.id)}
                            className="flex items-center gap-1 px-2 py-1 text-xs bg-gray-100 text-gray-600 rounded hover:bg-gray-200"
                          >
                            <EditIcon />
                            编辑
                          </button>
                        </div>
                        
                        {arc.summary && (
                          <p className="text-gray-600 text-sm mb-3 bg-gray-50 p-2 rounded">{arc.summary}</p>
                        )}
                        
                        <div className="space-y-2">
                          {arc.chapters.map((chapter, chapterIndex) => (
                            <div key={chapter.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                              <div className="flex-1">
                                <div className="flex items-center gap-2">
                                  <span className="font-medium text-gray-900">
                                    第 {chapterIndex + 1} 章: {chapter.title}
                                  </span>
                                  <span className={`text-xs px-2 py-1 rounded ${
                                    chapter.has_content ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'
                                  }`}>
                                    {chapter.has_content ? '已完成' : '未完成'}
                                  </span>
                                </div>
                                {chapter.summary && (
                                  <p className="text-sm text-gray-600 mt-1">{chapter.summary}</p>
                                )}
                              </div>
                              <div className="text-sm text-gray-500 ml-4">
                                {chapter.word_count?.toLocaleString() || 0} 字
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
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
            {metrics && (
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
                      <span className="font-medium text-gray-900">进度</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
                      <div 
                        className="bg-blue-600 h-2 rounded-full"
                        style={{ width: `${pipelineStatus.progress}%` }}
                      />
                    </div>
                    <p className="text-sm text-gray-600">{pipelineStatus.progress.toFixed(1)}%</p>
                  </div>

                  <div className="bg-gray-50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-medium text-gray-900">已完成阶段</span>
                    </div>
                    <p className="text-lg font-semibold text-green-600">
                      {pipelineStatus.stages_completed.length}
                    </p>
                    <p className="text-sm text-gray-600">
                      / {pipelineStatus.stages_completed.length + pipelineStatus.stages_remaining.length}
                    </p>
                  </div>
                </div>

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

      {/* 配置编辑模态框 */}
      {structureOverview && (
        <ConfigEditModal
          isOpen={isConfigModalOpen}
          onClose={() => setIsConfigModalOpen(false)}
          config={structureOverview.config}
          onSave={handleSaveConfig}
        />
      )}

      {/* 大纲编辑模态框 */}
      <OutlineEditModal
        isOpen={isOutlineModalOpen}
        onClose={() => setIsOutlineModalOpen(false)}
        title={outlineModalData.title}
        content={outlineModalData.content}
        onSave={handleSaveOutline}
      />
    </main>
  );
} 