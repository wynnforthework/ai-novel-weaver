'use client';

import { useState, useEffect } from 'react';
import Header from './components/Header';
import NewNovelModal from './components/NewNovelModal';
import NovelView, { Novel } from './components/NovelView';
import ChapterView from './components/ChapterView';
import ChapterConfigModal, { ChapterConfig } from './components/ChapterConfigModal';
import InspirationModal from './components/InspirationModal';
import BlueprintView, { BlueprintAnalysis } from './components/BlueprintView';
import MyWorksView from './components/MyWorksView';
import InspirationLibraryView, { Inspiration } from './components/InspirationLibraryView';
import HomeView from './components/HomeView';

type MainView = 'home' | 'works' | 'inspirations' | 'editor';

interface ChatMessage {
  user: string;
  ai: string;
}

export default function Home() {
  const [novels, setNovels] = useState<Novel[]>([]);
  const [activeNovel, setActiveNovel] = useState<Novel | null>(null);
  const [isLoadingNovels, setIsLoadingNovels] = useState(true);
  const [viewingChapterId, setViewingChapterId] = useState<number | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  
  const [isConfigModalOpen, setIsConfigModalOpen] = useState(false);
  const [modalContext, setModalContext] = useState<{ type: 'create' | 'regenerate', arcId?: number, chapterId?: number }>({ type: 'create' });
  const [initialModalConfig, setInitialModalConfig] = useState<Partial<ChapterConfig>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [isInspirationModalOpen, setIsInspirationModalOpen] = useState(false);
  const [inspirations, setInspirations] = useState<Inspiration[]>([]);

  const [analysis, setAnalysis] = useState<BlueprintAnalysis | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // New state to control the main view
  const [mainView, setMainView] = useState<MainView>('home');
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);

  const fetchInspirations = () => {
    fetch("http://localhost:8000/api/v1/workspace/inspirations")
      .then((res) => res.json())
      .then((data: Inspiration[]) => {
        setInspirations(data.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()));
      })
      .catch((err) => {
        console.error("Failed to fetch inspirations:", err);
        setInspirations([]);
      });
  };

  const fetchNovels = () => {
    setIsLoadingNovels(true);
    fetch("http://localhost:8000/api/v1/novels/")
      .then((res) => res.json())
      .then((data: Novel[]) => {
        setNovels(data);
      })
      .catch((err) => {
        console.error("Failed to fetch novels:", err);
        setNovels([]);
      })
      .finally(() => {
        setIsLoadingNovels(false);
      });
  };

  const handleNavigate = (view: 'home' | 'works' | 'inspirations') => {
    setMainView(view);
    setActiveNovel(null);
    setViewingChapterId(null);
    setAnalysis(null);
    if(view === 'works' && novels.length === 0) {
        fetchNovels();
    }
    if (view === 'inspirations') {
        fetchInspirations();
    }
  };
  
  const handleAnalyzeBlueprint = async (novelId: number) => {
    const novel = novels.find(n => n.id === novelId);
    if (!novel) return;

    setActiveNovel(novel);
    setAnalysis(null);
    setIsAnalyzing(true);
    setMainView('editor');
    try {
      const response = await fetch(`http://localhost:8000/api/v1/novels/${novelId}/analyze-blueprint`, {
        method: 'POST',
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Failed to analyze novel.');
      setAnalysis(data);
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'An unknown error occurred.';
      setAnalysis({ error: errorMessage } as BlueprintAnalysis);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleChatSubmit = async (prompt: string) => {
    setIsSubmitting(true);
    // For the home page, we'll use a default novel_id for generic commands.
    // This assumes a novel with id=1 exists, or the endpoint can handle it.
    const novelId = activeNovel ? activeNovel.id : 1; 
    try {
        const response = await fetch('http://localhost:8000/api/v1/assistant/command', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ novel_id: novelId, command: prompt }),
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to process command.');
        }
        setChatHistory(prev => [...prev, { user: prompt, ai: data.response }]);
    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'An unknown error occurred.';
        alert(errorMessage);
        setChatHistory(prev => [...prev, { user: prompt, ai: `Error: ${errorMessage}` }]);
    } finally {
        setIsSubmitting(false);
    }
  };

  const handleInspirationSubmit = async (idea: string) => {
    setIsSubmitting(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/workspace/generate-inspiration', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ idea }),
      });
      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to generate inspiration.');
      }
      const newInspiration = await response.json();
      setInspirations([newInspiration, ...inspirations]);
      setIsInspirationModalOpen(false);
      handleNavigate('inspirations');

    } catch (error) {
      console.error(error);
      alert(error instanceof Error ? error.message : 'An unknown error occurred.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleOpenInspirationModal = () => {
    setIsInspirationModalOpen(true);
  };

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
    const chapter = activeNovel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters).find(c => c.id === viewingChapterId);
    if (chapter) {
        setModalContext({ type: 'regenerate', chapterId: viewingChapterId });
        setInitialModalConfig({ title: chapter.title, summary: chapter.summary });
        setIsConfigModalOpen(true);
    }
  };

  const handleConfigModalSubmit = async (config: ChapterConfig) => {
    const url = modalContext.type === 'create' && modalContext.arcId
      ? `http://localhost:8000/api/v1/chapters/arcs/${modalContext.arcId}/chapters`
      : `http://localhost:8000/api/v1/chapters/${modalContext.chapterId}/regenerate`;
    
    const errorMsg = modalContext.type === 'create' ? "创建章节失败" : "重新生成章节失败";

    try {
      await handleApiCall(url, 'POST', config, errorMsg);
      setIsConfigModalOpen(false);
      refreshActiveNovel();
    } catch (error) {
      // Error is already handled by handleApiCall
    }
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
        if (method !== 'DELETE') {
            return await response.json();
        }
    } catch (error) {
        console.error(error);
        alert(error instanceof Error ? error.message : errorMsg);
        throw error;
    } finally {
        setIsSubmitting(false);
    }
  };

  const handleDeleteChapter = async (chapterId: number) => {
    if (window.confirm("你确定要删除这一章吗？这个操作无法撤销。")) {
        try {
            await handleApiCall(
                `http://localhost:8000/api/v1/chapters/${chapterId}`,
                'DELETE',
                {},
                "删除章节失败"
            );
            refreshActiveNovel(); // Refresh to show the updated chapter list
        } catch (error) {
            // Error is already alerted in handleApiCall
        }
    }
  };

  const handleDeleteNovel = async (novelId: number) => {
    if (window.confirm("你确定要删除这部小说吗？所有章节和内容都将被永久删除，这个操作无法撤销。")) {
      try {
        await handleApiCall(
          `http://localhost:8000/api/v1/novels/${novelId}`,
          'DELETE',
          {},
          "删除小说失败"
        );
        fetchNovels(); // Refresh the list after deletion
      } catch (error) {
        // Error is already handled by handleApiCall
      }
    }
  };

  const handleUpdateChapterTitle = async (chapterId: number, newTitle: string) => {
    const chapter = activeNovel?.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters).find(c => c.id === chapterId);
    if (!chapter) return;
    
    await handleApiCall(
      `http://localhost:8000/api/v1/chapters/${chapterId}`,
      'PUT',
      { ...chapter, title: newTitle },
      "更新标题失败"
    );
    refreshActiveNovel();
  };

  const findChapter = (chapterId: number) => {
    if (!activeNovel) return null;
    return activeNovel.volumes
        .flatMap(v => v.arcs)
        .flatMap(a => a.chapters)
        .find(c => c.id === chapterId);
  };

  const handleNavigation = (direction: 'prev' | 'next') => {
    if (!activeNovel || !viewingChapterId) return;
    const allChapters = activeNovel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters);
    const currentIndex = allChapters.findIndex(c => c.id === viewingChapterId);
    
    if (direction === 'prev' && currentIndex > 0) {
        setViewingChapterId(allChapters[currentIndex - 1].id);
    } else if (direction === 'next' && currentIndex < allChapters.length - 1) {
        setViewingChapterId(allChapters[currentIndex + 1].id);
    }
  };

  const handleSelectNovel = (novel: Novel) => {
    setActiveNovel(novel);
    setMainView('editor');
  };

  const refreshActiveNovel = () => {
    if (activeNovel) {
        // This function is no longer needed as handleSelectNovel updates activeNovel
    }
  };

  const handleSaveChapterContent = async (chapterId: number, newContent: string) => {
    const chapterToSave = findChapter(chapterId);
    if (!chapterToSave) {
        alert("无法找到要保存的章节。");
        return;
    }
    try {
        await handleApiCall(
            `http://localhost:8000/api/v1/chapters/${chapterId}`,
            'PUT',
            { title: chapterToSave.title, summary: chapterToSave.summary, content: newContent },
            "保存失败"
        );
        alert("保存成功！");
        refreshActiveNovel();
    } catch (error) {
      // Error handled in API call
    }
  };
  
  useEffect(() => {
    fetchNovels();
  }, []);

  const renderMainContent = () => {
    if (mainView === 'home') {
      return <HomeView onChatSubmit={handleChatSubmit} history={chatHistory} isSubmitting={isSubmitting} />;
    }
    if (mainView === 'works') {
        return <MyWorksView 
          novels={novels} 
          onSelectNovel={handleSelectNovel} 
          onAnalyzeBlueprint={handleAnalyzeBlueprint} 
          onNewNovel={() => setIsModalOpen(true)}
          onDeleteNovel={handleDeleteNovel}
          isAnalyzing={isAnalyzing} 
        />;
    }

    if (mainView === 'inspirations') {
        return <InspirationLibraryView 
          inspirations={inspirations} 
          onGenerateInspiration={() => setIsInspirationModalOpen(true)} 
        />;
    }
    
    if (mainView === 'editor') {
        if (isAnalyzing || !activeNovel) return <main className="flex-1 p-8 flex justify-center items-center"><p className="text-gray-500">{isAnalyzing ? '正在分析小说...' : '返回作品列表...'}</p></main>;
        if (analysis) return <BlueprintView analysis={analysis} novelTitle={activeNovel.title || ''} onBack={() => handleNavigate('works')} />;
        if (viewingChapterId) {
          const chapter = activeNovel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters).find(c => c.id === viewingChapterId);
          if (chapter) return <ChapterView chapter={chapter} onBack={() => setViewingChapterId(null)} onSave={handleSaveChapterContent} onRegenerate={handleOpenRegenerateChapterModal} onNavigate={handleNavigation} hasPrev={false} hasNext={false} />;
        }
        return <NovelView novel={activeNovel} onNovelUpdate={fetchNovels} onSelectChapter={setViewingChapterId} onCreateChapter={handleOpenCreateChapterModal} />;
    }
  };

  return (
    <div className="flex flex-col h-screen bg-white font-sans">
      <Header onNavigate={handleNavigate} />
      <div className="flex flex-1 overflow-hidden">
        {renderMainContent()}
      </div>
      <NewNovelModal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} onNovelCreated={fetchNovels} />
      <ChapterConfigModal 
        isOpen={isConfigModalOpen}
        onClose={() => setIsConfigModalOpen(false)}
        onSubmit={handleConfigModalSubmit}
        initialConfig={initialModalConfig}
        isRegenerating={modalContext.type === 'regenerate'}
      />
      <InspirationModal
        isOpen={isInspirationModalOpen}
        onClose={() => setIsInspirationModalOpen(false)}
        onSubmit={handleInspirationSubmit}
        isSubmitting={isSubmitting}
      />
    </div>
  );
}