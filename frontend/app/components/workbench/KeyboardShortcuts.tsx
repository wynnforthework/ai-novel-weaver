import React, { useEffect } from 'react';

interface KeyboardShortcutsProps {
  onSave: () => void;
  onNewChapter: () => void;
  onToggleAI: () => void;
  onTogglePreview: () => void;
  onExport: () => void;
  onSearch: () => void;
}

export default function KeyboardShortcuts({
  onSave,
  onNewChapter,
  onToggleAI,
  onTogglePreview,
  onExport,
  onSearch
}: KeyboardShortcutsProps) {
  
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      // 检查是否按下了修饰键
      const isCtrl = event.ctrlKey || event.metaKey;
      const isShift = event.shiftKey;
      const isAlt = event.altKey;

      // 防止在输入框中触发快捷键
      const target = event.target as HTMLElement;
      if (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.contentEditable === 'true') {
        // 只允许保存快捷键在输入框中工作
        if (isCtrl && event.key === 's') {
          event.preventDefault();
          onSave();
        }
        return;
      }

      // 定义快捷键
      if (isCtrl && !isShift && !isAlt) {
        switch (event.key) {
          case 's':
            event.preventDefault();
            onSave();
            break;
          case 'n':
            event.preventDefault();
            onNewChapter();
            break;
          case 'e':
            event.preventDefault();
            onExport();
            break;
          case 'f':
            event.preventDefault();
            onSearch();
            break;
        }
      }

      if (isCtrl && isShift && !isAlt) {
        switch (event.key) {
          case 'A':
            event.preventDefault();
            onToggleAI();
            break;
          case 'P':
            event.preventDefault();
            onTogglePreview();
            break;
        }
      }

      // ESC键关闭模态框等
      if (event.key === 'Escape') {
        // 这里可以添加关闭模态框的逻辑
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [onSave, onNewChapter, onToggleAI, onTogglePreview, onExport, onSearch]);

  return null; // 这个组件不渲染任何内容
}

// 快捷键帮助组件
export function ShortcutHelp({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  if (!isOpen) return null;

  const shortcuts = [
    { key: 'Ctrl + S', description: '保存当前内容' },
    { key: 'Ctrl + N', description: '创建新章节' },
    { key: 'Ctrl + E', description: '导出作品' },
    { key: 'Ctrl + F', description: '搜索内容' },
    { key: 'Ctrl + Shift + A', description: '切换AI助手' },
    { key: 'Ctrl + Shift + P', description: '切换预览模式' },
    { key: 'ESC', description: '关闭对话框' },
  ];

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">快捷键帮助</h3>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700"
          >
            ✕
          </button>
        </div>
        
        <div className="space-y-3">
          {shortcuts.map((shortcut, index) => (
            <div key={index} className="flex items-center justify-between">
              <span className="text-sm text-gray-600">{shortcut.description}</span>
              <kbd className="px-2 py-1 bg-gray-100 border border-gray-300 rounded text-xs font-mono">
                {shortcut.key}
              </kbd>
            </div>
          ))}
        </div>
        
        <div className="mt-6 text-center">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            知道了
          </button>
        </div>
      </div>
    </div>
  );
}
