import React from 'react';

export interface BlueprintAnalysis {
  plot_coherence: string;
  scene_relevance: string;
  world_consistency: string;
  plot_progression: string;
  character_arc: string;
  thematic_development: string;
  timeline_consistency: string;
  character_voice_consistency: string;
  error?: string;
}

interface BlueprintViewProps {
  analysis: BlueprintAnalysis | null;
  novelTitle: string;
  onBack: () => void;
}

const analysisCriteriaMap: Record<keyof Omit<BlueprintAnalysis, 'error'>, string> = {
    plot_coherence: '情节连贯性',
    scene_relevance: '情景相关性',
    world_consistency: '世界一致性',
    plot_progression: '情节推进',
    character_arc: '人物弧光',
    thematic_development: '主旨升华',
    timeline_consistency: '时间线一致性',
    character_voice_consistency: '角色声音一致性',
};

export default function BlueprintView({ analysis, novelTitle, onBack }: BlueprintViewProps) {
  if (!analysis) {
    return (
      <div className="flex-1 p-8 flex justify-center items-center">
        <p className="text-gray-500">正在加载分析报告...</p>
      </div>
    );
  }

  if (analysis.error) {
    return (
        <div className="flex-1 p-8 flex flex-col justify-center items-center text-center">
            <h2 className="text-2xl font-bold mb-4 text-red-600">分析失败</h2>
            <p className="text-gray-600 mb-6">{analysis.error}</p>
            <button onClick={onBack} className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300">返回</button>
        </div>
    );
  }

  return (
    <main className="flex-1 p-8 overflow-y-auto bg-gray-100">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">《{novelTitle}》小说蓝图分析</h1>
          <button onClick={onBack} className="px-4 py-2 bg-white rounded-md hover:bg-gray-200 border">返回</button>
        </div>

        <div className="space-y-6">
          {Object.entries(analysisCriteriaMap).map(([key, title]) => (
            <div key={key} className="bg-white p-6 rounded-lg shadow-sm">
              <h2 className="text-xl font-semibold mb-3 text-gray-800">{title}</h2>
              <p className="text-gray-600 whitespace-pre-wrap leading-relaxed">
                {analysis[key as keyof BlueprintAnalysis] || '暂无分析'}
              </p>
            </div>
          ))}
        </div>
      </div>
    </main>
  );
} 