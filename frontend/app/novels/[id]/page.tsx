"use client";

import { useState, useEffect } from "react";
import Link from 'next/link';

// Define TypeScript interfaces for our data structures
// In a real app, these would be in a shared file
interface Chapter {
  id: number;
  title: string;
  summary: string;
  content: string;
  version: number;
}

interface Arc {
  id: number;
  chapters: Chapter[];
}

interface Volume {
  id: number;
  arcs: Arc[];
}

interface Novel {
  id: number;
  title: string;
  volumes: Volume[];
}

// The component receives props, including the `params` from the dynamic route
export default function NovelWorkspace({ params }: { params: { id: string } }) {
  const novelId = params.id;
  const [novel, setNovel] = useState<Novel | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchNovel = () => {
    if (!novelId) return;
    setIsLoading(true);
    fetch(`http://localhost:8000/api/v1/novels/${novelId}`)
      .then(res => {
        if (!res.ok) {
            throw new Error('Failed to fetch novel data');
        }
        return res.json()
      })
      .then(data => {
        setNovel(data);
        setError(null);
      })
      .catch(e => {
          setError(e.message);
          console.error(e);
      })
      .finally(() => setIsLoading(false));
  };

  // Fetch the initial novel data when the component mounts
  useEffect(() => {
    fetchNovel();
  }, [novelId]);


  const handleRunCycle = async () => {
    setIsGenerating(true);
    setError(null);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/workspace/run-cycle/${novelId}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data: Novel = await response.json();
      setNovel(data); // Refresh the novel data with the response
    } catch (e: any) {
      setError(e.message);
      console.error("Failed to run cycle:", e);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleDeleteChapter = async (chapterId: number) => {
    if (window.confirm('Are you sure you want to delete this chapter?')) {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/chapters/${chapterId}`, {
          method: 'DELETE',
        });
        if (response.ok) {
          fetchNovel(); // Re-fetch the novel to update the chapter list
        } else {
          const err = await response.json();
          setError(`Failed to delete chapter: ${err.detail || 'Unknown error'}`);
        }
      } catch (e: any) {
        setError(e.message);
      }
    }
  };
  
  const allChapters = novel?.volumes.flatMap(v => v.arcs.flatMap(a => a.chapters)) || [];

  if (isLoading && !novel) {
      return <div className="text-center p-8 text-white">Loading workspace...</div>
  }
  if (error && !novel) {
      return <div className="text-center p-8 text-red-500">Error: {error}</div>
  }

  return (
    <main className="flex min-h-screen flex-col items-center p-8 bg-gray-900 text-white">
      <div className="w-full max-w-5xl">
        <header className="text-center mb-8 relative">
          <Link href="/" className="absolute top-0 left-0 bg-gray-700 hover:bg-gray-600 text-white font-semibold py-2 px-4 rounded-md transition-colors">
            &larr; Back to Home
          </Link>
          <h1 className="text-5xl font-extrabold text-cyan-400">{novel?.title || "Novel Workspace"}</h1>
          <p className="text-lg text-gray-400 mt-4">
            This is your workspace. Generate new chapters or review existing ones.
          </p>
        </header>

        <div className="text-center mb-10">
          <button
            onClick={handleRunCycle}
            disabled={isGenerating}
            className="px-8 py-4 bg-cyan-600 text-white font-bold text-lg rounded-lg shadow-lg hover:bg-cyan-700 focus:outline-none focus:ring-2 focus:ring-cyan-500 focus:ring-opacity-75 disabled:bg-gray-500 disabled:cursor-not-allowed transition-all duration-300 transform hover:scale-105"
          >
            {isGenerating ? "Generating..." : "✨ Generate Next Chapter"}
          </button>
          {error && <p className="text-red-500 mt-4">Error: {error}</p>}
        </div>

        <div className="bg-gray-800 p-8 rounded-xl shadow-2xl">
          {novel ? (
            <div>
              <h2 className="text-3xl font-bold mb-6 border-b-2 border-gray-700 pb-3">Table of Contents</h2>
              <div className="space-y-4">
                {allChapters.length > 0 ? (
                  allChapters.sort((a,b) => a.id - b.id).map((chapter) => (
                    <div key={chapter.id} className="flex justify-between items-center bg-gray-700/50 p-4 rounded-lg hover:bg-gray-700 transition-colors">
                      <Link href={`/novels/${novelId}/chapters/${chapter.id}`} className="flex-grow">
                        <h3 className="text-2xl font-semibold text-cyan-400 hover:text-cyan-300">{chapter.title} (v{chapter.version})</h3>
                        <p className="text-gray-400 italic mt-1">{chapter.summary}</p>
                      </Link>
                      <button
                        onClick={() => handleDeleteChapter(chapter.id)}
                        className="ml-4 bg-red-600 hover:bg-red-700 text-white font-bold py-2 px-4 rounded transition-colors"
                      >
                        Delete
                      </button>
                    </div>
                  ))
                ) : (
                  <p className="text-center text-gray-500 py-8">No chapters generated yet. Click the button to start!</p>
                )}
              </div>
            </div>
          ) : (
            <div className="text-center text-gray-500 py-8">
              The story awaits.
            </div>
          )}
        </div>
      </div>
    </main>
  );
} 