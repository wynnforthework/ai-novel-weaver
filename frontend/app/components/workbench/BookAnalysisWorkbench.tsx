import React, { useState, useRef } from 'react';

interface AnalysisResult {
    overview: {
        title: string;
        author: string;
        genre: string;
        wordCount: number;
        summary: string;
    };
    plotStructure: {
        mainPlot: string;
        volumes: Array<{
            title: string;
            summary: string;
            chapters: Array<{
                title: string;
                summary: string;
                scenes: Array<{
                    description: string;
                    tags: string[];
                    characters: string[];
                    location: string;
                }>
            }>
        }>;
    };
    worldBuilding: {
        setting: string;
        powerSystem: string;
        factions: Array<{
            name: string;
            description: string;
            influence: string;
        }>;
        treasures: Array<{
            name: string;
            type: string;
            description: string;
            power: string;
        }>;
    };
    characters: Array<{
        name: string;
        role: string;
        description: string;
        personality: string;
        abilities: string[];
        relationships: Array<{
            target: string;
            relationship: string;
        }>;
    }>;
}

const BookAnalysisWorkbench: React.FC = () => {
    const [file, setFile] = useState<File | null>(null);
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
    const [error, setError] = useState<string | null>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
        const selectedFile = event.target.files?.[0];
        if (selectedFile) {
            if (!selectedFile.name.endsWith('.txt')) {
                setError('请选择TXT格式的文件');
                return;
            }
            setFile(selectedFile);
            setError(null);
        }
    };

    const analyzeBook = async () => {
        if (!file) return;

        setIsAnalyzing(true);
        setError(null);

        try {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch('http://localhost:8000/api/v1/book-analysis/analyze', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                throw new Error('分析失败，请重试');
            }

            const result = await response.json();
            setAnalysisResult(result.data);
        } catch (error) {
            console.error('Analysis error:', error);
            setError(error instanceof Error ? error.message : '分析过程中出现错误');
        } finally {
            setIsAnalyzing(false);
        }
    };

    return (
        <div className="h-full flex flex-col bg-gray-50">
            <div className="bg-white border-b px-6 py-4">
                <h2 className="text-xl font-bold text-gray-800">📚 一键拆书</h2>
                <p className="text-gray-600 text-sm mt-1">上传小说文件，AI将自动分析情节结构、人物关系和世界观设定</p>
            </div>

            <div className="flex-1 overflow-y-auto p-6">
                {!analysisResult ? (
                    <div className="max-w-2xl mx-auto">
                        <div className="bg-white rounded-lg shadow-sm border p-8">
                            <div className="text-center mb-8">
                                <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                                    <span className="text-2xl">📚</span>
                                </div>
                                <h3 className="text-lg font-semibold text-gray-800 mb-2">开始分析您的小说</h3>
                                <p className="text-gray-600">支持TXT格式文件，AI将深度分析小说的各个方面</p>
                            </div>

                            <div className="space-y-4">
                                <input
                                    ref={fileInputRef}
                                    type="file"
                                    accept=".txt"
                                    onChange={handleFileUpload}
                                    className="hidden"
                                />

                                <div
                                    onClick={() => fileInputRef.current?.click()}
                                    className="w-full py-8 px-4 border-2 border-dashed border-gray-300 rounded-lg hover:border-purple-400 transition-colors cursor-pointer text-center"
                                >
                                    {file ? (
                                        <div>
                                            <div className="text-green-600 text-lg mb-2">✓</div>
                                            <p className="text-gray-800 font-medium">{file.name}</p>
                                            <p className="text-gray-500 text-sm">点击重新选择文件</p>
                                        </div>
                                    ) : (
                                        <div>
                                            <div className="text-gray-400 text-3xl mb-2">📁</div>
                                            <p className="text-gray-600">点击选择TXT文件</p>
                                            <p className="text-gray-400 text-sm">或拖拽文件到此处</p>
                                        </div>
                                    )}
                                </div>

                                {error && (
                                    <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                                        <p className="text-red-600 text-sm">{error}</p>
                                    </div>
                                )}

                                {file && (
                                    <button
                                        onClick={analyzeBook}
                                        disabled={isAnalyzing}
                                        className="w-full bg-purple-600 hover:bg-purple-700 disabled:bg-gray-400 text-white font-semibold py-3 px-4 rounded-lg transition-colors"
                                    >
                                        {isAnalyzing ? (
                                            <div className="flex items-center justify-center">
                                                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                                                正在分析中...
                                            </div>
                                        ) : (
                                            '🚀 开始分析'
                                        )}
                                    </button>
                                )}
                            </div>
                        </div>
                    </div>
                ) : (
                    <div className="max-w-6xl mx-auto space-y-6">
                        {/* 分析结果展示 */}
                        <div className="bg-white rounded-lg shadow-sm border p-6">
                            <h3 className="text-lg font-semibold mb-4">📖 作品概览</h3>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div>
                                    <p><strong>书名：</strong>{analysisResult.overview.title}</p>
                                    <p><strong>作者：</strong>{analysisResult.overview.author}</p>
                                    <p><strong>类型：</strong>{analysisResult.overview.genre}</p>
                                    <p><strong>字数：</strong>{analysisResult.overview.wordCount.toLocaleString()}</p>
                                </div>
                                <div>
                                    <p><strong>内容简介：</strong></p>
                                    <p className="text-gray-600 text-sm mt-1">{analysisResult.overview.summary}</p>
                                </div>
                            </div>
                        </div>

                        {/* 情节结构 */}
                        <div className="bg-white rounded-lg shadow-sm border p-6">
                            <h3 className="text-lg font-semibold mb-4">📋 情节结构</h3>
                            <p className="text-gray-600 mb-4">{analysisResult.plotStructure.mainPlot}</p>
                            {analysisResult.plotStructure.volumes.map((volume, index) => (
                                <div key={index} className="mb-4 border-l-4 border-blue-500 pl-4">
                                    <h4 className="font-medium">{volume.title}</h4>
                                    <p className="text-sm text-gray-600">{volume.summary}</p>
                                </div>
                            ))}
                        </div>

                        {/* 人物关系 */}
                        <div className="bg-white rounded-lg shadow-sm border p-6">
                            <h3 className="text-lg font-semibold mb-4">👥 人物关系</h3>
                            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                                {analysisResult.characters.map((character, index) => (
                                    <div key={index} className="border rounded-lg p-4">
                                        <h4 className="font-medium">{character.name}</h4>
                                        <p className="text-sm text-blue-600">{character.role}</p>
                                        <p className="text-sm text-gray-600 mt-1">{character.personality}</p>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* 世界观设定 */}
                        <div className="bg-white rounded-lg shadow-sm border p-6">
                            <h3 className="text-lg font-semibold mb-4">🌍 世界观设定</h3>
                            <div className="space-y-4">
                                <div>
                                    <h4 className="font-medium">背景设定</h4>
                                    <p className="text-sm text-gray-600">{analysisResult.worldBuilding.setting}</p>
                                </div>
                                <div>
                                    <h4 className="font-medium">力量体系</h4>
                                    <p className="text-sm text-gray-600">{analysisResult.worldBuilding.powerSystem}</p>
                                </div>
                            </div>
                        </div>

                        <div className="text-center">
                            <button
                                onClick={() => {
                                    setAnalysisResult(null);
                                    setFile(null);
                                }}
                                className="bg-gray-600 hover:bg-gray-700 text-white font-semibold py-2 px-6 rounded-lg"
                            >
                                重新分析
                            </button>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default BookAnalysisWorkbench;




