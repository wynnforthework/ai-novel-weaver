import React from 'react';
import { Novel } from './NovelView'; // Re-using the novel type definition

interface MyWorksViewProps {
    novels: Novel[];
    onSelectNovel: (novel: Novel) => void;
    onAnalyzeBlueprint: (novelId: number) => void;
    onNewNovel: () => void;
    onDeleteNovel: (novelId: number) => void;
    onExportNovel: (novelId: number) => void;
    isAnalyzing: boolean;
}

export default function MyWorksView({ novels, onSelectNovel, onAnalyzeBlueprint, onNewNovel, onDeleteNovel, onExportNovel, isAnalyzing }: MyWorksViewProps) {
    return (
        <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
            <div className="max-w-6xl mx-auto">
                <div className="flex justify-between items-center mb-8">
                    <h1 className="text-3xl font-bold">我的作品</h1>
                    <button 
                        onClick={onNewNovel}
                        className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-md"
                    >
                        新建小说
                    </button>
                </div>

                {novels.length === 0 ? (
                    <div className="text-center py-20">
                        <h2 className="text-2xl font-bold mb-4">暂无作品</h2>
                        <p className="text-gray-600">点击右上角的“新建小说”开始你的创作之旅吧！</p>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                        {novels.map(novel => (
                            <div key={novel.id} className="bg-white rounded-lg shadow-md hover:shadow-xl transition-shadow p-6 flex flex-col justify-between">
                                <div>
                                    <h2 className="text-xl font-bold mb-2 truncate">{novel.title}</h2>
                                    <p className="text-gray-600 text-sm h-20 overflow-hidden text-ellipsis">
                                        {novel.high_level_concept || '暂无简介...'}
                                    </p>
                                </div>
                                <div className="mt-6 flex justify-end space-x-3">
                                    <button
                                        onClick={() => onExportNovel(novel.id)}
                                        className="text-sm bg-green-500 hover:bg-green-600 text-white font-semibold py-2 px-3 rounded-md transition-colors"
                                    >
                                        导出
                                    </button>
                                    <button
                                        onClick={() => onDeleteNovel(novel.id)}
                                        className="text-sm bg-red-500 hover:bg-red-600 text-white font-semibold py-2 px-3 rounded-md transition-colors"
                                    >
                                        删除
                                    </button>
                                    <button
                                        onClick={() => onAnalyzeBlueprint(novel.id)}
                                        disabled={isAnalyzing}
                                        className="text-sm bg-gray-200 hover:bg-gray-300 text-gray-800 font-semibold py-2 px-3 rounded-md disabled:bg-gray-400 transition-colors"
                                    >
                                        小说蓝图
                                    </button>
                                    <button
                                        onClick={() => onSelectNovel(novel)}
                                        className="text-sm bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-3 rounded-md transition-colors"
                                    >
                                        进入创作
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </main>
    );
} 