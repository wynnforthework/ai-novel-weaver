import React, { useState, useEffect } from 'react';

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: any;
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
}

interface PlotPlanningProps {
  novel: Novel;
  onUpdate: () => void;
}

export default function PlotPlanning({ novel, onUpdate }: PlotPlanningProps) {
  const [activeLevel, setActiveLevel] = useState<'novel' | 'volume' | 'chapter'>('novel');
  const [selectedVolumeId, setSelectedVolumeId] = useState<number | null>(null);
  const [selectedArcId, setSelectedArcId] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [showStorylineModal, setShowStorylineModal] = useState(false);
  const [showStructureModal, setShowStructureModal] = useState(false);

  // 从多个数据源获取情节数据
  const plotStructure = novel.config?.novel_config?.plot_structure || {};
  const [agentData, setAgentData] = useState<any>({});

  // 获取智能体数据
  useEffect(() => {
    const fetchAgentData = async () => {
      try {
        const { apiGet } = await import('../../../lib/api-config');
        const data = await apiGet(`/api/v1/novels/${novel.id}/agent-data`);
        setAgentData(data.agent_data || {});
      } catch (error) {
        console.error('Failed to fetch agent data:', error);
      }
    };

    fetchAgentData();
  }, [novel.id]);

  // 获取故事蓝图数据
  const storyBlueprint = agentData.story_blueprint?.story_blueprint?.default?.content?.blueprint || '';

  // 获取故事梗概（优先级：theme > high_level_concept > global_outline）
  const getStoryConcept = () => {
    return novel.config?.novel_config?.basic_settings?.theme ||
           novel.high_level_concept ||
           novel.config?.global_outline ||
           '暂无故事概念';
  };

  // 选择卷
  const handleVolumeSelect = (volumeId: number) => {
    setSelectedVolumeId(volumeId);
    setActiveLevel('volume');
  };

  // 选择章节
  const handleArcSelect = (arcId: number) => {
    setSelectedArcId(arcId);
    setActiveLevel('chapter');
  };

  // 获取当前选中的卷
  const selectedVolume = selectedVolumeId
    ? novel.volumes.find(v => v.id === selectedVolumeId)
    : null;

  // 获取当前选中的章节
  const selectedArc = selectedArcId && selectedVolume
    ? selectedVolume.arcs.find(a => a.id === selectedArcId)
    : null;

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-2xl font-bold text-gray-800">情节规划</h3>
        <div className="flex space-x-3">
          <button
            onClick={() => setShowStorylineModal(true)}
            className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700"
          >
            故事线可视化
          </button>
          <button
            onClick={() => setShowStructureModal(true)}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            起承转合结构
          </button>
        </div>
      </div>

      {/* 大纲层级导航 */}
      <div className="mb-6">
        <div className="flex space-x-2">
          <button
            onClick={() => setActiveLevel('novel')}
            className={`px-4 py-2 rounded-lg ${
              activeLevel === 'novel'
                ? 'bg-blue-200 text-blue-800'
                : 'bg-blue-50 text-blue-600 hover:bg-blue-100'
            }`}
          >
            整体大纲
          </button>
          <button
            onClick={() => {
              if (novel.volumes.length > 0) {
                setSelectedVolumeId(novel.volumes[0].id);
                setActiveLevel('volume');
              }
            }}
            className={`px-4 py-2 rounded-lg ${
              activeLevel === 'volume'
                ? 'bg-green-200 text-green-800'
                : 'bg-green-50 text-green-600 hover:bg-green-100'
            }`}
            disabled={novel.volumes.length === 0}
          >
            分卷大纲
          </button>
          <button
            onClick={() => {
              if (selectedVolume && selectedVolume.arcs.length > 0) {
                setSelectedArcId(selectedVolume.arcs[0].id);
                setActiveLevel('chapter');
              }
            }}
            className={`px-4 py-2 rounded-lg ${
              activeLevel === 'chapter'
                ? 'bg-yellow-200 text-yellow-800'
                : 'bg-yellow-50 text-yellow-600 hover:bg-yellow-100'
            }`}
            disabled={!selectedVolume || selectedVolume.arcs.length === 0}
          >
            章节大纲
          </button>
        </div>
      </div>

      {/* 整体大纲 */}
      {activeLevel === 'novel' && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h4 className="text-lg font-semibold text-gray-800 mb-4">整体故事大纲</h4>

          {/* 情节结构数据 */}
          {plotStructure && Object.keys(plotStructure).length > 0 && (
            <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
              <h5 className="text-md font-medium text-blue-800 mb-3">情节结构设定</h5>
              <div className="space-y-3">
                {plotStructure.main_conflict && (
                  <div>
                    <span className="text-sm font-medium text-blue-700">主要冲突：</span>
                    <p className="text-sm text-blue-600 mt-1">{plotStructure.main_conflict}</p>
                  </div>
                )}
                {plotStructure.resolution && (
                  <div>
                    <span className="text-sm font-medium text-blue-700">解决方案：</span>
                    <p className="text-sm text-blue-600 mt-1">{plotStructure.resolution}</p>
                  </div>
                )}
              </div>
            </div>
          )}

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              故事梗概
            </label>
            <textarea
              className="w-full h-32 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
              defaultValue={getStoryConcept()}
              placeholder="描述故事的整体梗概..."
            />
          </div>

          {/* 故事蓝图显示 */}
          {storyBlueprint && (
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                AI生成的故事蓝图
              </label>
              <div className="bg-gray-50 p-4 rounded-lg border border-gray-200">
                <pre className="text-sm whitespace-pre-wrap text-gray-700">
                  {storyBlueprint}
                </pre>
              </div>
            </div>
          )}

          <div className="mb-6">
            <h5 className="text-md font-medium text-gray-700 mb-3">卷结构</h5>
            <div className="space-y-4">
              {novel.volumes.map((volume) => (
                <div
                  key={volume.id}
                  className="p-4 bg-gray-50 rounded-lg border border-gray-200 hover:border-blue-300 transition-colors cursor-pointer"
                  onClick={() => handleVolumeSelect(volume.id)}
                >
                  <div className="flex items-center justify-between">
                    <h6 className="font-medium text-gray-800">{volume.title}</h6>
                    <span className="text-sm text-gray-500">
                      {volume.arcs.length} 个章节组
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mt-2 line-clamp-2">
                    {volume.blueprint || '暂无描述'}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="flex justify-end">
            <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
              编辑整体大纲
            </button>
          </div>
        </div>
      )}

      {/* 分卷大纲 */}
      {activeLevel === 'volume' && selectedVolume && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-lg font-semibold text-gray-800">
              {selectedVolume.title} 大纲
            </h4>
            <div className="flex space-x-2">
              <button
                onClick={() => setActiveLevel('novel')}
                className="text-sm text-blue-600 hover:text-blue-800"
              >
                返回整体大纲
              </button>
            </div>
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              卷描述
            </label>
            <textarea
              className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
              defaultValue={selectedVolume.blueprint || ''}
              placeholder="描述这一卷的主要内容和目标..."
            />
          </div>

          <div className="mb-6">
            <h5 className="text-md font-medium text-gray-700 mb-3">章节组</h5>
            <div className="space-y-4">
              {selectedVolume.arcs.map((arc) => (
                <div
                  key={arc.id}
                  className="p-4 bg-gray-50 rounded-lg border border-gray-200 hover:border-blue-300 transition-colors cursor-pointer"
                  onClick={() => handleArcSelect(arc.id)}
                >
                  <div className="flex items-center justify-between">
                    <h6 className="font-medium text-gray-800">{arc.title}</h6>
                    <span className="text-sm text-gray-500">
                      {arc.chapters.length} 个章节
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mt-2 line-clamp-2">
                    {arc.summary || '暂无描述'}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="flex justify-end">
            <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
              编辑卷大纲
            </button>
          </div>
        </div>
      )}

      {/* 章节大纲 */}
      {activeLevel === 'chapter' && selectedArc && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-lg font-semibold text-gray-800">
              {selectedArc.title} 章节大纲
            </h4>
            <div className="flex space-x-2">
              <button
                onClick={() => setActiveLevel('volume')}
                className="text-sm text-blue-600 hover:text-blue-800"
              >
                返回卷大纲
              </button>
            </div>
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              章节组描述
            </label>
            <textarea
              className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
              defaultValue={selectedArc.summary || ''}
              placeholder="描述这一组章节的主要内容和目标..."
            />
          </div>

          <div className="mb-6">
            <h5 className="text-md font-medium text-gray-700 mb-3">章节列表</h5>
            <div className="space-y-4">
              {selectedArc.chapters.map((chapter) => (
                <div
                  key={chapter.id}
                  className="p-4 bg-gray-50 rounded-lg border border-gray-200"
                >
                  <div className="flex items-center justify-between mb-2">
                    <h6 className="font-medium text-gray-800">
                      第{(selectedVolume?.arcs.flatMap(a => a.chapters).findIndex(c => c.id === chapter.id) ?? -1) + 1}章 {chapter.title || '未命名'}
                    </h6>
                    <button className="text-sm text-blue-600 hover:text-blue-800">
                      编辑
                    </button>
                  </div>
                  <p className="text-sm text-gray-600">
                    {chapter.summary || '暂无大纲'}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="flex justify-end">
            <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
              编辑章节大纲
            </button>
          </div>
        </div>
      )}

      {/* 故事线可视化模态框 */}
      {showStorylineModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg max-w-5xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-bold text-gray-900">
                  故事线可视化
                </h3>
                <button
                  onClick={() => setShowStorylineModal(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ✕
                </button>
              </div>

              <div className="bg-gray-50 p-8 rounded-lg border border-gray-200 mb-6">
                <div className="text-center">
                  <p className="text-gray-500 mb-4">
                    此处应显示基于时间线的故事线可视化图表
                  </p>
                  <div className="w-full h-96 bg-white rounded border border-gray-200 flex items-center justify-center">
                    <div className="text-gray-400">故事线可视化图表</div>
                  </div>
                </div>
              </div>

              <div className="space-y-4">
                <h4 className="font-semibold text-gray-800">主要故事线</h4>
                <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                  <h5 className="font-medium text-blue-800 mb-2">主线：英雄的旅程</h5>
                  <p className="text-blue-700 text-sm">
                    主角从平凡世界被召唤，经历考验，获得奖励，最终回归但已经改变。
                  </p>
                </div>

                <h4 className="font-semibold text-gray-800">次要故事线</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="p-4 bg-green-50 rounded-lg border border-green-200">
                    <h5 className="font-medium text-green-800 mb-2">感情线</h5>
                    <p className="text-green-700 text-sm">
                      主角与配角之间的感情发展，从相遇到相知再到相守。
                    </p>
                  </div>
                  <div className="p-4 bg-purple-50 rounded-lg border border-purple-200">
                    <h5 className="font-medium text-purple-800 mb-2">成长线</h5>
                    <p className="text-purple-700 text-sm">
                      主角的个人成长，从懵懂到成熟，逐渐找到自我。
                    </p>
                  </div>
                </div>
              </div>

              <div className="mt-6 flex justify-end">
                <button
                  onClick={() => setShowStorylineModal(false)}
                  className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                >
                  关闭
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 起承转合结构模态框 */}
      {showStructureModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-bold text-gray-900">
                  起承转合结构设计
                </h3>
                <button
                  onClick={() => setShowStructureModal(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ✕
                </button>
              </div>

              <div className="space-y-6">
                <div className="p-5 bg-blue-50 rounded-lg border border-blue-200">
                  <h4 className="text-lg font-semibold text-blue-800 mb-3">起 - 开端</h4>
                  <p className="text-blue-700 mb-3">
                    故事的开始，介绍主要人物、背景和基本设定，引出核心冲突。
                  </p>
                  <div className="bg-white p-4 rounded border border-blue-100">
                    <textarea
                      className="w-full h-24 p-3 border border-gray-200 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                      placeholder="描述故事的开端..."
                    />
                    <div className="mt-2 text-sm text-gray-500">
                      对应章节：1-3章
                    </div>
                  </div>
                </div>

                <div className="p-5 bg-green-50 rounded-lg border border-green-200">
                  <h4 className="text-lg font-semibold text-green-800 mb-3">承 - 发展</h4>
                  <p className="text-green-700 mb-3">
                    故事情节的展开，冲突逐渐加深，角色关系发展，铺垫后续转折。
                  </p>
                  <div className="bg-white p-4 rounded border border-green-100">
                    <textarea
                      className="w-full h-24 p-3 border border-gray-200 rounded-lg resize-none focus:ring-2 focus:ring-green-500"
                      placeholder="描述故事的发展..."
                    />
                    <div className="mt-2 text-sm text-gray-500">
                      对应章节：4-10章
                    </div>
                  </div>
                </div>

                <div className="p-5 bg-yellow-50 rounded-lg border border-yellow-200">
                  <h4 className="text-lg font-semibold text-yellow-800 mb-3">转 - 转折</h4>
                  <p className="text-yellow-700 mb-3">
                    故事的关键转折点，出现意外事件或重大变化，推动情节向高潮发展。
                  </p>
                  <div className="bg-white p-4 rounded border border-yellow-100">
                    <textarea
                      className="w-full h-24 p-3 border border-gray-200 rounded-lg resize-none focus:ring-2 focus:ring-yellow-500"
                      placeholder="描述故事的转折..."
                    />
                    <div className="mt-2 text-sm text-gray-500">
                      对应章节：11-15章
                    </div>
                  </div>
                </div>

                <div className="p-5 bg-red-50 rounded-lg border border-red-200">
                  <h4 className="text-lg font-semibold text-red-800 mb-3">合 - 结局</h4>
                  <p className="text-red-700 mb-3">
                    故事的高潮与结局，冲突解决，角色命运揭晓，主题升华。
                  </p>
                  <div className="bg-white p-4 rounded border border-red-100">
                    <textarea
                      className="w-full h-24 p-3 border border-gray-200 rounded-lg resize-none focus:ring-2 focus:ring-red-500"
                      placeholder="描述故事的结局..."
                    />
                    <div className="mt-2 text-sm text-gray-500">
                      对应章节：16-20章
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-6 flex justify-end space-x-3">
                <button
                  onClick={() => setShowStructureModal(false)}
                  className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                >
                  关闭
                </button>
                <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                  保存结构
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
