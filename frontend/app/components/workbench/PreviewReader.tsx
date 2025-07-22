import React, { useState, useEffect } from 'react';

interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
  arcId?: number;
  volumeId?: number;
  word_count?: number;
}

interface Volume {
  id: number;
  title: string;
  arcs: Arc[];
}

interface Arc {
  id: number;
  title: string;
  chapters: Chapter[];
}

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  volumes: Volume[];
}

interface PreviewReaderProps {
  novel: Novel;
  onChapterSelect?: (chapterId: number) => void;
  onExport?: () => void;
}

// 格式化小说内容的函数
const formatNovelContent = (content: string, lineHeight: number): string => {
  if (!content) return '';

  return content
    .split('\n') // 按单换行符分割段落
    .map(paragraph => paragraph.trim())
    .filter(paragraph => paragraph.length > 0)
    .map(paragraph => {
      // 检查是否是对话段落（以引号开头）
      const isDialogue = paragraph.startsWith('"') || paragraph.startsWith('"') ||
                        paragraph.startsWith('「') || paragraph.startsWith('『') ||
                        paragraph.startsWith("'") || paragraph.startsWith("'");

      const dialogueAttr = isDialogue ? ' data-dialogue="true"' : '';

      return `<p${dialogueAttr}>${paragraph}</p>`;
    })
    .join('');
};

