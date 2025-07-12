"use client";

import { useState, useEffect } from "react";
import Link from 'next/link';
import { useParams } from 'next/navigation';

interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

export default function ChapterView() {
  const params = useParams();
  const novelId = params.id;
  const chapterId = params.chapterId;

  const [chapter, setChapter] = useState<Chapter | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!chapterId) return;
    setIsLoading(true);
    fetch(`http://localhost:8000/api/v1/chapters/${chapterId}`)
      .then(res => {
        if (!res.ok) {
          throw new Error('Failed to fetch chapter data');
        }
        return res.json();
      })
      .then(data => {
        setChapter(data);
        setError(null);
      })
      .catch(e => {
        setError(e.message);
        console.error(e);
      })
      .finally(() => setIsLoading(false));
  }, [chapterId]);

  if (isLoading) {
    return <div className="text-center p-12 text-white">Loading chapter...</div>;
  }

  if (error) {
    return <div className="text-center p-12 text-red-500">Error: {error}</div>;
  }

  if (!chapter) {
    return <div className="text-center p-12 text-gray-500">Chapter not found.</div>;
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-start p-8 sm:p-16 md:p-24 bg-gray-900 text-white">
      <div className="w-full max-w-4xl">
        <div className="mb-8">
          <Link href={`/novels/${novelId}`} className="text-cyan-400 hover:text-cyan-300 transition-colors">
            &larr; Back to Table of Contents
          </Link>
        </div>
        <article className="bg-gray-800 p-8 sm:p-12 rounded-xl shadow-2xl">
          <header className="border-b-2 border-gray-700 pb-6 mb-8">
            <h1 className="text-4xl sm:text-5xl font-extrabold text-white mb-3">{chapter.title}</h1>
            <p className="text-lg text-gray-400">Version {chapter.version}</p>
          </header>
          <div className="prose prose-invert lg:prose-xl max-w-none prose-p:text-gray-300 prose-headings:text-white">
            <h2 className="text-3xl font-bold text-cyan-400 border-l-4 border-cyan-400 pl-4 mb-4">Summary</h2>
            <p className="italic text-gray-400 mb-10">{chapter.summary}</p>
            <h2 className="text-3xl font-bold text-cyan-400 border-l-4 border-cyan-400 pl-4 mb-4">Content</h2>
            <div className="whitespace-pre-wrap leading-relaxed">
              {chapter.content}
            </div>
          </div>
        </article>
      </div>
    </main>
  );
} 