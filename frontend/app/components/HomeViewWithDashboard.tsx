import React, { useState, useEffect } from 'react';
import { ConfigForm } from './ConfigForm';
import VisualizationDashboardWidget from './VisualizationDashboardWidget';

interface ChatMessage {
    user: string;
    ai: string;
}

interface Novel {
    id: number;
    title: string;
}

interface HomeViewProps {
    onChatSubmit: (prompt: string) => void;
    chatHistory: ChatMessage[];
    isSubmitting: boolean;
    novelConfig: object;
    onNovelConfigChange: (newConfig: object) => void;
    onCreateNovel: (config: object) => void;
    onOpenAutoNovelModal: () => void;
    novels?: Novel[];
}

export default function HomeView({ onChatSubmit, isSubmitting, novelConfig, onNovelConfigChange, chatHistory, onCreateNovel, onOpenAutoNovelModal, novels = [] }: HomeViewProps) {
    const [prompt, setPrompt] = useState('');
    const [recentNovels, setRecentNovels] = useState<Novel[]>([]);
    
    // Fetch recent novels if not provided
    useEffect(() => {
        if (novels.length === 0) {
            fetch("http://localhost:8000/api/v1/novels/debug/simple")
                .then((res) => res.json())
                .then((data) => {
                    setRecentNovels(data);
                })
                .catch((err) => {
                    console.error("Failed to fetch novels:", err);
                    setRecentNovels([]);
                });
        } else {
            setRecentNovels(novels);
        }
    }, [novels]);

    const handleSubmit = () => {
        if (prompt.trim()) {
            onChatSubmit(prompt);
            setPrompt('');
        }
    };

    return (
        <main className="flex-1 flex flex-col gap-8 p-8 bg-gray-50">
            <div className="flex gap-8">
                {/* Left Panel: Creation Canvas & Chat History */}
                <div className="w-1/2 bg-white p-6 rounded-lg shadow-sm flex flex-col">
                    <h2 className="text-xl font-bold mb-4">创作画布</h2>
                    <div className="text-sm text-gray-600 space-y-2 mb-6">
                        <p>请在下方的输入框中输入您想要修改的小说配置，例如"将主角名字改为阿尔萨斯"，AI将自动为您更新右侧的表单。</p>
                    </div>

                    {/* Chat History */}
                    <div className="flex-grow overflow-y-auto mb-4 p-4 bg-gray-50 rounded-md">
                        {chatHistory.map((msg, index) => (
                            <div key={index} className="mb-4">
                                <p className="font-semibold text-blue-600">You:</p>
                                <p className="mb-2">{msg.user}</p>
                                <p className="font-semibold text-green-600">AI:</p>
                                <p className="text-gray-700 whitespace-pre-wrap">{msg.ai}</p>
                            </div>
                        ))}
                    </div>

                    {/* Prompt Input */}
                    <div className="flex-grow-0 flex flex-col">
                        <textarea
                            value={prompt}
                            onChange={(e) => setPrompt(e.target.value)}
                            className="w-full p-4 border rounded-md resize-none"
                            placeholder="在此输入您的指令..."
                            rows={4}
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

                {/* Right Panel: Novel Configuration Form */}
                <div className="w-1/2 bg-white p-6 rounded-lg shadow-sm flex flex-col overflow-hidden">
                    <div className="flex justify-between items-center mb-4">
                        <h2 className="text-xl font-bold">小说配置</h2>
                        <div className="flex space-x-2">
                            <button
                                onClick={onOpenAutoNovelModal}
                                className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-md shadow-sm"
                            >
                                🚀 一键写小说
                            </button>
                            <button
                                onClick={() => onCreateNovel(novelConfig)}
                                className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-md shadow-sm"
                            >
                                创建小说
                            </button>
                        </div>
                    </div>
                    <div className="flex-grow overflow-y-auto pr-2">
                        <ConfigForm config={novelConfig} onConfigChange={onNovelConfigChange} />
                    </div>
                </div>
            </div>
            
            {/* Visualization Dashboard Widget */}
            <div className="w-full">
                <VisualizationDashboardWidget 
                    novels={recentNovels} 
                    onRefresh={() => {
                        // Refresh novels data
                        fetch("http://localhost:8000/api/v1/novels/debug/simple")
                            .then((res) => res.json())
                            .then((data) => {
                                setRecentNovels(data);
                            })
                            .catch((err) => {
                                console.error("Failed to fetch novels:", err);
                            });
                    }} 
                />
            </div>
        </main>
    );
}