export default function PreviewReader({ novel, onChapterSelect, onExport }: PreviewReaderProps) {
  const [readingMode, setReadingMode] = useState<'book' | 'scroll' | 'chapter'>('book');
  const [currentChapterIndex, setCurrentChapterIndex] = useState(0);
  const [fontSize, setFontSize] = useState(16);
  const [lineHeight, setLineHeight] = useState(1.6);
  const [theme, setTheme] = useState<'light' | 'dark' | 'sepia'>('light');
  const [showTOC, setShowTOC] = useState(false);
  const [bookmarks, setBookmarks] = useState<number[]>([]);
  const [notes, setNotes] = useState<{[key: number]: string}>({});

  // 获取所有章节的扁平化列表
  const allChapters = novel.volumes.flatMap(volume =>
    volume.arcs.flatMap(arc =>
      arc.chapters.map(chapter => ({ 
        ...chapter, 
        arcId: arc.id, 
        volumeId: volume.id,
        volumeTitle: volume.title,
        arcTitle: arc.title
      }))
    )
  );

  // 获取章节的实际编号（基于顺序而不是ID）
  const getChapterNumber = (chapterId: number) => {
    // 按照章节在小说中的实际顺序排序，然后找到索引
    const sortedChapters = [...allChapters].sort((a, b) => {
      // 首先按卷排序，然后按弧线排序，最后按章节ID排序
      if (a.volumeId !== b.volumeId) {
        return a.volumeId - b.volumeId;
      }
      if (a.arcId !== b.arcId) {
        return a.arcId - b.arcId;
      }
      return a.id - b.id;
    });
    
    const index = sortedChapters.findIndex(c => c.id === chapterId);
    return index + 1;
  };

  const currentChapter = allChapters[currentChapterIndex];

  // 主题样式
  const themeStyles = {
    light: {
      bg: 'bg-white',
      text: 'text-gray-900',
      secondary: 'text-gray-600',
      border: 'border-gray-200'
    },
    dark: {
      bg: 'bg-gray-900',
      text: 'text-gray-100',
      secondary: 'text-gray-400',
      border: 'border-gray-700'
    },
    sepia: {
      bg: 'bg-yellow-50',
      text: 'text-yellow-900',
      secondary: 'text-yellow-700',
      border: 'border-yellow-200'
    }
  };

  const currentTheme = themeStyles[theme];

  // 导航到下一章
  const nextChapter = () => {
    if (currentChapterIndex < allChapters.length - 1) {
      setCurrentChapterIndex(currentChapterIndex + 1);
    }
  };

  // 导航到上一章
  const prevChapter = () => {
    if (currentChapterIndex > 0) {
      setCurrentChapterIndex(currentChapterIndex - 1);
    }
  };

  // 添加/移除书签
  const toggleBookmark = (chapterId: number) => {
    setBookmarks(prev => 
      prev.includes(chapterId) 
        ? prev.filter(id => id !== chapterId)
        : [...prev, chapterId]
    );
  };

  // 添加笔记
  const addNote = (chapterId: number, note: string) => {
    setNotes(prev => ({ ...prev, [chapterId]: note }));
  };

  // 计算阅读统计
  const getReadingStats = () => {
    const totalWords = allChapters.reduce((sum, chapter) => 
      sum + (chapter.content?.length || 0), 0
    );
    const completedChapters = allChapters.filter(c => c.content && c.content.trim()).length;
    const avgWordsPerMinute = 200; // 平均阅读速度
    const estimatedReadingTime = Math.ceil(totalWords / avgWordsPerMinute);

    return {
      totalChapters: allChapters.length,
      completedChapters,
      totalWords,
      estimatedReadingTime
    };
  };

  const stats = getReadingStats();

  return (
    <div className={`h-full flex ${currentTheme.bg} ${currentTheme.text}`}>
      {/* 侧边栏目录 */}
      {showTOC && (
        <div className={`w-80 border-r ${currentTheme.border} overflow-y-auto`}>
          <div className="p-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold">目录</h3>
              <button
                onClick={() => setShowTOC(false)}
                className={`p-1 hover:bg-gray-100 rounded ${currentTheme.secondary}`}
              >
                ✕
              </button>
            </div>

            {/* 阅读统计 */}
            <div className={`bg-gray-50 rounded-lg p-3 mb-4 ${theme === 'dark' ? 'bg-gray-800' : theme === 'sepia' ? 'bg-yellow-100' : ''}`}>
              <div className="text-sm space-y-1">
                <div>总章节：{stats.totalChapters}</div>
                <div>已完成：{stats.completedChapters}</div>
                <div>总字数：{stats.totalWords.toLocaleString()}</div>
                <div>预计阅读：{stats.estimatedReadingTime}分钟</div>
              </div>
            </div>

            {/* 章节列表 */}
            <div className="space-y-1">
              {novel.volumes.map((volume) => (
                <div key={volume.id}>
                  <div className={`font-medium py-2 ${currentTheme.text}`}>
                    📚 {volume.title}
                  </div>
                  {volume.arcs.map((arc) => (
                    <div key={arc.id} className="ml-4">
                      <div className={`font-medium py-1 text-sm ${currentTheme.secondary}`}>
                        📖 {arc.title}
                      </div>
                      {arc.chapters.map((chapter, index) => {
                        const globalIndex = allChapters.findIndex(c => c.id === chapter.id);
                        return (
                          <button
                            key={chapter.id}
                            onClick={() => setCurrentChapterIndex(globalIndex)}
                            className={`block w-full text-left py-2 px-3 text-sm rounded ml-4 transition-colors ${
                              currentChapterIndex === globalIndex
                                ? 'bg-blue-100 text-blue-700'
                                : `hover:bg-gray-100 ${currentTheme.secondary}`
                            }`}
                          >
                            <div className="flex items-center justify-between">
                              <span>第{getChapterNumber(chapter.id)}章 {chapter.title || '未命名'}</span>
                              <div className="flex items-center space-x-1">
                                {bookmarks.includes(chapter.id) && (
                                  <span className="text-yellow-500">🔖</span>
                                )}
                                {notes[chapter.id] && (
                                  <span className="text-blue-500">📝</span>
                                )}
                                <span className={`w-2 h-2 rounded-full ${
                                  chapter.content ? 'bg-green-400' : 'bg-gray-300'
                                }`}></span>
                              </div>
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 主阅读区域 */}
      <div className="flex-1 flex flex-col">
        {/* 阅读器工具栏 */}
        <div className={`h-14 border-b ${currentTheme.border} flex items-center justify-between px-6`}>
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setShowTOC(!showTOC)}
              className={`p-2 hover:bg-gray-100 rounded ${currentTheme.secondary}`}
            >
              📚 目录
            </button>
            
            <div className="flex items-center space-x-2">
              <span className="text-sm">阅读模式：</span>
              <select
                value={readingMode}
                onChange={(e) => setReadingMode(e.target.value as any)}
                className={`text-sm border rounded px-2 py-1 ${currentTheme.border}`}
              >
                <option value="book">书本模式</option>
                <option value="scroll">滚动模式</option>
                <option value="chapter">章节模式</option>
              </select>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            {/* 字体大小调节 */}
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setFontSize(Math.max(12, fontSize - 2))}
                className={`p-1 hover:bg-gray-100 rounded ${currentTheme.secondary}`}
              >
                A-
              </button>
              <span className="text-sm">{fontSize}px</span>
              <button
                onClick={() => setFontSize(Math.min(24, fontSize + 2))}
                className={`p-1 hover:bg-gray-100 rounded ${currentTheme.secondary}`}
              >
                A+
              </button>
            </div>

            {/* 主题切换 */}
            <div className="flex border rounded">
              {(['light', 'dark', 'sepia'] as const).map((t) => (
                <button
                  key={t}
                  onClick={() => setTheme(t)}
                  className={`px-3 py-1 text-sm ${
                    theme === t ? 'bg-blue-500 text-white' : currentTheme.secondary
                  }`}
                >
                  {t === 'light' ? '☀️' : t === 'dark' ? '🌙' : '📜'}
                </button>
              ))}
            </div>

            {/* 导出按钮 */}
            {onExport && (
              <button
                onClick={onExport}
                className="px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700"
              >
                📤 导出作品
              </button>
            )}

            {/* 编辑按钮 */}
            {currentChapter && onChapterSelect && (
              <button
                onClick={() => onChapterSelect(currentChapter.id)}
                className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700"
              >
                编辑此章
              </button>
            )}
          </div>
        </div>

        {/* 阅读内容区域 */}
        <div className="flex-1 overflow-y-auto">
          {readingMode === 'book' && currentChapter && (
            <div className="max-w-4xl mx-auto p-8">
              {/* 章节标题 */}
              <div className="text-center mb-8">
                <h1 className="text-3xl font-bold mb-2">
                  第{getChapterNumber(currentChapter.id)}章 {currentChapter.title}
                </h1>
                <div className={`text-sm ${currentTheme.secondary} mb-4`}>
                  {currentChapter.volumeTitle} • {currentChapter.arcTitle}
                </div>
                
                {/* 章节工具 */}
                <div className="flex items-center justify-center space-x-4 mb-6">
                  <button
                    onClick={() => toggleBookmark(currentChapter.id)}
                    className={`flex items-center space-x-1 px-3 py-1 rounded text-sm ${
                      bookmarks.includes(currentChapter.id)
                        ? 'bg-yellow-100 text-yellow-700'
                        : `hover:bg-gray-100 ${currentTheme.secondary}`
                    }`}
                  >
                    <span>🔖</span>
                    <span>{bookmarks.includes(currentChapter.id) ? '已收藏' : '收藏'}</span>
                  </button>
                  
                  <button
                    onClick={() => {
                      const note = prompt('添加笔记：', notes[currentChapter.id] || '');
                      if (note !== null) {
                        addNote(currentChapter.id, note);
                      }
                    }}
                    className={`flex items-center space-x-1 px-3 py-1 rounded text-sm hover:bg-gray-100 ${currentTheme.secondary}`}
                  >
                    <span>📝</span>
                    <span>笔记</span>
                  </button>
                </div>
              </div>

              {/* 章节内容 */}
              <div
                className="prose prose-lg max-w-none novel-content"
                style={{
                  fontSize: `${fontSize}px`,
                  lineHeight: lineHeight * 1.2,
                  color: 'inherit'
                }}
              >
                {currentChapter.content ? (
                  <div
                    dangerouslySetInnerHTML={{
                      __html: formatNovelContent(currentChapter.content, lineHeight)
                    }}
                  />
                ) : (
                  <div className={`text-center py-12 ${currentTheme.secondary}`}>
                    <p className="text-lg mb-4">此章节尚未编写内容</p>
                    {currentChapter.summary && (
                      <div className="bg-gray-50 rounded-lg p-4 max-w-2xl mx-auto">
                        <h4 className="font-medium mb-2">章节大纲：</h4>
                        <p className="text-sm">{currentChapter.summary}</p>
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* 章节导航 */}
              <div className="flex items-center justify-between mt-12 pt-8 border-t border-gray-200">
                <button
                  onClick={prevChapter}
                  disabled={currentChapterIndex === 0}
                  className={`flex items-center space-x-2 px-4 py-2 rounded ${
                    currentChapterIndex === 0
                      ? 'text-gray-400 cursor-not-allowed'
                      : `hover:bg-gray-100 ${currentTheme.secondary}`
                  }`}
                >
                  <span>←</span>
                  <span>上一章</span>
                </button>

                <div className={`text-sm ${currentTheme.secondary}`}>
                  {currentChapterIndex + 1} / {allChapters.length}
                </div>

                <button
                  onClick={nextChapter}
                  disabled={currentChapterIndex === allChapters.length - 1}
                  className={`flex items-center space-x-2 px-4 py-2 rounded ${
                    currentChapterIndex === allChapters.length - 1
                      ? 'text-gray-400 cursor-not-allowed'
                      : `hover:bg-gray-100 ${currentTheme.secondary}`
                  }`}
                >
                  <span>下一章</span>
                  <span>→</span>
                </button>
              </div>

              {/* 笔记显示 */}
              {notes[currentChapter.id] && (
                <div className="mt-8 p-4 bg-blue-50 rounded-lg">
                  <h4 className="font-medium text-blue-800 mb-2">📝 我的笔记</h4>
                  <p className="text-blue-700 text-sm">{notes[currentChapter.id]}</p>
                </div>
              )}
            </div>
          )}

          {readingMode === 'scroll' && (
            <div className="max-w-4xl mx-auto p-8">
              <div className="text-center mb-8">
                <h1 className="text-3xl font-bold mb-4">{novel.title}</h1>
                <p className={`${currentTheme.secondary} mb-6`}>{novel.high_level_concept}</p>
              </div>

              {allChapters.map((chapter) => (
                <div key={chapter.id} className="mb-12">
                  <div className="flex items-center justify-between mb-4">
                    <h2 className="text-2xl font-semibold">
                      第{getChapterNumber(chapter.id)}章 {chapter.title}
                    </h2>
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => toggleBookmark(chapter.id)}
                        className={`p-1 rounded ${
                          bookmarks.includes(chapter.id) ? 'text-yellow-500' : currentTheme.secondary
                        }`}
                      >
                        🔖
                      </button>
                      {onChapterSelect && (
                        <button
                          onClick={() => onChapterSelect(chapter.id)}
                          className={`text-sm px-2 py-1 rounded hover:bg-gray-100 ${currentTheme.secondary}`}
                        >
                          编辑
                        </button>
                      )}
                    </div>
                  </div>

                  <div
                    className="prose prose-lg max-w-none novel-content"
                    style={{
                      fontSize: `${fontSize}px`,
                      lineHeight: lineHeight * 1.2,
                      color: 'inherit'
                    }}
                  >
                    {chapter.content ? (
                      <div
                        dangerouslySetInnerHTML={{
                          __html: formatNovelContent(chapter.content, lineHeight)
                        }}
                      />
                    ) : (
                      <div className={`text-center py-8 ${currentTheme.secondary}`}>
                        <p>此章节尚未编写内容</p>
                        {chapter.summary && (
                          <div className="bg-gray-50 rounded-lg p-4 mt-4 max-w-2xl mx-auto">
                            <h4 className="font-medium mb-2">章节大纲：</h4>
                            <p className="text-sm">{chapter.summary}</p>
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                  {notes[chapter.id] && (
                    <div className="mt-4 p-3 bg-blue-50 rounded-lg">
                      <h4 className="font-medium text-blue-800 mb-1">📝 笔记</h4>
                      <p className="text-blue-700 text-sm">{notes[chapter.id]}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
