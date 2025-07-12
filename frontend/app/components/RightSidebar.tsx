import React from 'react';

const inspirationPrompts = [
  '引入新的冲突点',
  '描述角色的内心挣扎',
  '增加环境细节描写',
];

const history = [
    { user: '您', text: '续写上一章，描述主角如何逃离困境。' },
    { user: 'AI', text: '主角利用地形优势，巧妙地避开了追兵...' },
    { user: '您', text: '生成一个关于未来科技城市的灵感。' },
    { user: 'AI', text: '一座漂浮在空中的城市，由生物能源驱动...' },
]

interface RightSidebarProps {
    onClearDatabase: () => void;
}

export default function RightSidebar({ onClearDatabase }: RightSidebarProps) {
    const handleClearDatabase = async () => {
        const confirmed = window.confirm(
          '您确定要清空所有数据吗？此操作不可恢复！'
        );
        if (confirmed) {
          try {
            const response = await fetch('http://localhost:8000/api/v1/database/clear', {
              method: 'POST',
            });
            if (response.ok) {
              alert('数据库已成功清空。');
              onClearDatabase(); // Callback to refresh the data on the main page
            } else {
              const errorData = await response.json();
              alert(`清空数据库失败: ${errorData.detail || response.statusText}`);
            }
          } catch (error) {
            console.error('Failed to clear database:', error);
            alert('清空数据库时发生网络错误。');
          }
        }
      };

  return (
    <aside className="w-80 bg-white p-6 border-l border-gray-200 overflow-y-auto">
        <div className="mb-8">
            <h3 className="text-sm font-semibold text-gray-900 mb-3">辅助信息</h3>
            <div className="bg-yellow-50 border border-yellow-200 rounded-md p-4">
                <h4 className="text-sm font-semibold text-yellow-800 mb-2">灵感提示</h4>
                <p className="text-xs text-yellow-700 mb-3">尝试从以下角度拓展您的故事：</p>
                <ul className="space-y-1">
                    {inspirationPrompts.map(prompt => (
                        <li key={prompt} className="text-xs text-yellow-900 list-disc list-inside">{prompt}</li>
                    ))}
                </ul>
            </div>
        </div>
        <div className="mb-8">
            <h3 className="text-sm font-semibold text-gray-900 mb-3">历史记录</h3>
            <div className="space-y-4 text-xs text-gray-600">
                {history.map((item, index) => (
                    <div key={index}>
                        <p><span className="font-semibold">{item.user}:</span> {item.text}</p>
                    </div>
                ))}
            </div>
        </div>
        <div className="mt-8 pt-4 border-t border-gray-200">
            <h3 className="text-sm font-semibold text-red-600 mb-3">危险操作</h3>
            <button
            onClick={handleClearDatabase}
            className="w-full bg-red-600 text-white text-sm py-2 px-4 rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-opacity-50"
            >
            清空所有数据
            </button>
      </div>
    </aside>
  );
} 