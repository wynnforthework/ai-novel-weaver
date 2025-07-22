import React, { useState, useEffect } from 'react';
import { apiGet } from '../../../lib/api-config';

interface Character {
  id: number;
  name: string;
  role: 'protagonist' | 'supporting' | 'antagonist';
  description: string;
  traits: string[];
  background: string;
  relationships: { characterId: number; type: string; description: string }[];
  imageUrl?: string;
}

interface Novel {
  id: number;
  title: string;
  config?: any;
}

interface CharacterSystemProps {
  novel: Novel;
  onUpdate: () => void;
}

export default function CharacterSystem({ novel, onUpdate }: CharacterSystemProps) {
  const [characters, setCharacters] = useState<Character[]>([]);
  const [viewMode, setViewMode] = useState<'table' | 'detail'>('table');
  const [selectedCharacter, setSelectedCharacter] = useState<Character | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [showAddModal, setShowAddModal] = useState(false);
  const [showRelationshipModal, setShowRelationshipModal] = useState(false);
  const [filter, setFilter] = useState<'all' | 'protagonist' | 'supporting' | 'antagonist'>('all');

  // 加载角色数据
  useEffect(() => {
    fetchCharacters();
  }, [novel.id]);

  const fetchCharacters = async () => {
    setIsLoading(true);
    try {
      // 1. 首先尝试从智能体数据获取角色信息
      try {
        const agentData = await apiGet(`/api/v1/novels/${novel.id}/agent-data`);
        const characterAgentData = agentData.agent_data?.character?.character_profile;

        if (characterAgentData && Object.keys(characterAgentData).length > 0) {
          console.log('Found characters in agent data:', characterAgentData);

          const convertedCharacters: Character[] = [];
          Object.entries(characterAgentData).forEach(([characterName, characterInfo]: [string, any], index) => {
            const info = characterInfo.content || characterInfo;
            convertedCharacters.push({
              id: index + 1,
              name: characterName,
              role: info.role || 'supporting',
              description: info.description || '',
              traits: info.personality_traits || info.traits || [],
              background: info.background || '',
              relationships: []
            });
          });

          setCharacters(convertedCharacters);
          return;
        }
      } catch (error) {
        console.log('No agent character data found, trying novel config...');
      }

      // 2. 尝试从novel.config.novel_config.characters获取数据
      const novelConfigCharacters = novel.config?.novel_config?.characters;
      if (novelConfigCharacters) {
        console.log('Found characters in novel config:', novelConfigCharacters);

        const convertedCharacters: Character[] = [];

        // 处理主角
        if (novelConfigCharacters.protagonist) {
          convertedCharacters.push({
            id: 1,
            name: novelConfigCharacters.protagonist.name || '主角',
            role: 'protagonist',
            description: novelConfigCharacters.protagonist.description || '',
            traits: novelConfigCharacters.protagonist.personality_traits || [],
            background: novelConfigCharacters.protagonist.background || '',
            relationships: []
          });
        }

        // 处理反派角色
        if (Array.isArray(novelConfigCharacters.antagonists)) {
          novelConfigCharacters.antagonists.forEach((antagonist: any, index: number) => {
            convertedCharacters.push({
              id: index + 10,
              name: antagonist.name || `反派${index + 1}`,
              role: 'antagonist',
              description: antagonist.description || '',
              traits: antagonist.personality_traits || [],
              background: antagonist.background || '',
              relationships: []
            });
          });
        }

        // 处理配角
        if (Array.isArray(novelConfigCharacters.supporting_characters)) {
          novelConfigCharacters.supporting_characters.forEach((supporting: any, index: number) => {
            convertedCharacters.push({
              id: index + 100,
              name: supporting.name || `配角${index + 1}`,
              role: 'supporting',
              description: supporting.description || '',
              traits: supporting.personality_traits || [],
              background: supporting.background || '',
              relationships: []
            });
          });
        }

        setCharacters(convertedCharacters);
        return;
      }

      // 3. 如果都没有，尝试从API获取
      const charactersData = await apiGet(`/api/v1/novels/${novel.id}/characters`);

      if (Array.isArray(charactersData)) {
        setCharacters(charactersData);
      } else if (charactersData && Array.isArray(charactersData.characters)) {
        setCharacters(charactersData.characters);
      } else {
        console.warn('No character data found, showing empty state');
        setCharacters([]);
      }
    } catch (error) {
      console.error('Failed to fetch characters:', error);
      setCharacters([]);
    } finally {
      setIsLoading(false);
    }
  };

  // 过滤角色
  const filteredCharacters = Array.isArray(characters) ? characters.filter(character => {
    if (filter === 'all') return true;
    return character.role === filter;
  }) : [];

  // 角色类型标签
  const getRoleLabel = (role: string) => {
    switch (role) {
      case 'protagonist':
        return { label: '主角', color: 'bg-blue-100 text-blue-800' };
      case 'supporting':
        return { label: '配角', color: 'bg-green-100 text-green-800' };
      case 'antagonist':
        return { label: '反派', color: 'bg-red-100 text-red-800' };
      default:
        return { label: '其他', color: 'bg-gray-100 text-gray-800' };
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-2xl font-bold text-gray-800">角色系统与资料管理</h3>
        <div className="flex space-x-3">
          <div className="flex border border-gray-300 rounded-lg">
            <button
              onClick={() => setViewMode('table')}
              className={`px-3 py-1 text-sm ${
                viewMode === 'table' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              表格视图
            </button>
            <button
              onClick={() => setViewMode('detail')}
              className={`px-3 py-1 text-sm ${
                viewMode === 'detail' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              详情视图
            </button>
          </div>
          <button
            onClick={() => window.open(`/novels/${novel.id}/characters/profiles`, '_blank')}
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
            title="查看角色资料详情"
          >
            📋 角色资料
          </button>
          <button
            onClick={() => setShowAddModal(true)}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            + 添加角色
          </button>
        </div>
      </div>

      {/* 过滤器 */}
      <div className="mb-6">
        <div className="flex space-x-2">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg ${
              filter === 'all'
                ? 'bg-gray-200 text-gray-800'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            全部
          </button>
          <button
            onClick={() => setFilter('protagonist')}
            className={`px-4 py-2 rounded-lg ${
              filter === 'protagonist'
                ? 'bg-blue-200 text-blue-800'
                : 'bg-blue-50 text-blue-600 hover:bg-blue-100'
            }`}
          >
            主角
          </button>
          <button
            onClick={() => setFilter('supporting')}
            className={`px-4 py-2 rounded-lg ${
              filter === 'supporting'
                ? 'bg-green-200 text-green-800'
                : 'bg-green-50 text-green-600 hover:bg-green-100'
            }`}
          >
            配角
          </button>
          <button
            onClick={() => setFilter('antagonist')}
            className={`px-4 py-2 rounded-lg ${
              filter === 'antagonist'
                ? 'bg-red-200 text-red-800'
                : 'bg-red-50 text-red-600 hover:bg-red-100'
            }`}
          >
            反派
          </button>
        </div>
      </div>

      {/* 加载状态 */}
      {isLoading ? (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">加载角色数据...</p>
        </div>
      ) : (
        <>
          {/* 表格视图 */}
          {viewMode === 'table' && (
            <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      角色
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      类型
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      描述
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      特质
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      操作
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {filteredCharacters.map((character) => {
                    const roleInfo = getRoleLabel(character.role);
                    return (
                      <tr key={character.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            {character.imageUrl && (
                              <div className="flex-shrink-0 h-10 w-10 mr-3">
                                <img
                                  className="h-10 w-10 rounded-full object-cover"
                                  src={character.imageUrl}
                                  alt={character.name}
                                />
                              </div>
                            )}
                            <div>
                              <div className="text-sm font-medium text-gray-900">
                                {character.name}
                              </div>
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 py-1 text-xs rounded ${roleInfo.color}`}>
                            {roleInfo.label}
                          </span>
                        </td>
                        <td className="px-6 py-4">
                          <div className="text-sm text-gray-900 line-clamp-2">
                            {character.description}
                          </div>
                        </td>
                        <td className="px-6 py-4">
                          <div className="flex flex-wrap gap-1">
                            {character.traits.slice(0, 3).map((trait, index) => (
                              <span
                                key={index}
                                className="px-2 py-1 text-xs bg-gray-100 text-gray-800 rounded"
                              >
                                {trait}
                              </span>
                            ))}
                            {character.traits.length > 3 && (
                              <span className="px-2 py-1 text-xs bg-gray-100 text-gray-800 rounded">
                                +{character.traits.length - 3}
                              </span>
                            )}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm">
                          <button
                            onClick={() => setSelectedCharacter(character)}
                            className="text-blue-600 hover:text-blue-900 mr-3"
                          >
                            查看
                          </button>
                          <button
                            onClick={() => {
                              setSelectedCharacter(character);
                              setShowRelationshipModal(true);
                            }}
                            className="text-purple-600 hover:text-purple-900"
                          >
                            关系
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}

          {/* 详情视图 */}
          {viewMode === 'detail' && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {filteredCharacters.map((character) => {
                const roleInfo = getRoleLabel(character.role);
                return (
                  <div
                    key={character.id}
                    className="bg-white rounded-lg border border-gray-200 overflow-hidden hover:shadow-md transition-shadow"
                  >
                    <div className="p-6">
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center">
                          {character.imageUrl && (
                            <div className="flex-shrink-0 h-12 w-12 mr-3">
                              <img
                                className="h-12 w-12 rounded-full object-cover"
                                src={character.imageUrl}
                                alt={character.name}
                              />
                            </div>
                          )}
                          <div>
                            <h4 className="text-lg font-semibold text-gray-900">
                              {character.name}
                            </h4>
                            <span className={`px-2 py-1 text-xs rounded ${roleInfo.color}`}>
                              {roleInfo.label}
                            </span>
                          </div>
                        </div>
                        <button
                          onClick={() => {
                            setSelectedCharacter(character);
                            setShowRelationshipModal(true);
                          }}
                          className="text-purple-600 hover:text-purple-900 text-sm"
                        >
                          查看关系
                        </button>
                      </div>

                      <p className="text-gray-600 mb-4">{character.description}</p>

                      <div className="mb-4">
                        <h5 className="text-sm font-medium text-gray-700 mb-2">特质</h5>
                        <div className="flex flex-wrap gap-1">
                          {character.traits.map((trait, index) => (
                            <span
                              key={index}
                              className="px-2 py-1 text-xs bg-gray-100 text-gray-800 rounded"
                            >
                              {trait}
                            </span>
                          ))}
                        </div>
                      </div>

                      <div>
                        <h5 className="text-sm font-medium text-gray-700 mb-2">背景</h5>
                        <p className="text-sm text-gray-600 line-clamp-3">
                          {character.background}
                        </p>
                      </div>

                      <div className="mt-4 pt-4 border-t border-gray-100 flex justify-end">
                        <button
                          onClick={() => setSelectedCharacter(character)}
                          className="text-blue-600 hover:text-blue-900 text-sm"
                        >
                          查看详情
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </>
      )}

      {/* 角色关系可视化 - 简单提示 */}
      <div className="mt-8 p-6 bg-blue-50 rounded-lg border border-blue-200">
        <div className="flex items-center justify-between mb-4">
          <h4 className="text-lg font-semibold text-blue-800">角色关系可视化</h4>
          <button className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700">
            查看完整关系图
          </button>
        </div>
        <p className="text-blue-700 mb-4">
          角色关系图可以帮助您理清故事中各个角色之间的复杂关系，点击上方按钮查看交互式关系图。
        </p>
        <div className="bg-white p-4 rounded border border-blue-100 text-center">
          <p className="text-gray-500">角色关系图将在此处显示</p>
          <p className="text-sm text-gray-400 mt-2">
            (此处应显示基于D3.js或其他可视化库的关系图)
          </p>
        </div>
      </div>

      {/* 角色详情模态框 */}
      {selectedCharacter && !showRelationshipModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center">
                  {selectedCharacter.imageUrl && (
                    <div className="flex-shrink-0 h-16 w-16 mr-4">
                      <img
                        className="h-16 w-16 rounded-full object-cover"
                        src={selectedCharacter.imageUrl}
                        alt={selectedCharacter.name}
                      />
                    </div>
                  )}
                  <div>
                    <h3 className="text-2xl font-bold text-gray-900">
                      {selectedCharacter.name}
                    </h3>
                    <div className="flex items-center mt-1">
                      {getRoleLabel(selectedCharacter.role).label}
                    </div>
                  </div>
                </div>
                <button
                  onClick={() => setSelectedCharacter(null)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ✕
                </button>
              </div>

              <div className="space-y-6">
                <div>
                  <h4 className="text-lg font-semibold text-gray-800 mb-2">描述</h4>
                  <p className="text-gray-600">{selectedCharacter.description}</p>
                </div>

                <div>
                  <h4 className="text-lg font-semibold text-gray-800 mb-2">特质</h4>
                  <div className="flex flex-wrap gap-2">
                    {selectedCharacter.traits.map((trait, index) => (
                      <span
                        key={index}
                        className="px-3 py-1 bg-gray-100 text-gray-800 rounded-full"
                      >
                        {trait}
                      </span>
                    ))}
                  </div>
                </div>

                <div>
                  <h4 className="text-lg font-semibold text-gray-800 mb-2">背景故事</h4>
                  <p className="text-gray-600 whitespace-pre-wrap">
                    {selectedCharacter.background}
                  </p>
                </div>

                <div>
                  <h4 className="text-lg font-semibold text-gray-800 mb-2">关系</h4>
                  <div className="space-y-2">
                    {selectedCharacter.relationships.map((rel, index) => {
                      const relatedCharacter = characters.find(c => c.id === rel.characterId);
                      return (
                        <div
                          key={index}
                          className="p-3 bg-gray-50 rounded-lg border border-gray-200"
                        >
                          <div className="flex items-center justify-between">
                            <div className="flex items-center">
                              {relatedCharacter?.imageUrl && (
                                <div className="flex-shrink-0 h-8 w-8 mr-3">
                                  <img
                                    className="h-8 w-8 rounded-full object-cover"
                                    src={relatedCharacter.imageUrl}
                                    alt={relatedCharacter.name}
                                  />
                                </div>
                              )}
                              <div>
                                <div className="font-medium">
                                  {relatedCharacter?.name || `角色 #${rel.characterId}`}
                                </div>
                                <div className="text-sm text-gray-500">{rel.type}</div>
                              </div>
                            </div>
                            <span className="text-sm text-gray-500">{rel.description}</span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>

              <div className="mt-8 pt-4 border-t border-gray-200 flex justify-end space-x-3">
                <button
                  onClick={() => setSelectedCharacter(null)}
                  className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                >
                  关闭
                </button>
                <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                  编辑角色
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 角色关系模态框 */}
      {selectedCharacter && showRelationshipModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-bold text-gray-900">
                  {selectedCharacter.name} 的人物关系
                </h3>
                <button
                  onClick={() => {
                    setShowRelationshipModal(false);
                    setSelectedCharacter(null);
                  }}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ✕
                </button>
              </div>

              <div className="bg-gray-50 p-8 rounded-lg border border-gray-200 mb-6">
                <div className="text-center">
                  <p className="text-gray-500 mb-4">
                    此处应显示基于D3.js或其他可视化库的关系图
                  </p>
                  <div className="w-full h-64 bg-white rounded border border-gray-200 flex items-center justify-center">
                    <div className="text-gray-400">角色关系图</div>
                  </div>
                </div>
              </div>

              <div className="space-y-4">
                <h4 className="font-semibold text-gray-800">关系列表</h4>
                {selectedCharacter.relationships.map((rel, index) => {
                  const relatedCharacter = characters.find(c => c.id === rel.characterId);
                  return (
                    <div
                      key={index}
                      className="p-4 bg-white rounded-lg border border-gray-200 flex items-center justify-between"
                    >
                      <div className="flex items-center">
                        {relatedCharacter?.imageUrl && (
                          <div className="flex-shrink-0 h-10 w-10 mr-4">
                            <img
                              className="h-10 w-10 rounded-full object-cover"
                              src={relatedCharacter.imageUrl}
                              alt={relatedCharacter.name}
                            />
                          </div>
                        )}
                        <div>
                          <div className="font-medium">
                            {relatedCharacter?.name || `角色 #${rel.characterId}`}
                          </div>
                          <div className="text-sm text-gray-500">{rel.type}</div>
                        </div>
                      </div>
                      <div className="text-sm text-gray-600 max-w-md">
                        {rel.description}
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="mt-6 flex justify-end space-x-3">
                <button
                  onClick={() => {
                    setShowRelationshipModal(false);
                    setSelectedCharacter(null);
                  }}
                  className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                >
                  关闭
                </button>
                <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                  编辑关系
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
