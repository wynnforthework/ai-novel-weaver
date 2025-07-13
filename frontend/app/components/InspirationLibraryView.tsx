import React, { useState } from 'react';

export interface Inspiration {
    id: number;
    idea: string;
    blueprint: string;
    created_at: string;
}

interface InspirationLibraryViewProps {
    inspirations: Inspiration[];
    onGenerateInspiration: () => void;
}

export default function InspirationLibraryView({ inspirations, onGenerateInspiration }: InspirationLibraryViewProps) {
    const [selectedInspiration, setSelectedInspiration] = useState<Inspiration | null>(null);

    if (selectedInspiration) {
        return (
            <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
                <div className="max-w-4xl mx-auto">
                    <div className="flex justify-between items-center mb-6">
                        <div>
                            <button onClick={() => setSelectedInspiration(null)} className="text-sm text-blue-600 hover:underline mb-2">← 返回灵感库</button>
                            <h1 className="text-2xl font-bold">灵感详情</h1>
                        </div>
                    </div>
                    <div className="bg-white p-6 rounded-lg shadow-sm">
                        <h2 className="text-xl font-semibold mb-3 text-gray-800">核心想法</h2>
                        <p className="text-gray-600 mb-6">{selectedInspiration.idea}</p>
                        <h2 className="text-xl font-semibold mb-3 text-gray-800">生成的大纲</h2>
                        <p className="text-gray-600 whitespace-pre-wrap leading-relaxed">
                            {selectedInspiration.blueprint}
                        </p>
                    </div>
                </div>
            </main>
        );
    }

    return (
        <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
            <div className="max-w-6xl mx-auto">
                <div className="flex justify-between items-center mb-8">
                    <h1 className="text-3xl font-bold">灵感库</h1>
                    <button
                        onClick={onGenerateInspiration}
                        className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-md"
                    >
                        生成新灵感
                    </button>
                </div>
                
                {inspirations.length === 0 ? (
                    <div className="text-center py-20">
                        <p className="text-gray-500">这里空空如也。点击右上角的“生成新灵感”按钮来创建你的第一个小说大纲吧！</p>
                    </div>
                ) : (
                    <div className="space-y-4">
                        {inspirations.map(inspiration => (
                            <div key={inspiration.id} className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-6 cursor-pointer" onClick={() => setSelectedInspiration(inspiration)}>
                                <h2 className="text-xl font-bold mb-2 truncate text-blue-700">{inspiration.idea}</h2>
                                <p className="text-gray-600 text-sm h-12 overflow-hidden text-ellipsis">
                                    {inspiration.blueprint}
                                </p>
                                <p className="text-xs text-gray-400 mt-4">
                                    {new Date(inspiration.created_at).toLocaleString()}
                                </p>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </main>
    );
} 