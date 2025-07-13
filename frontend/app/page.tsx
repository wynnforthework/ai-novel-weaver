'use client';

import { useState, useEffect } from 'react';
import Header from './components/Header';
import LeftSidebar from './components/LeftSidebar';
import NewNovelModal from './components/NewNovelModal';
import NovelView, { Novel, Chapter } from './components/NovelView'; // Import full Novel interface
import ChapterView from './components/ChapterView';
import ChapterConfigModal, { ChapterConfig } from './components/ChapterConfigModal';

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
  const [viewingChapterId, setViewingChapterId] = useState<number | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false); // For NewNovelModal
  
  // State for the new ChapterConfigModal
  const [isConfigModalOpen, setIsConfigModalOpen] = useState(false);
  const [modalContext, setModalContext] = useState<{ type: 'create' | 'regenerate', arcId?: number, chapterId?: number }>({ type: 'create' });
  const [initialModalConfig, setInitialModalConfig] = useState<Partial<ChapterConfig>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleOpenCreateChapterModal = (arcId: number) => {
    if (!activeNovel) return;
    const totalChapters = activeNovel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters).length;
    const defaultTitle = `第${totalChapters + 1}章`;

    setModalContext({ type: 'create', arcId });
    setInitialModalConfig({ title: defaultTitle, summary: '' });
    setIsConfigModalOpen(true);
  };

  const handleOpenRegenerateChapterModal = () => {
    if (!activeNovel || !viewingChapterId) return;
    const chapter = findChapter(viewingChapterId);
    if (chapter) {
        setModalContext({ type: 'regenerate', chapterId: viewingChapterId });
        setInitialModalConfig({ title: chapter.title, summary: chapter.summary });
        setIsConfigModalOpen(true);
    }
  };

  const handleConfigModalSubmit = async (config: ChapterConfig) => {
    if (modalContext.type === 'create' && modalContext.arcId) {
        await handleApiCall(
            `http://localhost:8000/api/v1/chapters/arcs/${modalContext.arcId}/chapters`,
            'POST',
            config,
            "创建章节失败"
        );
    } else if (modalContext.type === 'regenerate' && modalContext.chapterId) {
        await handleApiCall(
            `http://localhost:8000/api/v1/chapters/${modalContext.chapterId}/regenerate`,
            'POST',
            config,
            "重新生成章节失败"
        );
    }
    setIsConfigModalOpen(false);
    refreshActiveNovel();
  };
  
  const handleApiCall = async (url: string, method: string, body: any, errorMsg: string) => {
    setIsSubmitting(true);
    try {
        const response = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || errorMsg);
        }
    } catch (error) {
        console.error(error);
        alert(error instanceof Error ? error.message : errorMsg);
        throw error; // re-throw to prevent closing modal etc.
    } finally {
        setIsSubmitting(false);
    }
  }

  const findChapter = (chapterId: number) => {
    if (!activeNovel) return null;
    return activeNovel.volumes
        .flatMap(v => v.arcs)
        .flatMap(a => a.chapters)
        .find(c => c.id === chapterId);
  }

  const handleNavigation = (direction: 'prev' | 'next') => {
    if (!activeNovel || !viewingChapterId) return;
    const allChapters = activeNovel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters);
    const currentIndex = allChapters.findIndex(c => c.id === viewingChapterId);
    
    if (direction === 'prev' && currentIndex > 0) {
        setViewingChapterId(allChapters[currentIndex - 1].id);
    } else if (direction === 'next' && currentIndex < allChapters.length - 1) {
        setViewingChapterId(allChapters[currentIndex + 1].id);
    }
  }

  const handleSelectNovel = async (novelSummary: NovelSummary | null) => {
    if (!novelSummary) {
      setActiveNovel(null);
      setViewingChapterId(null);
      return;
    }

    // If the selected novel is already active, deselect it.
    if (activeNovel?.id === novelSummary.id) {
        setActiveNovel(null);
        setViewingChapterId(null);
        return;
    }

    setIsLoadingNovel(true);
    setActiveNovel(null); // Clear previous novel while loading
    setViewingChapterId(null);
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

  const refreshActiveNovel = () => {
    if (activeNovel) {
        // A bit of a hack to re-trigger the fetch in handleSelectNovel
        const currentId = activeNovel.id;
        const currentTitle = activeNovel.title;
        setActiveNovel(null); 
        handleSelectNovel({ id: currentId, title: currentTitle });
    }
  }

  const handleSaveChapterContent = async (chapterId: number, newContent: string) => {
    if (!activeNovel) return;

    // Find the chapter to get its other details for the PUT request
    const chapterToSave = activeNovel.volumes
      .flatMap(v => v.arcs)
      .flatMap(a => a.chapters)
      .find(c => c.id === chapterId);

    if (!chapterToSave) {
        alert("无法找到要保存的章节。");
        return;
    }

    try {
        const response = await fetch(`http://localhost:8000/api/v1/chapters/${chapterId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: chapterToSave.title,
                summary: chapterToSave.summary,
                content: newContent
            }),
        });
        if (!response.ok) throw new Error("保存失败");
        
        // Optimistically update the local state to feel faster
        const updatedNovel = JSON.parse(JSON.stringify(activeNovel));
        const chapterInState = updatedNovel.volumes
            .flatMap((v: any) => v.arcs)
            .flatMap((a: any) => a.chapters)
            .find((c: any) => c.id === chapterId);
        if(chapterInState) chapterInState.content = newContent;
        setActiveNovel(updatedNovel);

        alert("保存成功！");

    } catch (error) {
        console.error(error);
        alert("保存章节内容时出错。");
        // Optionally, refetch to revert optimistic update
        refreshActiveNovel();
    }
  }
  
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

    if (activeNovel && viewingChapterId) {
        const chapter = findChapter(viewingChapterId);
        const allChapters = activeNovel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters);
        const currentIndex = allChapters.findIndex(c => c.id === viewingChapterId);
        
        if (chapter) {
            return <ChapterView 
                chapter={chapter} 
                onBack={() => setViewingChapterId(null)}
                onSave={handleSaveChapterContent}
                onRegenerate={handleOpenRegenerateChapterModal}
                onNavigate={handleNavigation}
                hasPrev={currentIndex > 0}
                hasNext={currentIndex < allChapters.length - 1}
            />;
        }
    }

    if (activeNovel) {
      return <NovelView 
        novel={activeNovel} 
        onNovelUpdate={refreshActiveNovel} 
        onSelectChapter={(id: number) => setViewingChapterId(id)}
        onCreateChapter={handleOpenCreateChapterModal}
      />;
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
      <ChapterConfigModal
        isOpen={isConfigModalOpen}
        onClose={() => setIsConfigModalOpen(false)}
        onSubmit={handleConfigModalSubmit}
        initialConfig={initialModalConfig}
        isRegenerating={modalContext.type === 'regenerate'}
      />
    </div>
  );
}