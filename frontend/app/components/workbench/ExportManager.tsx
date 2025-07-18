import React, { useState } from 'react';

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  volumes: Volume[];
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

interface Chapter {
  id: number;
  title: string;
  content: string;
}

interface ExportManagerProps {
  novel: Novel;
}

export default function ExportManager({ novel }: ExportManagerProps) {
  const [exportFormat, setExportFormat] = useState<'txt' | 'pdf' | 'epub' | 'docx'>('txt');
  const [exportScope, setExportScope] = useState<'all' | 'completed' | 'selected'>('completed');
  const [selectedChapters, setSelectedChapters] = useState<number[]>([]);
  const [includeOutlines, setIncludeOutlines] = useState(false);
  const [includeMetadata, setIncludeMetadata] = useState(true);
  const [isExporting, setIsExporting] = useState(false);
  const [exportProgress, setExportProgress] = useState(0);

  // 获取所有章节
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

  const completedChapters = allChapters.filter(c => c.content && c.content.trim());

  // 处理导出
  const handleExport = async () => {
    setIsExporting(true);
    setExportProgress(0);

    try {
      // 确定要导出的章节
      let chaptersToExport = [];
      switch (exportScope) {
        case 'all':
          chaptersToExport = allChapters;
          break;
        case 'completed':
          chaptersToExport = completedChapters;
          break;
        case 'selected':
          chaptersToExport = allChapters.filter(c => selectedChapters.includes(c.id));
          break;
      }

      // 模拟导出进度
      const progressInterval = setInterval(() => {
        setExportProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return prev;
          }
          return prev + 10;
        });
      }, 200);

      const response = await fetch(`http://localhost:8000/api/v1/novels/${novel.id}/export`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          format: exportFormat,
          chapters: chaptersToExport.map(c => c.id),
          include_outlines: includeOutlines,
          include_metadata: includeMetadata
        }),
      });

      if (!response.ok) {
        throw new Error('Export failed');
      }

      // 下载文件
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${novel.title}.${exportFormat}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

      clearInterval(progressInterval);
      setExportProgress(100);
      
      setTimeout(() => {
        setIsExporting(false);
        setExportProgress(0);
      }, 1000);

    } catch (error) {
      console.error('Export error:', error);
      alert('导出失败，请重试');
      setIsExporting(false);
      setExportProgress(0);
    }
  };

  // 格式配置
  const formatConfig = {
    txt: { name: 'TXT文本', icon: '📄', description: '纯文本格式，兼容性最好' },
    pdf: { name: 'PDF文档', icon: '📕', description: '适合打印和分享' },
    epub: { name: 'EPUB电子书', icon: '📚', description: '标准电子书格式' },
    docx: { name: 'Word文档', icon: '📝', description: '可编辑的文档格式' }
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h3 className="text-2xl font-bold text-gray-800 mb-6">导出作品</h3>

        {/* 导出格式选择 */}
        <div className="mb-6">
          <h4 className="text-lg font-semibold text-gray-700 mb-3">选择导出格式</h4>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(formatConfig).map(([format, config]) => (
              <button
                key={format}
                onClick={() => setExportFormat(format as any)}
                className={`p-4 border rounded-lg text-center transition-colors ${
                  exportFormat === format
                    ? 'border-blue-500 bg-blue-50 text-blue-700'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
              >
                <div className="text-2xl mb-2">{config.icon}</div>
                <div className="font-medium">{config.name}</div>
                <div className="text-xs text-gray-500 mt-1">{config.description}</div>
              </button>
            ))}
          </div>
        </div>

        {/* 导出范围选择 */}
        <div className="mb-6">
          <h4 className="text-lg font-semibold text-gray-700 mb-3">选择导出范围</h4>
          <div className="space-y-3">
            <label className="flex items-center space-x-3">
              <input
                type="radio"
                value="completed"
                checked={exportScope === 'completed'}
                onChange={(e) => setExportScope(e.target.value as any)}
                className="text-blue-600"
              />
              <div>
                <div className="font-medium">已完成章节</div>
                <div className="text-sm text-gray-500">
                  导出 {completedChapters.length} 个已完成的章节
                </div>
              </div>
            </label>

            <label className="flex items-center space-x-3">
              <input
                type="radio"
                value="all"
                checked={exportScope === 'all'}
                onChange={(e) => setExportScope(e.target.value as any)}
                className="text-blue-600"
              />
              <div>
                <div className="font-medium">全部章节</div>
                <div className="text-sm text-gray-500">
                  导出 {allChapters.length} 个章节（包括未完成的）
                </div>
              </div>
            </label>

            <label className="flex items-center space-x-3">
              <input
                type="radio"
                value="selected"
                checked={exportScope === 'selected'}
                onChange={(e) => setExportScope(e.target.value as any)}
                className="text-blue-600"
              />
              <div>
                <div className="font-medium">自定义选择</div>
                <div className="text-sm text-gray-500">
                  手动选择要导出的章节
                </div>
              </div>
            </label>
          </div>
        </div>

        {/* 章节选择器 */}
        {exportScope === 'selected' && (
          <div className="mb-6 p-4 bg-gray-50 rounded-lg">
            <h5 className="font-medium text-gray-700 mb-3">选择章节</h5>
            <div className="max-h-60 overflow-y-auto space-y-2">
              {novel.volumes.map((volume) => (
                <div key={volume.id}>
                  <div className="font-medium text-gray-800 py-2">
                    📚 {volume.title}
                  </div>
                  {volume.arcs.map((arc) => (
                    <div key={arc.id} className="ml-4">
                      <div className="font-medium text-gray-600 py-1 text-sm">
                        📖 {arc.title}
                      </div>
                      {arc.chapters.map((chapter) => (
                        <label key={chapter.id} className="flex items-center space-x-2 ml-4 py-1">
                          <input
                            type="checkbox"
                            checked={selectedChapters.includes(chapter.id)}
                            onChange={(e) => {
                              if (e.target.checked) {
                                setSelectedChapters([...selectedChapters, chapter.id]);
                              } else {
                                setSelectedChapters(selectedChapters.filter(id => id !== chapter.id));
                              }
                            }}
                            className="text-blue-600"
                          />
                          <span className="text-sm">
                            第{novel.volumes.flatMap(v => v.arcs.flatMap(a => a.chapters)).findIndex(c => c.id === chapter.id) + 1}章 {chapter.title || '未命名'}
                            {!chapter.content && <span className="text-gray-400 ml-1">(未完成)</span>}
                          </span>
                        </label>
                      ))}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 导出选项 */}
        <div className="mb-6">
          <h4 className="text-lg font-semibold text-gray-700 mb-3">导出选项</h4>
          <div className="space-y-3">
            <label className="flex items-center space-x-3">
              <input
                type="checkbox"
                checked={includeMetadata}
                onChange={(e) => setIncludeMetadata(e.target.checked)}
                className="text-blue-600"
              />
              <div>
                <div className="font-medium">包含作品信息</div>
                <div className="text-sm text-gray-500">
                  包含书名、简介、作者等基本信息
                </div>
              </div>
            </label>

            <label className="flex items-center space-x-3">
              <input
                type="checkbox"
                checked={includeOutlines}
                onChange={(e) => setIncludeOutlines(e.target.checked)}
                className="text-blue-600"
              />
              <div>
                <div className="font-medium">包含章节大纲</div>
                <div className="text-sm text-gray-500">
                  在每章正文前添加章节大纲
                </div>
              </div>
            </label>
          </div>
        </div>

        {/* 导出按钮和进度 */}
        <div className="flex items-center justify-between">
          <div className="text-sm text-gray-600">
            {exportScope === 'completed' && `将导出 ${completedChapters.length} 个已完成章节`}
            {exportScope === 'all' && `将导出 ${allChapters.length} 个章节`}
            {exportScope === 'selected' && `将导出 ${selectedChapters.length} 个选中章节`}
          </div>

          <button
            onClick={handleExport}
            disabled={isExporting || (exportScope === 'selected' && selectedChapters.length === 0)}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center space-x-2"
          >
            {isExporting ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                <span>导出中... {exportProgress}%</span>
              </>
            ) : (
              <>
                <span>📤</span>
                <span>开始导出</span>
              </>
            )}
          </button>
        </div>

        {/* 导出进度条 */}
        {isExporting && (
          <div className="mt-4">
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${exportProgress}%` }}
              ></div>
            </div>
          </div>
        )}
      </div>

      {/* 导出历史 */}
      <div className="mt-6 bg-white rounded-lg border border-gray-200 p-6">
        <h4 className="text-lg font-semibold text-gray-700 mb-4">最近导出</h4>
        <div className="space-y-3">
          <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
            <div>
              <div className="font-medium">《{novel.title}》- 完整版</div>
              <div className="text-sm text-gray-500">PDF格式 • 2024-01-15 14:30</div>
            </div>
            <button className="text-blue-600 hover:text-blue-800 text-sm">
              重新下载
            </button>
          </div>
          <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
            <div>
              <div className="font-medium">《{novel.title}》- 前10章</div>
              <div className="text-sm text-gray-500">EPUB格式 • 2024-01-14 09:15</div>
            </div>
            <button className="text-blue-600 hover:text-blue-800 text-sm">
              重新下载
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
