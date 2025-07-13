import React, { useState, useEffect } from 'react';

export interface ChapterConfig {
    title: string;
    summary: string;
    word_count_min?: number;
    word_count_max?: number;
}

interface ChapterConfigModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSubmit: (config: ChapterConfig) => void;
    initialConfig?: Partial<ChapterConfig>;
    isRegenerating: boolean;
}

export default function ChapterConfigModal({ isOpen, onClose, onSubmit, initialConfig, isRegenerating }: ChapterConfigModalProps) {
    const [config, setConfig] = useState<Partial<ChapterConfig>>({});

    useEffect(() => {
        if (isOpen) {
            // Set initial config, providing a default empty string for summary if it's undefined
            const newConfig = {
                title: initialConfig?.title || '',
                summary: initialConfig?.summary || '',
                word_count_min: initialConfig?.word_count_min,
                word_count_max: initialConfig?.word_count_max,
            };
            setConfig(newConfig);
        }
    }, [isOpen, initialConfig]);

    if (!isOpen) return null;

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        // Only title is required for submission. Summary can be empty.
        if (config.title) {
            onSubmit(config as ChapterConfig);
        } else {
            alert('章节标题不能为空。');
        }
    };
    
    const titleText = isRegenerating ? "重新生成章节" : "新建章节";
    const buttonText = isRegenerating ? "重新生成" : "创建";

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex justify-center items-center">
            <div className="bg-white rounded-lg p-8 w-full max-w-2xl">
                <h2 className="text-2xl font-bold mb-6">{titleText}</h2>
                <form onSubmit={handleSubmit}>
                    <div className="mb-4">
                        <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-1">章节标题</label>
                        <input
                            id="title"
                            type="text"
                            value={config.title || ''}
                            onChange={(e) => setConfig({ ...config, title: e.target.value })}
                            className="w-full p-2 border border-gray-300 rounded-md"
                            placeholder="例如：第一章：意外的相遇"
                        />
                    </div>
                    <div className="mb-4">
                        <label htmlFor="summary" className="block text-sm font-medium text-gray-700 mb-1">章节大纲</label>
                        <textarea
                            id="summary"
                            value={config.summary || ''}
                            onChange={(e) => setConfig({ ...config, summary: e.target.value })}
                            rows={6}
                            className="w-full p-2 border border-gray-300 rounded-md"
                            placeholder="详细描述本章需要发生的故事、情节、对话和转折..."
                        />
                    </div>
                    <div className="mb-6">
                        <label className="block text-sm font-medium text-gray-700 mb-1">字数要求 (可选)</label>
                        <div className="flex items-center space-x-4">
                            <input
                                type="number"
                                value={config.word_count_min || ''}
                                onChange={(e) => setConfig({ ...config, word_count_min: e.target.value ? Number(e.target.value) : undefined })}
                                className="w-full p-2 border border-gray-300 rounded-md"
                                placeholder="最少字数"
                            />
                             <span className="text-gray-500">-</span>
                            <input
                                type="number"
                                value={config.word_count_max || ''}
                                onChange={(e) => setConfig({ ...config, word_count_max: e.target.value ? Number(e.target.value) : undefined })}
                                className="w-full p-2 border border-gray-300 rounded-md"
                                placeholder="最多字数"
                            />
                        </div>
                    </div>
                    <div className="flex justify-end space-x-4">
                        <button type="button" onClick={onClose} className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300">
                            取消
                        </button>
                        <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700">
                            {buttonText}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
} 