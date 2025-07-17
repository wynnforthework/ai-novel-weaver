import React from 'react';
import { Novel } from './NovelView'; // Re-using the novel type definition

interface MyWorksViewProps {
    novels?: Novel[];
    isLoading: boolean;
    onSelectNovel: (novel: Novel) => void;
    onDeleteNovel: (novelId: number) => void;
    onExportNovel: (novelId: number) => void;
    onAnalyzeBlueprint: (novelId: number) => void;
}

export default function MyWorksView({ novels = [], isLoading, onSelectNovel, onDeleteNovel, onExportNovel, onAnalyzeBlueprint }: MyWorksViewProps) {
    console.log(novels)
    
    if (isLoading) {
        return <div className="text-center p-10">加载中...</div>;
    }

    return (
        <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
            <div className="max-w-6xl mx-auto">
                <h1 className="text-3xl font-bold mb-6">我的作品</h1>
                {novels.length === 0 ? (
                    <div className="text-center py-20 bg-white rounded-lg shadow">
                        <p className="text-gray-500">您还没有任何作品。</p>
                        <p className="text-gray-400 text-sm mt-2">点击“首页”开始创作您的第一部小说吧！</p>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {Array.isArray(novels) ? novels.map(novel => (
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
                                        className="text-sm bg-purple-200 hover:bg-purple-300 text-purple-800 font-semibold py-2 px-3 rounded-md disabled:bg-gray-400 transition-colors"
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
                        )) : null}
                    </div>
                )}
            </div>
        </main>
    );
} 