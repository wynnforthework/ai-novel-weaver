import React, { useState, useEffect } from 'react';
import CharacterSystem from './CharacterSystem';
import PlotPlanning from './PlotPlanning';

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
}

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: any;
  volumes: Volume[];
}

interface NovelDesignCenterProps {
  novel: Novel;
  onNovelUpdate: () => void;
}

export default function NovelDesignCenter({ novel, onNovelUpdate }: NovelDesignCenterProps) {
  const [activeSection, setActiveSection] = useState('basic');
  const [novelData, setNovelData] = useState(novel);
  const [isLoading, setIsLoading] = useState(false);

  // 当传入的novel发生变化时，更新本地状态
  useEffect(() => {
    setNovelData(novel);
  }, [novel]);

  const sections = [
    { id: 'basic', name: '基本信息', icon: '📝' },
    { id: 'worldview', name: '世界观设定', icon: '🌍' },
    { id: 'characters', name: '角色系统', icon: '👥' },
    { id: 'plot', name: '情节规划', icon: '📊' }
  ];

  const handleSave = async (section: string, data: any) => {
    setIsLoading(true);
    try {
      const response = await fetch(`/api/v1/novels/${novel.id}/${section}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });

      if (!response.ok) {
        throw new Error('Failed to save');
      }

      onNovelUpdate();
    } catch (error) {
      console.error('Error saving:', error);
      alert('保存失败，请重试');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-2xl font-bold text-gray-800">小说设计中心</h3>
        <button
          onClick={() => handleSave(activeSection, novelData)}
          disabled={isLoading}
          className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400"
        >
          {isLoading ? '保存中...' : '保存'}
        </button>
      </div>

      <div className="flex space-x-6">
        {/* 左侧导航 */}
        <div className="w-64 space-y-2">
          {sections.map((section) => (
            <button
              key={section.id}
              onClick={() => setActiveSection(section.id)}
              className={`w-full text-left p-3 rounded-lg transition-colors ${activeSection === section.id
                  ? 'bg-blue-50 border border-blue-200 text-blue-700'
                  : 'hover:bg-gray-50 text-gray-700'
                }`}
            >
              <div className="flex items-center space-x-3">
                <span className="text-lg">{section.icon}</span>
                <span className="font-medium">{section.name}</span>
              </div>
            </button>
          ))}
        </div>

        {/* 右侧内容区 */}
        <div className="flex-1">
          {activeSection === 'basic' && (
            <div className="space-y-6">
              <div className="bg-white rounded-lg border border-gray-200 p-6">
                <h4 className="text-lg font-semibold text-gray-800 mb-4">基本信息</h4>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      书名
                    </label>
                    <input
                      type="text"
                      value={novelData.config?.novel_config?.basic_settings?.title || novelData.title}
                      onChange={(e) => setNovelData({
                        ...novelData,
                        title: e.target.value,
                        config: {
                          ...novelData.config,
                          novel_config: {
                            ...novelData.config?.novel_config,
                            basic_settings: {
                              ...novelData.config?.novel_config?.basic_settings,
                              title: e.target.value
                            }
                          }
                        }
                      })}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      写作风格
                    </label>
                    <input
                      type="text"
                      value={novelData.config?.novel_config?.basic_settings?.writing_style || ''}
                      onChange={(e) => setNovelData({
                        ...novelData,
                        config: {
                          ...novelData.config,
                          novel_config: {
                            ...novelData.config?.novel_config,
                            basic_settings: {
                              ...novelData.config?.novel_config?.basic_settings,
                              writing_style: e.target.value
                            }
                          }
                        }
                      })}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="如：现代小说、古典文学、网络小说等..."
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      叙述视角
                    </label>
                    <select
                      value={novelData.config?.novel_config?.basic_settings?.narrative_perspective || ''}
                      onChange={(e) => setNovelData({
                        ...novelData,
                        config: {
                          ...novelData.config,
                          novel_config: {
                            ...novelData.config?.novel_config,
                            basic_settings: {
                              ...novelData.config?.novel_config?.basic_settings,
                              narrative_perspective: e.target.value
                            }
                          }
                        }
                      })}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="">请选择</option>
                      <option value="第一人称">第一人称</option>
                      <option value="第三人称">第三人称</option>
                      <option value="全知视角">全知视角</option>
                      <option value="多视角">多视角</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      中心主题
                    </label>
                    <input
                      type="text"
                      value={novelData.config?.novel_config?.basic_settings?.central_theme || ''}
                      onChange={(e) => setNovelData({
                        ...novelData,
                        config: {
                          ...novelData.config,
                          novel_config: {
                            ...novelData.config?.novel_config,
                            basic_settings: {
                              ...novelData.config?.novel_config?.basic_settings,
                              central_theme: e.target.value
                            }
                          }
                        }
                      })}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="如：成长、爱情、正义、复仇等..."
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      目标字数
                    </label>
                    <input
                      type="number"
                      value={novelData.config?.novel_config?.basic_settings?.total_word_count || ''}
                      onChange={(e) => setNovelData({
                        ...novelData,
                        config: {
                          ...novelData.config,
                          novel_config: {
                            ...novelData.config?.novel_config,
                            basic_settings: {
                              ...novelData.config?.novel_config?.basic_settings,
                              total_word_count: parseInt(e.target.value) || 0
                            }
                          }
                        }
                      })}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="总字数目标"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      章节字数
                    </label>
                    <input
                      type="number"
                      value={novelData.config?.novel_config?.basic_settings?.chapter_word_count || ''}
                      onChange={(e) => setNovelData({
                        ...novelData,
                        config: {
                          ...novelData.config,
                          novel_config: {
                            ...novelData.config?.novel_config,
                            basic_settings: {
                              ...novelData.config?.novel_config?.basic_settings,
                              chapter_word_count: parseInt(e.target.value) || 0
                            }
                          }
                        }
                      })}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="每章平均字数"
                    />
                  </div>
                </div>

                <div className="mt-6">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    故事简介
                  </label>
                  <textarea
                    value={novelData.high_level_concept}
                    onChange={(e) => setNovelData({ ...novelData, high_level_concept: e.target.value })}
                    className="w-full h-32 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>

                <button className="mt-4 px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700">
                  🤖 AI优化简介
                </button>
              </div>
            </div>
          )}

          {activeSection === 'worldview' && (
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h4 className="text-lg font-semibold text-gray-800 mb-4">世界观设定</h4>
              <p className="text-gray-600 mb-4">构建您故事世界的规则、背景和设定</p>

              <div className="space-y-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    时代设定
                  </label>
                  <input
                    type="text"
                    value={novelData.config?.novel_config?.world_building?.era_setting || ''}
                    onChange={(e) => setNovelData({
                      ...novelData,
                      config: {
                        ...novelData.config,
                        novel_config: {
                          ...novelData.config?.novel_config,
                          world_building: {
                            ...novelData.config?.novel_config?.world_building,
                            era_setting: e.target.value
                          }
                        }
                      }
                    })}
                    className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="如：现代、古代、未来、架空等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    社会结构
                  </label>
                  <textarea
                    value={novelData.config?.novel_config?.world_building?.social_structure || ''}
                    onChange={(e) => setNovelData({
                      ...novelData,
                      config: {
                        ...novelData.config,
                        novel_config: {
                          ...novelData.config?.novel_config,
                          world_building: {
                            ...novelData.config?.novel_config?.world_building,
                            social_structure: e.target.value
                          }
                        }
                      }
                    })}
                    className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                    placeholder="描述社会制度、阶级结构、政治体系等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    力量体系
                  </label>
                  <textarea
                    value={typeof novelData.config?.novel_config?.world_building?.power_system === 'object'
                      ? JSON.stringify(novelData.config.novel_config.world_building.power_system, null, 2)
                      : novelData.config?.novel_config?.world_building?.power_system || ''}
                    onChange={(e) => {
                      let powerSystem = e.target.value;
                      try {
                        // 尝试解析为JSON对象
                        powerSystem = JSON.parse(e.target.value);
                      } catch {
                        // 如果不是有效JSON，保持为字符串
                      }
                      setNovelData({
                        ...novelData,
                        config: {
                          ...novelData.config,
                          novel_config: {
                            ...novelData.config?.novel_config,
                            world_building: {
                              ...novelData.config?.novel_config?.world_building,
                              power_system: powerSystem
                            }
                          }
                        }
                      });
                    }}
                    className="w-full h-32 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 font-mono text-sm"
                    placeholder="描述世界中的力量体系、等级划分、能力设定等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    特殊规则
                  </label>
                  <textarea
                    value={Array.isArray(novelData.config?.novel_config?.world_building?.special_rules)
                      ? novelData.config.novel_config.world_building.special_rules.join('\n')
                      : novelData.config?.novel_config?.world_building?.special_rules || ''}
                    onChange={(e) => setNovelData({
                      ...novelData,
                      config: {
                        ...novelData.config,
                        novel_config: {
                          ...novelData.config?.novel_config,
                          world_building: {
                            ...novelData.config?.novel_config?.world_building,
                            special_rules: e.target.value.split('\n').filter(rule => rule.trim())
                          }
                        }
                      }
                    })}
                    className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                    placeholder="每行一个特殊规则，如：魔法存在、科技限制等..."
                  />
                </div>

                <button className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700">
                  🤖 AI辅助构建世界观
                </button>
              </div>
            </div>
          )}

          {activeSection === 'characters' && (
            <CharacterSystem novel={novel} onUpdate={onNovelUpdate} />
          )}

          {activeSection === 'plot' && (
            <PlotPlanning novel={novel} onUpdate={onNovelUpdate} />
          )}
        </div>
      </div>
    </div>
  );
}
