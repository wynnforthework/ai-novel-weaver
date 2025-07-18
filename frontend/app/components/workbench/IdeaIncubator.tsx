import React, { useState } from 'react';

interface IdeaIncubatorProps {
  novelId: number;
  onIdeaExpanded: (expandedIdea: any) => void;
}

export default function IdeaIncubator({ novelId, onIdeaExpanded }: IdeaIncubatorProps) {
  const [idea, setIdea] = useState('');
  const [isExpanding, setIsExpanding] = useState(false);
  const [expandedContent, setExpandedContent] = useState<any>(null);
  const [selectedGenre, setSelectedGenre] = useState('');
  const [selectedStyle, setSelectedStyle] = useState('');

  const genres = [
    { id: 'xuanhuan', name: '玄幻', description: '修仙、异界、魔法' },
    { id: 'dushi', name: '都市', description: '现代都市、商战、情感' },
    { id: 'lishi', name: '历史', description: '古代背景、历史人物' },
    { id: 'kehuan', name: '科幻', description: '未来科技、星际探索' },
    { id: 'junshi', name: '军事', description: '战争、军旅、谍战' },
    { id: 'youxi', name: '游戏', description: '网游、电竞、虚拟现实' }
  ];

  const styles = [
    { id: 'shuangwen', name: '爽文', description: '快节奏、强代入感' },
    { id: 'zhengju', name: '正剧', description: '严肃、深度、现实主义' },
    { id: 'qingxin', name: '清新', description: '温馨、治愈、日常' },
    { id: 'xuanyi', name: '悬疑', description: '推理、解谜、烧脑' }
  ];

  const handleExpandIdea = async () => {
    if (!idea.trim()) return;
    
    setIsExpanding(true);
    try {
      const response = await fetch(`/api/v1/novels/${novelId}/expand-idea`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          idea: idea,
          genre: selectedGenre,
          style: selectedStyle
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`);
      }

      const result = await response.json();
      // 检查返回结果的结构
      if (result.success && result.expanded_content) {
        setExpandedContent(result.expanded_content);
      } else if (result.expanded_content) {
        // 兼容直接返回扩展内容的情况
        setExpandedContent(result.expanded_content);
      } else {
        throw new Error('返回数据格式不正确');
      }
    } catch (error) {
      console.error('Error expanding idea:', error);
      alert('创意扩展失败，请重试');
    } finally {
      setIsExpanding(false);
    }
  };

  const handleApplyToNovel = () => {
    if (expandedContent) {
      onIdeaExpanded(expandedContent);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* 标题区域 */}
      <div className="text-center">
        <h3 className="text-2xl font-bold text-gray-800 mb-4">从想法到故事</h3>
        <p className="text-gray-600">让AI帮助您将简单的想法扩展为完整的小说框架</p>
      </div>

      {/* 创意输入区域 */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <label className="block text-sm font-medium text-gray-700 mb-3">
          💡 输入您的创意想法
        </label>
        <textarea
          value={idea}
          onChange={(e) => setIdea(e.target.value)}
          className="w-full h-32 p-4 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          placeholder="例如：一个程序员意外穿越到修仙世界，用编程思维修炼..."
        />
        
        {/* 类型和风格选择 */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">
              📚 选择类型
            </label>
            <div className="grid grid-cols-2 gap-2">
              {genres.map((genre) => (
                <button
                  key={genre.id}
                  onClick={() => setSelectedGenre(genre.id)}
                  className={`p-3 text-left border rounded-lg transition-colors ${
                    selectedGenre === genre.id
                      ? 'border-blue-500 bg-blue-50 text-blue-700'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <div className="font-medium">{genre.name}</div>
                  <div className="text-xs text-gray-500 mt-1">{genre.description}</div>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">
              🎨 选择风格
            </label>
            <div className="space-y-2">
              {styles.map((style) => (
                <button
                  key={style.id}
                  onClick={() => setSelectedStyle(style.id)}
                  className={`w-full p-3 text-left border rounded-lg transition-colors ${
                    selectedStyle === style.id
                      ? 'border-blue-500 bg-blue-50 text-blue-700'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <div className="font-medium">{style.name}</div>
                  <div className="text-xs text-gray-500 mt-1">{style.description}</div>
                </button>
              ))}
            </div>
          </div>
        </div>

        <button
          onClick={handleExpandIdea}
          disabled={!idea.trim() || isExpanding}
          className="mt-6 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center space-x-2"
        >
          {isExpanding ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              <span>AI正在扩展创意...</span>
            </>
          ) : (
            <>
              <span>🚀</span>
              <span>开始创意扩展</span>
            </>
          )}
        </button>
      </div>

      {/* 扩展结果展示 */}
      {expandedContent && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-lg font-semibold text-gray-800">✨ 扩展后的故事框架</h4>
            <button
              onClick={handleApplyToNovel}
              className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
            >
              应用到小说设计
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* 基本信息 */}
            <div className="space-y-4">
              <div>
                <h5 className="font-medium text-gray-700 mb-2">📖 故事标题</h5>
                <p className="text-gray-600 bg-gray-50 p-3 rounded">
                  {expandedContent.title || '待生成'}
                </p>
              </div>
              
              <div>
                <h5 className="font-medium text-gray-700 mb-2">📝 故事简介</h5>
                <p className="text-gray-600 bg-gray-50 p-3 rounded">
                  {expandedContent.summary || '待生成'}
                </p>
              </div>

              <div>
                <h5 className="font-medium text-gray-700 mb-2">🎯 核心冲突</h5>
                <p className="text-gray-600 bg-gray-50 p-3 rounded">
                  {expandedContent.conflict || '待生成'}
                </p>
              </div>
            </div>

            {/* 角色和世界观 */}
            <div className="space-y-4">
              <div>
                <h5 className="font-medium text-gray-700 mb-2">👤 主要角色</h5>
                <div className="bg-gray-50 p-3 rounded space-y-2">
                  {expandedContent.characters?.map((char: any, index: number) => (
                    <div key={index} className="text-sm">
                      <span className="font-medium">{char.name}</span>
                      <span className="text-gray-500 ml-2">- {char.role}</span>
                    </div>
                  )) || <p className="text-gray-500">待生成</p>}
                </div>
              </div>

              <div>
                <h5 className="font-medium text-gray-700 mb-2">🌍 世界设定</h5>
                <p className="text-gray-600 bg-gray-50 p-3 rounded">
                  {expandedContent.worldSetting || '待生成'}
                </p>
              </div>

              <div>
                <h5 className="font-medium text-gray-700 mb-2">📈 故事走向</h5>
                <div className="bg-gray-50 p-3 rounded">
                  {expandedContent.plotPoints?.map((point: string, index: number) => (
                    <div key={index} className="text-sm text-gray-600 mb-1">
                      {index + 1}. {point}
                    </div>
                  )) || <p className="text-gray-500">待生成</p>}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 创意模板库 */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h4 className="text-lg font-semibold text-gray-800 mb-4">🎲 创意启发模板</h4>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 text-left">
            <div className="font-medium text-gray-800">穿越重生</div>
            <div className="text-sm text-gray-500 mt-1">现代人穿越到古代/异界</div>
          </button>
          <button className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 text-left">
            <div className="font-medium text-gray-800">系统流</div>
            <div className="text-sm text-gray-500 mt-1">获得神秘系统辅助成长</div>
          </button>
          <button className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 text-left">
            <div className="font-medium text-gray-800">都市修仙</div>
            <div className="text-sm text-gray-500 mt-1">现代都市中的修仙者</div>
          </button>
        </div>
      </div>
    </div>
  );
}
