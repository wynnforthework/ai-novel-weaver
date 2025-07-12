'use client';

import { useState, useEffect } from 'react';
import Header from './components/Header';
import LeftSidebar from './components/LeftSidebar';
import ChatCanvas from './components/ChatCanvas';
import RightSidebar from './components/RightSidebar';
import NewNovelModal from './components/NewNovelModal';

interface Novel {
  id: number;
  title: string;
  high_level_concept: string;
}

export default function Home() {
  const [novels, setNovels] = useState<Novel[]>([]);
  const [activeNovel, setActiveNovel] = useState<Novel | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const fetchNovels = () => {
    setIsLoading(true);
    fetch("http://localhost:8000/api/v1/novels")
      .then((res) => res.json())
      .then((data) => {
        setNovels(data);
        if (!activeNovel && data.length > 0) {
            setActiveNovel(data[0]);
        }
      })
      .catch((err) => {
        console.error("Failed to fetch novels:", err);
      })
      .finally(() => {
        setIsLoading(false);
      });
  };

  useEffect(() => {
    fetchNovels();
  }, []);


  return (
    <div className="h-screen w-screen bg-white flex flex-col font-sans text-gray-900">
      <Header onNewNovelClick={() => setIsModalOpen(true)} />
      <div className="flex flex-1 overflow-hidden">
        <LeftSidebar 
            novels={novels} 
            isLoading={isLoading} 
            activeNovel={activeNovel}
            onSelectNovel={setActiveNovel}
        />
        <ChatCanvas activeNovel={activeNovel} />
        <RightSidebar />
      </div>
      <NewNovelModal 
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onNovelCreated={fetchNovels}
      />
      <footer className="text-center py-2 text-xs text-gray-500 border-t border-gray-200">
        © 2023 AI小说创作助手. All rights reserved.
      </footer>
    </div>
  );
}