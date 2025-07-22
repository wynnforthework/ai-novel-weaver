import React, { useState, useEffect } from 'react';
import CharacterSystem from './CharacterSystem';
import PlotPlanning from './PlotPlanning';
import AgentDataViewer from './AgentDataViewer';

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
    // 如果theme字段有数据但high_level_concept为默认值，则更新high_level_concept
    const theme = novel.config?.novel_config?.basic_settings?.theme;
    if (theme && (novel.high_level_concept === '未知主题' || !novel.high_level_concept)) {
      setNovelData({
        ...novel,
        high_level_concept: theme
      });
    } else {
      setNovelData(novel);
    }

    // 调试：打印小说配置数据结构
    console.log('Novel data structure:', novel);
    console.log('Novel config:', novel.config);
    if (novel.config?.novel_config) {
      console.log('Novel config structure:', novel.config.novel_config);
    }
  }, [novel]);

  // 安全获取配置数据的辅助函数
  const getConfigValue = (path: string, defaultValue: any = '') => {
    const pathArray = path.split('.');
    let current = novelData.config;

    for (const key of pathArray) {
      if (current && typeof current === 'object' && key in current) {
        current = current[key];
      } else {
        return defaultValue;
      }
    }

    return current || defaultValue;
  };

  // 安全设置配置数据的辅助函数
  const setConfigValue = (path: string, value: any) => {
    const pathArray = path.split('.');
    const newConfig = { ...novelData.config };
    let current = newConfig;

    // 确保路径上的所有对象都存在
    for (let i = 0; i < pathArray.length - 1; i++) {
      const key = pathArray[i];
      if (!current[key] || typeof current[key] !== 'object') {
        current[key] = {};
      }
      current = current[key];
    }

    // 设置最终值
    current[pathArray[pathArray.length - 1]] = value;

    setNovelData({
      ...novelData,
      config: newConfig
    });
  };

  const sections = [
    { id: 'basic', name: '基本信息', icon: '📝' },
    { id: 'worldview', name: '世界观设定', icon: '🌍' },
    { id: 'characters', name: '角色系统', icon: '👥' },
    { id: 'plot', name: '情节规划', icon: '📊' },
    { id: 'agents', name: '智能体数据', icon: '🤖' },
    { id: 'debug', name: '数据调试', icon: '🔍' }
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
                      value={getConfigValue('novel_config.basic_settings.title') || novelData.title}
                      onChange={(e) => {
                        setConfigValue('novel_config.basic_settings.title', e.target.value);
                        setNovelData({ ...novelData, title: e.target.value });
                      }}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      写作风格
                    </label>
                    <input
                      type="text"
                      value={getConfigValue('novel_config.basic_settings.genre')}
                      onChange={(e) => setConfigValue('novel_config.basic_settings.genre', e.target.value)}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="如：现实、奇幻、科幻、悬疑等..."
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      叙述视角
                    </label>
                    <select
                      value={(() => {
                        const style = getConfigValue('novel_config.basic_settings.style');
                        // 处理"第三人称叙述"到"第三人称"的映射
                        if (style === '第三人称叙述') return '第三人称';
                        if (style === '第一人称叙述') return '第一人称';
                        return style || '';
                      })()}
                      onChange={(e) => {
                        // 保存时转换回完整格式
                        const fullStyle = e.target.value === '第三人称' ? '第三人称叙述' :
                                         e.target.value === '第一人称' ? '第一人称叙述' : e.target.value;
                        setConfigValue('novel_config.basic_settings.style', fullStyle);
                      }}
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
                      value={getConfigValue('novel_config.basic_settings.theme') || novelData.high_level_concept}
                      onChange={(e) => {
                        setConfigValue('novel_config.basic_settings.theme', e.target.value);
                        setNovelData({ ...novelData, high_level_concept: e.target.value });
                      }}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="如：成长、爱情、正义、复仇等..."
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      目标章数
                    </label>
                    <input
                      type="number"
                      value={novelData.config?.target_chapters || ''}
                      onChange={(e) => {
                        const chapters = parseInt(e.target.value) || 0;
                        setNovelData({
                          ...novelData,
                          config: {
                            ...novelData.config,
                            target_chapters: chapters
                          }
                        });
                      }}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      placeholder="如：50"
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
                    value={getConfigValue('novel_config.world_building.time_period')}
                    onChange={(e) => setConfigValue('novel_config.world_building.time_period', e.target.value)}
                    className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="如：现代、古代、未来、架空等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    地点设定
                  </label>
                  <input
                    type="text"
                    value={getConfigValue('novel_config.world_building.location')}
                    onChange={(e) => setConfigValue('novel_config.world_building.location', e.target.value)}
                    className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    placeholder="如：一线城市、古代王朝、异世界等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    世界观描述
                  </label>
                  <textarea
                    value={getConfigValue('novel_config.world_building.setting')}
                    onChange={(e) => setConfigValue('novel_config.world_building.setting', e.target.value)}
                    className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                    placeholder="描述故事发生的世界背景、环境特点等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    力量体系
                  </label>
                  <textarea
                    value={(() => {
                      const powerSystem = getConfigValue('novel_config.world_building.power_system');
                      return typeof powerSystem === 'object' && powerSystem !== null
                        ? JSON.stringify(powerSystem, null, 2)
                        : powerSystem || '';
                    })()}
                    onChange={(e) => {
                      let powerSystem = e.target.value;
                      try {
                        // 尝试解析为JSON对象
                        powerSystem = JSON.parse(e.target.value);
                      } catch {
                        // 如果不是有效JSON，保持为字符串
                      }
                      setConfigValue('novel_config.world_building.power_system', powerSystem);
                    }}
                    className="w-full h-32 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 font-mono text-sm"
                    placeholder="描述力量体系、等级划分、能力设定等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    社会结构
                  </label>
                  <textarea
                    value={getConfigValue('novel_config.world_building.social_structure')}
                    onChange={(e) => setConfigValue('novel_config.world_building.social_structure', e.target.value)}
                    className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                    placeholder="描述社会制度、阶级结构、政治体系等..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    特殊规则
                  </label>
                  <textarea
                    value={(() => {
                      const specialRules = getConfigValue('novel_config.world_building.special_rules');
                      return Array.isArray(specialRules)
                        ? specialRules.join('\n')
                        : specialRules || '';
                    })()}
                    onChange={(e) => {
                      const rules = e.target.value.split('\n').filter(rule => rule.trim());
                      setConfigValue('novel_config.world_building.special_rules', rules);
                    }}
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

          {activeSection === 'agents' && (
            <AgentDataViewer novel={novel} />
          )}

          {activeSection === 'debug' && (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">数据结构调试</h3>

              <div className="space-y-4">
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">完整小说数据结构</h4>
                  <pre className="bg-gray-100 p-4 rounded-lg text-xs overflow-auto max-h-96">
                    {JSON.stringify(novelData, null, 2)}
                  </pre>
                </div>

                <div>
                  <h4 className="font-medium text-gray-700 mb-2">配置数据 (config)</h4>
                  <pre className="bg-gray-100 p-4 rounded-lg text-xs overflow-auto max-h-96">
                    {JSON.stringify(novelData.config, null, 2)}
                  </pre>
                </div>

                {novelData.config?.novel_config && (
                  <div>
                    <h4 className="font-medium text-gray-700 mb-2">小说配置 (novel_config)</h4>
                    <pre className="bg-gray-100 p-4 rounded-lg text-xs overflow-auto max-h-96">
                      {JSON.stringify(novelData.config.novel_config, null, 2)}
                    </pre>
                  </div>
                )}

                <div>
                  <h4 className="font-medium text-gray-700 mb-2">测试配置值获取</h4>
                  <div className="bg-gray-100 p-4 rounded-lg text-sm space-y-2">
                    <div><strong>标题:</strong> {getConfigValue('novel_config.basic_settings.title') || '未找到'}</div>
                    <div><strong>写作风格(genre):</strong> {getConfigValue('novel_config.basic_settings.genre') || '未找到'}</div>
                    <div><strong>中心主题(theme):</strong> {getConfigValue('novel_config.basic_settings.theme') || '未找到'}</div>
                    <div><strong>叙述风格(style):</strong> {getConfigValue('novel_config.basic_settings.style') || '未找到'}</div>
                    <div><strong>时代设定:</strong> {getConfigValue('novel_config.world_building.time_period') || '未找到'}</div>
                    <div><strong>地点设定:</strong> {getConfigValue('novel_config.world_building.location') || '未找到'}</div>
                    <div><strong>世界观描述:</strong> {getConfigValue('novel_config.world_building.setting') || '未找到'}</div>
                    <div><strong>目标章数:</strong> {novelData.config?.target_chapters || '未找到'}</div>
                  </div>
                </div>

                <div>
                  <h4 className="font-medium text-gray-700 mb-2">数据路径测试</h4>
                  <div className="bg-gray-100 p-4 rounded-lg text-sm space-y-2">
                    <div><strong>config存在:</strong> {novelData.config ? '是' : '否'}</div>
                    <div><strong>novel_config存在:</strong> {novelData.config?.novel_config ? '是' : '否'}</div>
                    <div><strong>basic_settings存在:</strong> {novelData.config?.novel_config?.basic_settings ? '是' : '否'}</div>
                    <div><strong>world_building存在:</strong> {novelData.config?.novel_config?.world_building ? '是' : '否'}</div>
                    <div><strong>characters存在:</strong> {novelData.config?.novel_config?.characters ? '是' : '否'}</div>
                    <div><strong>plot_structure存在:</strong> {novelData.config?.novel_config?.plot_structure ? '是' : '否'}</div>
                  </div>
                </div>

                <div>
                  <h4 className="font-medium text-gray-700 mb-2">数据结构说明</h4>
                  <div className="bg-yellow-50 p-4 rounded-lg text-sm border border-yellow-200">
                    <p className="text-yellow-800">
                      <strong>注意：</strong> 配置数据中的 novel_config 字段包含了一键成书生成的详细小说配置，
                      这是正常的数据结构。config 是小说的技术配置，novel_config 是小说的内容配置。
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
