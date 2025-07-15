'use client';

import { useState, useEffect, Suspense } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import Header from './components/Header';
import NewNovelModal from './components/NewNovelModal';
import NovelView, { Novel } from './components/NovelView';
import ChapterView from './components/ChapterView';
import ChapterConfigModal, { ChapterConfig, ChapterBulkCreateConfig } from './components/ChapterConfigModal';
import InspirationModal from './components/InspirationModal';
import BlueprintView, { BlueprintAnalysis } from './components/BlueprintView';
import QualityScoreView from './components/QualityScoreView';
import MyWorksView from './components/MyWorksView';
import InspirationLibraryView, { Inspiration } from './components/InspirationLibraryView';
import HomeView from './components/HomeView';
import LoadingModal from './components/LoadingModal';
import AutoNovelModal from './components/AutoNovelModal';

type MainView = 'home' | 'works' | 'inspirations' | 'editor';

interface ChatMessage {
  user: string;
  ai: string;
}

const defaultConfig = {
  "novel_config": {
    "basic_settings": {
      "title": "示例小说标题",
      "total_word_count": 1200000,
      "chapter_word_count": 1500,
      "writing_style": "奇幻冒险",
      "narrative_perspective": "第一人称",
      "central_theme": "探索未知的旅程"
    },
    "world_building": {
      "era_setting": "神秘古代王国",
      "world_map": ["王都", "森林边境", "遗忘之谷"],
      "power_system": {
        "levels": ["初级", "中级", "高级"],
        "energy_source": "魔法精华",
        "cultivation_methods": ["炼体", "炼心"]
      },
      "social_structure": "贵族与平民并存",
      "special_rules": ["日夜法则", "魔法绑定"]
    },
    "plot_structure": {
      "central_conflict": "英雄 vs 暗黑领主",
      "core_hook": "未知力量即将觉醒",
      "main_quest": "寻找失落神器",
      "ending_type": "大团圆结局"
    },
    "character_system": {
      "protagonist": {
        "name": "示例主角",
        "appearance": "勇敢的战士",
        "personality_traits": ["忠诚", "坚毅"],
        "motivation": "拯救世界",
        "growth_arc": "从平民到传奇",
        "special_ability": "元素之力"
      },
      "antagonists": [
        {"name": "暗黑领主", "antagonist_type": "邪恶霸主", "conflict_point": "征服世界"}
      ],
      "supporting_characters": [
        {"role": "导师", "relation_to_protagonist": "指导者"}
      ]
    },
    "publication_settings": {
      "chapter_structure": {"hook_requirements": "开篇悬念", "cliffhanger_frequency": "50%"},
      "market_positioning": {"target_audience": "所有读者", "genre_tags": ["奇幻", "冒险"], "competitive_analysis": "经典奇幻元素"}
    },
    "creative_elements": {
      "signature_features": ["未知魔法系统", "反转情节"],
      "cultural_references": ["古典传说"],
      "unique_settings": ["浮空岛屿"]
    }
  }
};

