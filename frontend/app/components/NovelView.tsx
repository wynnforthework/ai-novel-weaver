import React from 'react';

// Corresponds to backend/app/schemas/novel.py
export interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

export interface Arc {
  id: number;
  title: string;
  summary: string;
  chapters: Chapter[];
}

export interface Volume {
  id: number;
  title: string;
  blueprint: string;
  arcs: Arc[];
}

export interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
  config: {
    language: string;
    word_count_min: number;
    word_count_max: number;
  };
  volumes: Volume[];
}

interface NovelViewProps {
  novel: Novel;
}

export default function NovelView({ novel }: NovelViewProps) {
  return (
    <main className="flex-1 p-8 overflow-y-auto">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">{novel.title}</h1>
        <p className="text-gray-600 mb-8">{novel.high_level_concept}</p>

        <div className="space-y-8">
          {novel.volumes.length > 0 ? (
            novel.volumes.map((volume) => (
              <div key={volume.id} className="p-4 border rounded-lg">
                <h2 className="text-2xl font-semibold mb-4">{volume.title}</h2>
                <div className="space-y-6">
                  {volume.arcs.length > 0 ? (
                    volume.arcs.map((arc) => (
                      <div key={arc.id} className="p-4 border-l-2 border-gray-200 ml-4">
                        <h3 className="text-xl font-medium mb-3">{arc.title}</h3>
                        <ul className="space-y-2">
                          {arc.chapters.map((chapter) => (
                            <li key={chapter.id} className="flex justify-between items-center p-2 rounded-md hover:bg-gray-50">
                              <span className="text-gray-800">{chapter.title}</span>
                              <div className="flex space-x-2">
                                <button className="text-sm text-blue-600 hover:underline">编辑</button>
                                <button className="text-sm text-red-600 hover:underline">删除</button>
                              </div>
                            </li>
                          ))}
                        </ul>
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-gray-500">No arcs in this volume yet.</p>
                  )}
                </div>
              </div>
            ))
          ) : (
            <p className="text-center text-gray-500 py-10">
              This novel doesn't have any volumes yet. Start by creating one!
            </p>
          )}
        </div>
      </div>
    </main>
  );
} 