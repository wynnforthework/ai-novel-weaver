'use client';

import { useState, useEffect } from 'react';
import Header from './components/Header';
import LeftSidebar from './components/LeftSidebar';
import ChatCanvas from './components/ChatCanvas'; // Keep for now, might be removed or repurposed
import RightSidebar from './components/RightSidebar';
import NewNovelModal from './components/NewNovelModal';
import NovelView, { Novel } from './components/NovelView'; // Import full Novel interface

// Summary interface for the list in the sidebar
interface NovelSummary {
  id: number;
  title: string;
}

export default function Home() {
  const [novels, setNovels] = useState<NovelSummary[]>([]);
  const [activeNovel, setActiveNovel] = useState<Novel | null>(null);
  const [isLoadingNovels, setIsLoadingNovels] = useState(true); // For the initial list
  const [isLoadingNovel, setIsLoadingNovel] = useState(false); // For loading a single novel's details
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleSelectNovel = async (novelSummary: NovelSummary | null) => {
    if (!novelSummary) {
      setActiveNovel(null);
      return;
    }

    if (activeNovel?.id === novelSummary.id) return; // Avoid refetching the same novel

    setIsLoadingNovel(true);
    setActiveNovel(null); // Clear previous novel while loading
    try {
      const res = await fetch(`http://localhost:8000/api/v1/novels/${novelSummary.id}`);
      if (!res.ok) {
        throw new Error(`Failed to fetch novel with id ${novelSummary.id}`);
      }
      const data: Novel = await res.json();
      setActiveNovel(data);
    } catch (err) {
      console.error(err);
      // Optionally, set an error state to show in the UI
    } finally {
      setIsLoadingNovel(false);
    }
  };
  
  const fetchNovels = () => {
    setIsLoadingNovels(true);
    fetch("http://localhost:8000/api/v1/novels")
      .then((res) => res.json())
      .then((data: NovelSummary[]) => {
        setNovels(data);
        if (data.length > 0) {
          // If no novel is active, or the active one is no longer in the list, select the first one.
          const currentActiveNovelInList = data.find(n => n.id === activeNovel?.id);
          if (!currentActiveNovelInList) {
             handleSelectNovel(data[0]);
          }
        } else {
          setActiveNovel(null); // No novels, so clear active one
        }
      })
      .catch((err) => {
        console.error("Failed to fetch novels:", err);
        setNovels([]); // Clear novels on error
      })
      .finally(() => {
        setIsLoadingNovels(false);
      });
  };

  useEffect(() => {
    fetchNovels();
  }, []); // Run only once on mount

  const renderCenterPanel = () => {
    if (isLoadingNovel) {
      return (
        <main className="flex-1 p-8 flex justify-center items-center">
          <p className="text-gray-500">Loading novel...</p>
        </main>
      );
    }

    if (activeNovel) {
      return <NovelView novel={activeNovel} />;
    }

    // When no novel is selected
    return (
      <main className="flex-1 p-8 flex flex-col justify-center items-center text-center">
        <h2 className="text-2xl font-semibold mb-4">欢迎使用 AI 小说创作助手</h2>
        <p className="text-gray-600">
          请从左侧列表中选择一个项目开始，或者点击“新建项目”创建一个新的小说。
        </p>
      </main>
    );
  }

  return (
    <div className="h-screen w-screen bg-white flex flex-col font-sans text-gray-900">
      <Header onNewNovelClick={() => setIsModalOpen(true)} />
      <div className="flex flex-1 overflow-hidden">
        <LeftSidebar 
            novels={novels} 
            isLoading={isLoadingNovels} 
            activeNovel={activeNovel}
            onSelectNovel={handleSelectNovel}
        />
        {renderCenterPanel()}
        <RightSidebar onClearDatabase={fetchNovels} />
      </div>
      <NewNovelModal 
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onNovelCreated={() => {
          setIsModalOpen(false);
          fetchNovels(); // Refetch the list to include the new novel
        }}
      />
      <footer className="text-center py-2 text-xs text-gray-500 border-t border-gray-200">
        © 2024 AI小说创作助手. All rights reserved.
      </footer>
    </div>
  );
}