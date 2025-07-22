import React, { useState, useRef, useEffect } from 'react';

interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

interface ContentEditorProps {
  chapter: Chapter | null;
  chapters?: Chapter[];
  onChapterUpdate: (chapter: Chapter) => void;
  onChapterSelect?: (chapterId: number) => void;
  onChapterCreate?: (arcId: number) => void;
  onClose: () => void;
  isCreatingChapter?: boolean;
}

export default function ContentEditor({
  chapter,
  chapters = [],
  onChapterUpdate,
  onChapterSelect,
  onChapterCreate,
  onClose,
  isCreatingChapter = false
}: ContentEditorProps) {
  const [editMode, setEditMode] = useState<'split' | 'outline' | 'content' | 'immersive'>('split');
  const [content, setContent] = useState(chapter?.content || '');
  const [outline, setOutline] = useState(chapter?.summary || '');
  const [title, setTitle] = useState(chapter?.title || '');
  const [isAIAssisting, setIsAIAssisting] = useState(false);
  const [aiInstruction, setAiInstruction] = useState('');
  const [selectedText, setSelectedText] = useState('');
  const contentRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (chapter) {
      setContent(chapter.content || '');
      setOutline(chapter.summary || '');
      setTitle(chapter.title || '');
    }
  }, [chapter]);

  if (!chapter) {
    return (
      <div className="h-full p-6">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-2">内容创作</h2>
            <p className="text-gray-600">选择一个章节开始编辑，或创建新的章节</p>
          </div>

          {/* 章节选择器 */}
          {chapters.length > 0 && (
            <div className="mb-8">
              <h3 className="text-lg font-semibold mb-4">选择章节</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {chapters.map((ch) => (
                  <div
                    key={ch.id}
                    className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:shadow-md cursor-pointer transition-all"
                    onClick={() => onChapterSelect?.(ch.id)}
                  >
                    <h4 className="font-medium text-gray-800 mb-2">{ch.title}</h4>
                    <p className="text-sm text-gray-600 mb-3 line-clamp-2">{ch.summary || '暂无章节概要'}</p>
                    <div className="flex justify-between items-center text-xs text-gray-500">
                      <span>章节 {ch.id}</span>
                      <span className={`px-2 py-1 rounded ${
                        ch.content ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {ch.content ? '已完成' : '待编写'}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 创建新章节 */}
          <div className="text-center">
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 hover:border-blue-400 transition-colors">
              <div className="text-gray-400 mb-4">
                <svg className="w-12 h-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
                </svg>
              </div>
              <h3 className="text-lg font-medium text-gray-700 mb-2">创建新章节</h3>
              <p className="text-gray-500 mb-4">开始编写新的章节内容</p>
              <button
                onClick={() => onChapterCreate?.(1)} // 默认使用第一个弧线ID
                disabled={isCreatingChapter}
                className={`px-6 py-2 rounded-lg transition-colors ${
                  isCreatingChapter
                    ? 'bg-gray-400 text-gray-200 cursor-not-allowed'
                    : 'bg-blue-600 text-white hover:bg-blue-700'
                }`}
              >
                {isCreatingChapter ? (
                  <div className="flex items-center gap-2">
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                    创建中...
                  </div>
                ) : (
                  '创建章节'
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const handleSave = async () => {
    try {
      const response = await fetch(`/api/v1/chapters/${chapter.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title,
          summary: outline,
          content
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to save chapter');
      }

      const updatedChapter = await response.json();
      onChapterUpdate(updatedChapter);
    } catch (error) {
      console.error('Error saving chapter:', error);
      alert('保存失败，请重试');
    }
  };

  const handleAIAssist = async (instruction: string, targetText?: string) => {
    setIsAIAssisting(true);
    try {
      const response = await fetch(`/api/v1/chapters/${chapter.id}/ai-assist`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          instruction,
          target_text: targetText,
          context: content
        }),
      });

      if (!response.ok) {
        throw new Error('AI assistance failed');
      }

      const result = await response.json();
      
      if (targetText && contentRef.current) {
        // 替换选中的文本
        const textarea = contentRef.current;
        const start = textarea.selectionStart;
        const end = textarea.selectionEnd;
        const newContent = content.substring(0, start) + result.content + content.substring(end);
        setContent(newContent);
      } else {
        // 追加内容
        setContent(prev => prev + '\n\n' + result.content);
      }
    } catch (error) {
      console.error('AI assist error:', error);
      alert('AI辅助失败，请重试');
    } finally {
      setIsAIAssisting(false);
      setAiInstruction('');
    }
  };

  const handleTextSelection = () => {
    if (contentRef.current) {
      const start = contentRef.current.selectionStart;
      const end = contentRef.current.selectionEnd;
      const selected = content.substring(start, end);
      setSelectedText(selected);
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* 编辑器工具栏 */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200 bg-white">
        <div className="flex items-center space-x-4">
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700"
          >
            ← 返回
          </button>
          
          <div className="flex items-center space-x-2">
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="text-lg font-semibold bg-transparent border-none focus:outline-none focus:ring-2 focus:ring-blue-500 rounded px-2"
              placeholder="章节标题"
            />
          </div>
        </div>

        <div className="flex items-center space-x-3">
          {/* 编辑模式切换 */}
          <div className="flex border border-gray-300 rounded-lg">
            <button
              onClick={() => setEditMode('split')}
              className={`px-3 py-1 text-sm ${
                editMode === 'split' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              分屏
            </button>
            <button
              onClick={() => setEditMode('outline')}
              className={`px-3 py-1 text-sm ${
                editMode === 'outline' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              章纲
            </button>
            <button
              onClick={() => setEditMode('content')}
              className={`px-3 py-1 text-sm ${
                editMode === 'content' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              正文
            </button>
            <button
              onClick={() => setEditMode('immersive')}
              className={`px-3 py-1 text-sm ${
                editMode === 'immersive' ? 'bg-blue-500 text-white' : 'text-gray-600'
              }`}
            >
              沉浸
            </button>
          </div>

          <button
            onClick={handleSave}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            保存
          </button>
        </div>
      </div>

      {/* 编辑器主体 */}
      <div className="flex-1 flex overflow-hidden">
        {editMode === 'split' && (
          <>
            {/* 左侧章纲 */}
            <div className="w-1/3 border-r border-gray-200 flex flex-col">
              <div className="p-4 border-b border-gray-200 bg-gray-50">
                <h4 className="font-medium text-gray-800">章节大纲</h4>
              </div>
              <div className="flex-1 p-4 overflow-y-auto">
                <textarea
                  value={outline}
                  onChange={(e) => setOutline(e.target.value)}
                  className="w-full h-full resize-none border border-gray-300 rounded p-3 focus:ring-2 focus:ring-blue-500 min-h-0"
                  placeholder="在这里编写章节大纲..."
                />
              </div>
            </div>

            {/* 右侧正文 */}
            <div className="flex-1 flex flex-col">
              <div className="p-4 border-b border-gray-200 bg-gray-50">
                <h4 className="font-medium text-gray-800">章节正文</h4>
              </div>
              <div className="flex-1 p-4 overflow-y-auto">
                <textarea
                  ref={contentRef}
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  onSelect={handleTextSelection}
                  className="w-full h-full resize-none border border-gray-300 rounded p-3 focus:ring-2 focus:ring-blue-500 min-h-0"
                  placeholder="在这里编写章节内容..."
                />
              </div>
            </div>
          </>
        )}

        {editMode === 'outline' && (
          <div className="flex-1 p-6 overflow-y-auto">
            <div className="max-w-4xl mx-auto h-full flex flex-col">
              <h3 className="text-xl font-semibold text-gray-800 mb-4">章节大纲编辑</h3>
              <textarea
                value={outline}
                onChange={(e) => setOutline(e.target.value)}
                className="flex-1 resize-none border border-gray-300 rounded-lg p-4 focus:ring-2 focus:ring-blue-500"
                placeholder="详细描述这一章的情节发展、角色行为、场景设置等..."
              />
              <div className="mt-4 flex space-x-2">
                <button
                  onClick={() => handleAIAssist('完善这个章节大纲，增加更多细节')}
                  disabled={isAIAssisting}
                  className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700 disabled:bg-gray-400"
                >
                  🤖 AI完善大纲
                </button>
                <button
                  onClick={() => handleAIAssist('基于这个大纲生成章节正文')}
                  disabled={isAIAssisting}
                  className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:bg-gray-400"
                >
                  📝 生成正文
                </button>
              </div>
            </div>
          </div>
        )}

        {editMode === 'content' && (
          <div className="flex-1 p-6 overflow-y-auto">
            <div className="max-w-4xl mx-auto h-full flex flex-col">
              <h3 className="text-xl font-semibold text-gray-800 mb-4">章节正文编辑</h3>
              <textarea
                ref={contentRef}
                value={content}
                onChange={(e) => setContent(e.target.value)}
                onSelect={handleTextSelection}
                className="flex-1 resize-none border border-gray-300 rounded-lg p-4 focus:ring-2 focus:ring-blue-500 min-h-0"
                placeholder="开始编写您的故事..."
              />
              
              {/* AI辅助工具栏 */}
              <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <input
                    type="text"
                    value={aiInstruction}
                    onChange={(e) => setAiInstruction(e.target.value)}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500"
                    placeholder="输入修改指令，如：让这段对话更生动，增加环境描写等..."
                  />
                  <button
                    onClick={() => handleAIAssist(aiInstruction, selectedText)}
                    disabled={isAIAssisting || !aiInstruction.trim()}
                    className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700 disabled:bg-gray-400"
                  >
                    {isAIAssisting ? '处理中...' : '🤖 执行'}
                  </button>
                </div>
                
                {selectedText && (
                  <div className="mt-2 text-sm text-gray-600">
                    已选择文本："{selectedText.substring(0, 50)}..."
                  </div>
                )}

                <div className="mt-3 flex flex-wrap gap-2">
                  <button
                    onClick={() => handleAIAssist('增加更多细节描写')}
                    disabled={isAIAssisting}
                    className="px-3 py-1 text-sm bg-blue-100 text-blue-700 rounded hover:bg-blue-200"
                  >
                    增加细节
                  </button>
                  <button
                    onClick={() => handleAIAssist('让对话更生动自然')}
                    disabled={isAIAssisting}
                    className="px-3 py-1 text-sm bg-green-100 text-green-700 rounded hover:bg-green-200"
                  >
                    优化对话
                  </button>
                  <button
                    onClick={() => handleAIAssist('增强情感表达')}
                    disabled={isAIAssisting}
                    className="px-3 py-1 text-sm bg-yellow-100 text-yellow-700 rounded hover:bg-yellow-200"
                  >
                    增强情感
                  </button>
                  <button
                    onClick={() => handleAIAssist('调整节奏，增加紧张感')}
                    disabled={isAIAssisting}
                    className="px-3 py-1 text-sm bg-red-100 text-red-700 rounded hover:bg-red-200"
                  >
                    调整节奏
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {editMode === 'immersive' && (
          <div className="flex-1 bg-gray-900 text-gray-100 p-8 overflow-y-auto">
            <div className="max-w-4xl mx-auto h-full flex flex-col">
              <textarea
                ref={contentRef}
                value={content}
                onChange={(e) => setContent(e.target.value)}
                className="flex-1 resize-none bg-transparent border-none focus:outline-none text-lg leading-relaxed min-h-0"
                placeholder="沉浸式写作模式 - 专注于您的创作..."
                style={{ fontFamily: 'Georgia, serif' }}
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
