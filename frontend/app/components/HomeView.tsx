import React, { useState } from 'react';
import { ConfigForm } from './ConfigForm'; // Assuming the new component is in the same directory

interface ChatMessage {
    user: string;
    ai: string;
}

interface HomeViewProps {
    onChatSubmit: (prompt: string) => void;
    history: ChatMessage[];
    isSubmitting: boolean;
    novelConfig: string;
    onNovelConfigChange: (newConfig: string) => void;
}

export default function HomeView({ onChatSubmit, isSubmitting, novelConfig, onNovelConfigChange }: HomeViewProps) {
    const [prompt, setPrompt] = useState('');

    const handleSubmit = () => {
        if (prompt.trim()) {
            onChatSubmit(prompt);
            setPrompt('');
        }
    };
    
    let configObject = {};
    try {
        configObject = JSON.parse(novelConfig);
    } catch (e) {
        console.error("Failed to parse novel config JSON:", e);
        // We can show an error in the form area if parsing fails
    }

    const handleFormChange = (newConfig: object) => {
        onNovelConfigChange(JSON.stringify(newConfig, null, 2));
    };

    return (
        <main className="flex-1 flex gap-8 p-8 bg-gray-50">
            {/* Left Panel: Creation Canvas */}
            <div className="flex-1 bg-white p-6 rounded-lg shadow-sm flex flex-col">
                <h2 className="text-xl font-bold mb-4">创作画布</h2>
                <div className="text-sm text-gray-600 space-y-2 mb-6">
                    <p>请在下方的输入框中输入您想要修改的小说配置，例如“将主角名字改为阿尔萨斯”，AI将自动为您更新右侧的表单。</p>
                </div>
                <div className="flex-grow flex flex-col">
                    <textarea
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                        className="w-full flex-grow p-4 border rounded-md resize-none"
                        placeholder="在此输入您的指令..."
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
            <div className="w-96 bg-white p-6 rounded-lg shadow-sm flex flex-col overflow-hidden">
                <h2 className="text-xl font-bold mb-4">小说配置</h2>
                <ConfigForm config={configObject} onConfigChange={handleFormChange} />
            </div>
        </main>
    );
} 