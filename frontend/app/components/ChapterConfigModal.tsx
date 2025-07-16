import React, { useState, useEffect } from 'react';

export interface ChapterConfig {
    title: string;
    summary: string;
    word_count_min: number;
    word_count_max: number;
}

export interface ChapterBulkCreateConfig extends ChapterConfig {
    count: number;
}

interface ChapterConfigModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSubmit: (config: ChapterBulkCreateConfig) => void;
    initialConfig: Partial<ChapterConfig>;
    isRegenerating: boolean;
    isSubmitting: boolean;
}

export default function ChapterConfigModal({ isOpen, onClose, onSubmit, initialConfig, isRegenerating, isSubmitting }: ChapterConfigModalProps) {
    const [config, setConfig] = useState<ChapterBulkCreateConfig>({ title: '', summary: '', word_count_min: 1000, word_count_max: 10000, count: 1 });

    useEffect(() => {
        if (initialConfig) {
            setConfig(prev => ({
                ...prev,
                title: initialConfig.title || '',
                summary: initialConfig.summary || '',
                word_count_min: initialConfig.word_count_min || 1000,
                word_count_max: initialConfig.word_count_max || 10000,
            }));
        }
    }, [initialConfig]);

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
        const { name, value } = e.target;
        setConfig(prev => ({ ...prev, [name]: name === 'count' ? parseInt(value, 10) : value }));
    };

    const handleSubmit = () => {
        onSubmit(config);
    };

    if (!isOpen) return null;

    const buttonText = isRegenerating ? '重新生成' : '创建章节';

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex justify-center items-center z-50">
            <div className="bg-white p-8 rounded-lg shadow-2xl w-full max-w-lg">
                <h2 className="text-2xl font-bold mb-6">{isRegenerating ? '重新生成章节' : '新建章节'}</h2>
                <div className="space-y-4">
                    {!isRegenerating && (
                        <div>
                            <label htmlFor="count" className="block text-sm font-medium text-gray-700">创建数量</label>
                            <input
                                type="number"
                                name="count"
                                id="count"
                                value={config.count}
                                onChange={handleChange}
                                min="1"
                                max="10" // Let's set a reasonable limit
                                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md"
                            />
                        </div>
                    )}
                    <div>
                        <label htmlFor="title" className="block text-sm font-medium text-gray-700">章节标题 (可选)</label>
                        <input
                            type="text"
                            name="title"
                            id="title"
                            value={config.title}
                            onChange={handleChange}
                            placeholder="留空将自动生成，例如：第 N 章"
                            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md"
                        />
                    </div>
                    <div>
                        <label htmlFor="summary" className="block text-sm font-medium text-gray-700">章节大纲 (可选)</label>
                        <textarea
                            name="summary"
                            id="summary"
                            rows={4}
                            value={config.summary}
                            onChange={handleChange}
                            placeholder="提供一些关于本章内容的关键词或简介，可以提升生成质量。"
                            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md"
                        />
                    </div>
                  <div className="flex justify-end space-x-4 pt-4">
                    <button
                        onClick={onClose}
                        className="text-gray-700 font-semibold py-2 px-4 rounded-md hover:bg-gray-100"
                    >
                      取消
                    </button>
                    <button
                        onClick={handleSubmit}
                        className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-md disabled:bg-gray-400"
                        disabled={isSubmitting}
                    >
                        {isSubmitting ? (isRegenerating ? '重新生成中...' : '创建中...') : (isRegenerating ? '重新生成' : '创建章节')}
                    </button>
                  </div>
                </div>
              </div>
        </div>
    );
} 