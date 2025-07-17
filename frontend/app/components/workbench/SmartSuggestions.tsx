import React, { useState, useEffect } from 'react';

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
}

interface Chapter {
  id: number;
  title: string;
  content: string;
  summary: string;
}

interface SmartSuggestionsProps {
  novel: Novel;
  currentChapter?: Chapter | null;
  currentStage: string;
}

interface Suggestion {
  id: string;
  type: 'tip' | 'warning' | 'idea' | 'improvement';
  title: string;
  content: string;
  action?: {
    label: string;
    onClick: () => void;
  };
}

export default function SmartSuggestions({ 
  novel, 
  currentChapter, 
  currentStage 
}: SmartSuggestionsProps) {
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  // 根据当前状态生成建议
  useEffect(() => {
    generateSuggestions();
  }, [novel, currentChapter, currentStage]);

  const generateSuggestions = async () => {
    setIsLoading(true);
    
    // 模拟AI生成建议的过程
    setTimeout(() => {
      const newSuggestions: Suggestion[] = [];

      // 根据创作阶段提供不同建议
      switch (currentStage) {
        case 'idea_incubation':
          newSuggestions.push({
            id: 'idea-1',
            type: 'tip',
            title: '创意扩展建议',
            content: '尝试从不同角度思考您的想法：如果主角是反派会怎样？如果故事发生在未来会如何？',
            action: {
              label: '获取更多创意',
              onClick: () => console.log('Generate more ideas')
            }
          });
          break;

        case 'novel_design':
          newSuggestions.push({
            id: 'design-1',
            type: 'improvement',
            title: '角色设定完善',
            content: '建议为主要角色添加更多背景故事和性格特点，这将让故事更加生动。',
          });
          break;

        case 'content_creation':
          if (currentChapter) {
            if (!currentChapter.content) {
              newSuggestions.push({
                id: 'content-1',
                type: 'tip',
                title: '开始创作',
                content: '可以先从章节大纲开始，然后逐步扩展为完整内容。',
                action: {
                  label: '生成章纲',
                  onClick: () => console.log('Generate outline')
                }
              });
            } else if (currentChapter.content.length < 500) {
              newSuggestions.push({
                id: 'content-2',
                type: 'warning',
                title: '内容较短',
                content: '当前章节内容较短，建议增加更多细节描写或对话。',
                action: {
                  label: '扩展内容',
                  onClick: () => console.log('Expand content')
                }
              });
            }
          }
          break;
      }

      // 通用建议
      newSuggestions.push({
        id: 'general-1',
        type: 'idea',
        title: '创作灵感',
        content: '今日写作提示：尝试在对话中透露角色的内心想法，而不是直接描述。',
      });

      setSuggestions(newSuggestions);
      setIsLoading(false);
    }, 1000);
  };

  const getSuggestionIcon = (type: string) => {
    switch (type) {
      case 'tip': return '💡';
      case 'warning': return '⚠️';
      case 'idea': return '🌟';
      case 'improvement': return '🔧';
      default: return '💭';
    }
  };

  const getSuggestionColor = (type: string) => {
    switch (type) {
      case 'tip': return 'bg-blue-50 border-blue-200 text-blue-800';
      case 'warning': return 'bg-yellow-50 border-yellow-200 text-yellow-800';
      case 'idea': return 'bg-purple-50 border-purple-200 text-purple-800';
      case 'improvement': return 'bg-green-50 border-green-200 text-green-800';
      default: return 'bg-gray-50 border-gray-200 text-gray-800';
    }
  };

  return (
    <div className="p-4">
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-sm font-medium text-gray-700">智能建议</h4>
        <button
          onClick={generateSuggestions}
          disabled={isLoading}
          className="text-xs text-blue-600 hover:text-blue-800 disabled:text-gray-400"
        >
          {isLoading ? '生成中...' : '刷新'}
        </button>
      </div>

      {isLoading ? (
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
        </div>
      ) : (
        <div className="space-y-3">
          {suggestions.length === 0 ? (
            <div className="text-center py-6 text-gray-500 text-sm">
              <p>暂无建议</p>
              <p className="mt-1">继续创作以获取更多提示</p>
            </div>
          ) : (
            suggestions.map((suggestion) => (
              <div
                key={suggestion.id}
                className={`p-3 rounded-lg border ${getSuggestionColor(suggestion.type)}`}
              >
                <div className="flex items-start space-x-2">
                  <span className="text-lg flex-shrink-0">
                    {getSuggestionIcon(suggestion.type)}
                  </span>
                  <div className="flex-1">
                    <h5 className="font-medium text-sm mb-1">
                      {suggestion.title}
                    </h5>
                    <p className="text-xs leading-relaxed">
                      {suggestion.content}
                    </p>
                    {suggestion.action && (
                      <button
                        onClick={suggestion.action.onClick}
                        className="mt-2 text-xs bg-white bg-opacity-50 hover:bg-opacity-75 px-2 py-1 rounded border transition-colors"
                      >
                        {suggestion.action.label}
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
