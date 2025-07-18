import React, { useState, useEffect } from 'react';
import CharacterSystem from './CharacterSystem';
import PlotPlanning from './PlotPlanning';

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: any;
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
              className={`w-full text-left p-3 rounded-lg transition-colors ${
                activeSection === section.id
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
                      value={novelData.title}
                      onChange={(e) => setNovelData({...novelData, title: e.target.value})}
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      类型
                    </label>
                    <select className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500">
                      <option>玄幻</option>
                      <option>都市</option>
                      <option>历史</option>
                      <option>科幻</option>
                    </select>
                  </div>
                </div>

                <div className="mt-6">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    故事简介
                  </label>
                  <textarea
                    value={novelData.high_level_concept}
                    onChange={(e) => setNovelData({...novelData, high_level_concept: e.target.value})}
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
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    世界背景
                  </label>
                  <textarea
                    value={novelData.config?.world_background || ''}
                    onChange={(e) => setNovelData({
                      ...novelData, 
                      config: {...novelData.config, world_background: e.target.value}
                    })}
                    className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                    placeholder="描述故事发生的世界背景..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    力量体系
                  </label>
                  <textarea
                    value={novelData.config?.power_system || ''}
                    onChange={(e) => setNovelData({
                      ...novelData, 
                      config: {...novelData.config, power_system: e.target.value}
                    })}
                    className="w-full h-24 p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500"
                    placeholder="描述世界中的力量体系、等级划分..."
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