function HomeComponent() {
  const router = useRouter();
  const searchParams = useSearchParams();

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
  const [novelConfig, setNovelConfig] = useState<object>(defaultConfig);
  const [isCreatingNovel, setIsCreatingNovel] = useState(false);
  
  // Auto novel modal state
  const [isAutoNovelModalOpen, setIsAutoNovelModalOpen] = useState(false);

  useEffect(() => {
    // This effect synchronizes the component state from the URL search params
    const view = searchParams.get('view') as MainView;
    const novelId = searchParams.get('novelId');
    const chapterId = searchParams.get('chapterId');
    const blueprint = searchParams.get('blueprint');
    const quality = searchParams.get('quality');

    if (view) {
      setMainView(view);
    } else {
      setMainView('home');
    }
    
    if (novelId) {
      // Find and set the active novel. Fetch if novels aren't loaded yet.
      const novel = novels.find(n => n.id === parseInt(novelId));
      if (novel) {
        setActiveNovel(novel);
        if (blueprint) {
          // 保留旧的蓝图分析功能
          setAnalysis(null);
          setIsAnalyzing(true);
          fetch(`http://localhost:8000/api/v1/novels/${novelId}/analyze-blueprint`, {
            method: 'POST',
          })
          .then(response => response.json())
          .then(data => {
            if (data.error) throw new Error(data.error);
            setAnalysis(data);
          })
          .catch(error => {
            const errorMessage = error instanceof Error ? error.message : 'An unknown error occurred.';
            setAnalysis({ error: errorMessage } as BlueprintAnalysis);
          })
          .finally(() => {
            setIsAnalyzing(false);
          });
        } else {
          // 如果没有blueprint参数，清除分析状态
          setAnalysis(null);
        }
      } else if (novels.length === 0) {
        fetchNovels(); // novels will be set, and this effect will re-run
      }
    } else {
      setActiveNovel(null);
    }

    if (chapterId) {
      setViewingChapterId(parseInt(chapterId));
    } else {
      setViewingChapterId(null);
    }

  }, [searchParams, novels]);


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
    // 临时使用简单的API端点
    fetch("http://localhost:8000/api/v1/novels/debug/simple")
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
    const newPath = view === 'home' ? '/' : `/?view=${view}`;
    router.push(newPath);
    // State will be updated by the useEffect listening to searchParams
  };
  
  const handleAnalyzeBlueprint = async (novelId: number) => {
    // 直接导航到小说蓝图页面
    router.push(`/?view=editor&novelId=${novelId}&quality=true`);
    
    const novel = novels.find(n => n.id === novelId);
    if (!novel) return;

    setActiveNovel(novel);
    setMainView('editor');
  };

  const handleChatSubmit = async (prompt: string) => {
    if (!novelConfig) {
      alert("小说配置丢失，无法提交。");
      return;
    }
    setIsSubmitting(true);
    // Add user prompt to chat history immediately for better UX
    setChatHistory(prev => [...prev, { user: prompt, ai: "正在思考..." }]);

    try {
        const response = await fetch('http://localhost:8000/api/v1/workspace/update-config-with-ai', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            // Pass the raw novelConfig object directly
            body: JSON.stringify({ prompt: prompt, config: novelConfig }),
        });
        
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'AI配置更新失败');
        }

        // The AI's response (the new config) becomes the new "AI message" in history.
        // We find the "Thinking..." message and replace it.
        setChatHistory(prev => prev.map(chat => 
            chat.ai === "正在思考..." ? { ...chat, ai: "配置已更新。" } : chat
        ));
        
        // The API now returns the updated config object directly.
        setNovelConfig(data);

    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'An unknown error occurred.';
        alert(errorMessage);
        // Update the "Thinking..." message with the error
        setChatHistory(prev => prev.map(chat => 
            chat.ai === "正在思考..." ? { ...chat, ai: `错误: ${errorMessage}` } : chat
        ));
    } finally {
        setIsSubmitting(false);
    }
  };

  const handleCreateNovelFromConfig = async (config: any) => {
    setIsCreatingNovel(true);
    try {
      // Extract title and high_level_concept from the nested config object
      const title = config?.novel_config?.basic_settings?.title || "未命名的小说";
      const high_level_concept = config?.novel_config?.basic_settings?.central_theme || "暂无简介";

      const newNovelData = {
        title,
        high_level_concept,
        config: config, // Send the whole config object
      };

      const createResponse = await fetch('http://localhost:8000/api/v1/novels/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newNovelData),
      });

      if (!createResponse.ok) {
        const errorData = await createResponse.json();
        throw new Error(errorData.detail || '创建小说失败');
      }

      const newNovel = await createResponse.json();

      // The backend now handles kickstarting in the same transaction.
      // We don't need a separate call.

      await fetchNovels(); // Refresh the list of novels
      // alert('小说创建并初始化成功!'); // Replaced with modal
      router.push(`/?view=editor&novelId=${newNovel.id}&quality=true`); // Navigate directly to the quality score page
      
    } catch (error) {
       const errorMessage = error instanceof Error ? error.message : 'An unknown error occurred.';
       alert(`创建小说时出错: ${errorMessage}`);
    } finally {
      setIsCreatingNovel(false);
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
      // Navigate to the inspirations view
      router.push('/?view=inspirations');

    } catch (error) {
      console.error(error);
      alert(error instanceof Error ? error.message : 'An unknown error occurred.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleAutoNovelComplete = (novelId: number) => {
    // Navigate to the completed novel
    router.push(`/?view=editor&novelId=${novelId}`);
    fetchNovels(); // Refresh the novels list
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

  const handleConfigModalSubmit = async (config: ChapterBulkCreateConfig) => {
    // Close the modal immediately
    setIsConfigModalOpen(false);

    let url: string;
    let errorMsg: string;

    if (modalContext.type === 'regenerate') {
      url = `http://localhost:8000/api/v1/chapters/${modalContext.chapterId}/regenerate`;
      errorMsg = "重新生成章节失败";
    } else if (config.count > 1) {
      url = `http://localhost:8000/api/v1/chapters/arcs/${modalContext.arcId}/bulk-create-chapters`;
      errorMsg = "批量创建章节失败";
    } else {
      url = `http://localhost:8000/api/v1/chapters/arcs/${modalContext.arcId}/chapters`;
      errorMsg = "创建章节失败";
    }
    
    try {
      await handleApiCall(url, 'POST', config, errorMsg);
      // The modal is already closed, just refresh the data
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

  const handleExportNovel = (novelId: number) => {
    const novelToExport = novels.find(n => n.id === novelId);
    if (!novelToExport) {
      alert("未找到要导出的的小说！");
      return;
    }

    let fullText = `小说标题: ${novelToExport.title}\n\n`;
    fullText += `简介: ${novelToExport.high_level_concept}\n\n`;
    fullText += "========================================\n\n";

    novelToExport.volumes.forEach(volume => {
      volume.arcs.forEach(arc => {
        arc.chapters.forEach(chapter => {
          fullText += `章节标题: ${chapter.title}\n\n`;
          fullText += `正文:\n${chapter.content}\n\n`;
          fullText += "----------------------------------------\n\n";
        });
      });
    });

    const blob = new Blob([fullText], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${novelToExport.title}.txt`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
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
        const prevChapterId = allChapters[currentIndex - 1].id;
        router.push(`/?view=editor&novelId=${activeNovel.id}&chapterId=${prevChapterId}`);
    } else if (direction === 'next' && currentIndex < allChapters.length - 1) {
        const nextChapterId = allChapters[currentIndex + 1].id;
        router.push(`/?view=editor&novelId=${activeNovel.id}&chapterId=${nextChapterId}`);
    }
  };

  const handleSelectNovel = (novel: Novel) => {
    // 确保清除任何blueprint参数，直接进入小说编辑器
    setAnalysis(null); // 清除蓝图分析状态
    router.push(`/?view=editor&novelId=${novel.id}`);
    // State will be updated by the useEffect
  };

  const handleSelectChapter = (chapterId: number) => {
    const novelId = activeNovel?.id;
    if (novelId) {
      router.push(`/?view=editor&novelId=${novelId}&chapterId=${chapterId}`);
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
  
  const refreshActiveNovel = () => {
    if (activeNovel) {
      fetchNovels();
    }
  };
  
  useEffect(() => {
    fetchNovels();
  }, []);

  useEffect(() => {
    // When the main novels list is updated, find the latest version of the
    // active novel and update the activeNovel state to avoid staleness.
    if (activeNovel) {
      const updatedActiveNovel = novels.find(n => n.id === activeNovel.id);
      if (updatedActiveNovel) {
        // Simple stringify comparison to avoid infinite loops from object reference changes
        if (JSON.stringify(activeNovel) !== JSON.stringify(updatedActiveNovel)) {
           setActiveNovel(updatedActiveNovel);
        }
      } else {
        // The active novel might have been deleted
        setActiveNovel(null);
      }
    }
  }, [novels, activeNovel]);

  const renderMainContent = () => {
    if (mainView === 'home') {
      return <HomeView 
        onChatSubmit={handleChatSubmit} 
        chatHistory={chatHistory}
        novelConfig={novelConfig}
        onNovelConfigChange={setNovelConfig}
        isSubmitting={isSubmitting}
        onCreateNovel={handleCreateNovelFromConfig}
        onOpenAutoNovelModal={() => setIsAutoNovelModalOpen(true)}
      />;
    }
    if (mainView === 'works') {
      return (
        <MyWorksView 
          novels={novels}
          isLoading={isLoadingNovels}
          onSelectNovel={handleSelectNovel}
          onDeleteNovel={handleDeleteNovel}
          onExportNovel={handleExportNovel}
          onAnalyzeBlueprint={handleAnalyzeBlueprint}
        />
      );
    }

    if (mainView === 'inspirations') {
        return <InspirationLibraryView 
          inspirations={inspirations} 
          onGenerateInspiration={() => setIsInspirationModalOpen(true)} 
        />;
    }
    
    if (mainView === 'editor') {
        if (isAnalyzing || !activeNovel) return <main className="flex-1 p-8 flex justify-center items-center"><p className="text-gray-500">{isAnalyzing ? '正在分析小说...' : '返回作品列表...'}</p></main>;
        
        // 检查是否显示小说蓝图页面
        const quality = searchParams.get('quality');
        if (quality) {
          return <QualityScoreView 
            novelId={activeNovel.id} 
            novelTitle={activeNovel.title || ''} 
            onBack={() => router.push('/?view=works')} 
          />;
        }
        
        if (analysis) return <BlueprintView analysis={analysis} novelTitle={activeNovel.title || ''} onBack={() => router.push('/?view=works')} />;
        if (viewingChapterId) {
          const allChapters = activeNovel.volumes.flatMap(v => v.arcs).flatMap(a => a.chapters);
          const chapter = allChapters.find(c => c.id === viewingChapterId);
          if (chapter) {
            const currentIndex = allChapters.findIndex(c => c.id === viewingChapterId);
            const hasPrev = currentIndex > 0;
            const hasNext = currentIndex < allChapters.length - 1;
            return <ChapterView chapter={chapter} onBack={() => router.push(`/?view=editor&novelId=${activeNovel.id}`)} onSave={handleSaveChapterContent} onRegenerate={handleOpenRegenerateChapterModal} onNavigate={handleNavigation} hasPrev={hasPrev} hasNext={hasNext} />;
          }
        }
        return <NovelView 
          novel={activeNovel} 
          onNovelUpdate={fetchNovels} 
          onSelectChapter={handleSelectChapter} 
          onCreateChapter={handleOpenCreateChapterModal} 
          isSubmitting={isSubmitting} 
        />;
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
        isSubmitting={isSubmitting}
      />
      <InspirationModal
        isOpen={isInspirationModalOpen}
        onClose={() => setIsInspirationModalOpen(false)}
        onSubmit={handleInspirationSubmit}
        isSubmitting={isSubmitting}
      />
      <LoadingModal 
        isOpen={isCreatingNovel}
        message="正在创建小说并初始化内容，请稍候..."
      />
      <AutoNovelModal
        isOpen={isAutoNovelModalOpen}
        onClose={() => setIsAutoNovelModalOpen(false)}
        onComplete={handleAutoNovelComplete}
      />
    </div>
  );
}

export default function Home() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      <HomeComponent />
    </Suspense>
  );
}