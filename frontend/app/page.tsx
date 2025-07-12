"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
}

interface NovelFormProps {
  onNovelCreated: (novel: Novel) => void;
}

const NovelForm: React.FC<NovelFormProps> = ({ onNovelCreated }) => {
  const [title, setTitle] = useState("");
  const [concept, setConcept] = useState("");
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title || !concept) {
      setError("Please provide both a title and a concept.");
      return;
    }
    setError(null);

    const response = await fetch("http://localhost:8000/api/v1/novels", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: title,
        high_level_concept: concept,
      }),
    });

    if (response.ok) {
      const newNovel = await response.json();
      onNovelCreated(newNovel);
    } else {
      setError("Failed to create novel.");
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
        <input
        type="text"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Novel Title"
        className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-cyan-500 text-white"
        />
        <textarea
        value={concept}
        onChange={(e) => setConcept(e.target.value)}
        placeholder="High-Level Concept (e.g., A sci-fi thriller about...)"
        className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-cyan-500 text-white"
        rows={4}
        />
        <button type="submit" className="w-full px-6 py-3 bg-cyan-600 text-white font-bold rounded-lg shadow-md hover:bg-cyan-700 transition-colors">
        Create Novel
        </button>
        {error && <p className="text-red-500 text-sm mt-2">{error}</p>}
    </form>
  )
}


const useNovels = () => {
  const [novels, setNovels] = useState<Novel[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchNovels = () => {
    setIsLoading(true);
    fetch("http://localhost:8000/api/v1/novels")
      .then((res) => res.json())
      .then((data) => {
        setNovels(data);
      })
      .catch((err) => {
        setError("Failed to fetch novels.");
        console.error(err);
      })
      .finally(() => {
        setIsLoading(false);
      });
  };

  useEffect(() => {
    fetchNovels();
  }, []);

  const handleDeleteNovel = async (novelId: number) => {
    if (window.confirm('Are you sure you want to delete this novel? This action cannot be undone.')) {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/novels/${novelId}`, {
          method: 'DELETE',
        });
        if (response.ok) {
          fetchNovels();
        } else {
          console.error('Failed to delete novel');
        }
      } catch (error) {
        console.error('Error deleting novel:', error);
      }
    }
  };

  return { novels, isLoading, error, fetchNovels, handleDeleteNovel };
};

const Home = () => {
  const { novels, isLoading, error, fetchNovels, handleDeleteNovel } = useNovels();
  const router = useRouter();

  const handleNovelCreated = (novel: Novel) => {
    // Navigate to the new novel's page
    router.push(`/novels/${novel.id}`);
  };

  return (
    <main className="flex min-h-screen flex-col items-center justify-start p-24 bg-gray-900 text-white">
      <h1 className="text-4xl font-bold mb-8">AI Novel Weaver</h1>
      <div className="w-full max-w-4xl">
        <div className="bg-gray-800 p-8 rounded-xl shadow-2xl mb-12">
          <h2 className="text-3xl font-bold text-white mb-6">Create a New World</h2>
          <p className="text-gray-400 mb-6">Define the core concept of your story and let the AI bring it to life.</p>
          <NovelForm onNovelCreated={handleNovelCreated} />
        </div>
        
        <h2 className="text-3xl font-semibold mb-6 text-center">Your Novels</h2>
        {isLoading && <p className="text-center">Loading novels...</p>}
        {error && <p className="text-center text-red-500">{error}</p>}
        {!isLoading && !error && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {novels.length > 0 ? (
              novels.map((novel) => (
               <div key={novel.id} className="bg-gray-800 p-6 rounded-lg shadow-lg hover:shadow-cyan-500/30 transition-shadow duration-300 flex flex-col justify-between">
                 <div>
                    <Link href={`/novels/${novel.id}`} className="block">
                      <h3 className="text-2xl font-bold text-cyan-400 hover:text-cyan-300 transition-colors">{novel.title}</h3>
                      <p className="text-gray-400 mt-2 h-24 overflow-hidden">{novel.high_level_concept}</p>
                    </Link>
                  </div>
                  <div className="mt-6 flex justify-end">
                    <button
                      onClick={() => handleDeleteNovel(novel.id)}
                      className="bg-red-600 hover:bg-red-700 text-white font-semibold py-2 px-4 rounded-md transition-colors"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-center col-span-full">You haven't created any novels yet.</p>
            )}
          </div>
        )}
      </div>
    </main>
  );
};

export default Home;