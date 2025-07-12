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

export default function RightSidebar() {
  return (
    <aside className="w-80 bg-white p-6 border-l border-gray-200">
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
        <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-3">推荐图片</h3>
            <div className="grid grid-cols-2 gap-2">
                <div className="w-full h-24 bg-gray-200 rounded-md"></div>
                <div className="w-full h-24 bg-gray-200 rounded-md"></div>
                <div className="w-full h-24 bg-gray-200 rounded-md"></div>
                <div className="w-full h-24 bg-gray-200 rounded-md"></div>
            </div>
        </div>
    </aside>
  );
} 