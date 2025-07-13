import React, { useState } from 'react';

interface ChatMessage {
    user: string;
    ai: string;
}

interface HomeViewProps {
    onChatSubmit: (prompt: string) => void;
    history: ChatMessage[];
    isSubmitting: boolean;
}

export default function HomeView({ onChatSubmit, history, isSubmitting }: HomeViewProps) {
    const [prompt, setPrompt] = useState('');

    const handleSubmit = () => {
        if (prompt.trim()) {
            onChatSubmit(prompt);
            setPrompt('');
        }
    };

    return (
        <main className="flex-1 flex gap-8 p-8 bg-gray-50">
            {/* Left Panel: Creation Canvas */}
            <div className="flex-1 bg-white p-6 rounded-lg shadow-sm">
                <h2 className="text-xl font-bold mb-4">创作画布</h2>
                <div className="text-sm text-gray-600 space-y-2 mb-6">
                    <p>欢迎使用AI小说创作助手！在这里，您可以尽情挥洒创意，让AI成为您的得力助手。</p>
                    <p>请在下方的输入框中输入您的创作指令或内容，AI将根据您的需求进行续写、生成灵感、构建人物等。</p>
                    <p>例如：</p>
                    <ul className="list-disc list-inside pl-4">
                        <li>“续写上一章，描述主角如何逃离困境。”</li>
                        <li>“生成一个关于未来科技城市的灵感。”</li>
                        <li>“创建一个名叫‘莉莉丝’的女性角色，她是一名神秘的魔法师。”</li>
                    </ul>
                    <p>期待您的精彩作品！</p>
                </div>
                <div className="h-full flex flex-col">
                    <textarea
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                        className="w-full flex-grow p-4 border rounded-md resize-none"
                        placeholder="在此输入您的指令..."
                        rows={10}
                    />
                    <div className="flex justify-end mt-4">
                        <button
                            onClick={handleSubmit}
                            disabled={isSubmitting}
                            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-5 rounded-md disabled:bg-gray-400"
                        >
                            {isSubmitting ? '发送中...' : '发送'}
                        </button>
                    </div>
                </div>
            </div>

            {/* Right Panel: Auxiliary Information */}
            <div className="w-96 bg-white p-6 rounded-lg shadow-sm">
                <h2 className="text-xl font-bold mb-4">辅助信息</h2>
                <div className="mb-6">
                    <h3 className="font-semibold mb-2">灵感提示</h3>
                    <div className="bg-yellow-50 border border-yellow-200 text-yellow-800 text-sm p-4 rounded-md">
                        <p className="font-bold mb-2">尝试从以下角度拓展您的故事：</p>
                        <ul className="list-disc list-inside">
                            <li>引入新的冲突点</li>
                            <li>描述角色的内心情扎</li>
                            <li>增加环境细节描写</li>
                        </ul>
                    </div>
                </div>
                <div>
                    <h3 className="font-semibold mb-2">历史记录</h3>
                    <div className="space-y-4 max-h-96 overflow-y-auto pr-2">
                        {history.length === 0 ? (
                            <p className="text-sm text-gray-500">暂无历史记录。</p>
                        ) : (
                            history.map((entry, index) => (
                                <div key={index} className="text-sm border-b pb-2">
                                    <p className="font-bold text-gray-700">您：{entry.user}</p>
                                    <p className="text-gray-600 mt-1">AI：{entry.ai}</p>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </main>
    );
} 