'use client';

import { useState, useEffect } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import Header from './components/Header';
import HomeView from './components/HomeView';
import MyWorksView from './components/MyWorksView';
import NovelView from './components/NovelView';
import InspirationLibraryView from './components/InspirationLibraryView';
import BlueprintView from './components/BlueprintView';
import QualityScoreView from './components/QualityScoreView';
import PipelineStatus from './components/PipelineStatus';
import ChapterView from './components/ChapterView';
import { Novel, Volume, Arc, Chapter } from './components/NovelView';
import AutoNovelModal from './components/AutoNovelModal';

type ChatMessage = {
  user: string;
  ai: string;
};

type MainView = 'home' | 'works' | 'novel' | 'library' | 'chapter' | 'blueprint' | 'editor' | 'pipeline';

type ChapterConfig = {
  title?: string;
  summary?: string;
  word_count_min?: number;
};

type Inspiration = {
  id: number;
  title: string;
  content: string;
};

type BlueprintAnalysis = {
  // Add properties as needed
  [key: string]: any;
};

const defaultConfig = {
  "novel_config": {
    "basic_settings": {
      "title": "示例小说标题",
      "total_word_count": 1200000,
      "chapter_word_count": 3000,  // 使用配置管理器中的默认值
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
    const view = searchParams.get('view') as MainView;
    const novelId = searchParams.get('novelId');
    const chapterId = searchParams.get('chapterId');
    const quality = searchParams.get('quality');
    const pipeline = searchParams.get('pipeline');

    if (view) {
      setMainView(view);
    }

    if (novelId) {
      const id = parseInt(novelId);
      setActiveNovel(novels.find(n => n.id === id) || null);
    }

    if (chapterId) {
      setViewingChapterId(parseInt(chapterId));
    }
  }, [searchParams, novels]);

  useEffect(() => {
    fetchNovels();
  }, []);

  const fetchNovels = async () => {
    setIsLoadingNovels(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/novels/');
      if (response.ok) {
        const data = await response.json();
        setNovels(data);
      }
    } catch (error) {
      console.error('Error fetching novels:', error);
    } finally {
      setIsLoadingNovels(false);
    }
  };

  const handleCreateNovel = async (title: string, concept: string) => {
    setIsSubmitting(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/novels/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, high_level_concept: concept }),
      });

      if (response.ok) {
        const newNovel = await response.json();
        setNovels([...novels, newNovel]);
        setIsModalOpen(false);
        setActiveNovel(newNovel);
        setMainView('novel');
        router.push(`/?view=novel&novelId=${newNovel.id}`);
      }
    } catch (error) {
      console.error('Error creating novel:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleCreateChapter = async (title: string, summary: string, wordCountMin: number, wordCountMax: number) => {
    if (!activeNovel) return;

    setIsSubmitting(true);
    try {
      const payload = {
        title,
        summary,
        word_count_min: wordCountMin,
      };

      let response;
      if (modalContext.type === 'create') {
        response = await fetch(`http://localhost:8000/api/v1/chapters/arc/${modalContext.arcId}/chapters/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
      } else {
        response = await fetch(`http://localhost:8000/api/v1/chapters/${modalContext.chapterId}/regenerate/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
      }

      if (response.ok) {
        await fetchNovels();
        setIsConfigModalOpen(false);
        setModalContext({ type: 'create' });
        setInitialModalConfig({});
      }
    } catch (error) {
      console.error('Error creating/regenerating chapter:', error);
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

      // 从配置中提取chapter_word_count并设置为word_count_min
      const chapterWordCount = config?.novel_config?.basic_settings?.chapter_word_count || 3000;

      const newNovelData = {
        title,
        high_level_concept,
        config: {
          ...config,
          word_count_min: chapterWordCount,  // 使用配置中的ChapterWordCount作为最小值
        },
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

  const handleDeleteNovel = async (novelId: number) => {
    if (window.confirm('确定要删除这部小说吗？')) {
      try {
        const response = await fetch(`http://localhost:8000/api/v1/novels/${novelId}`, {
          method: 'DELETE',
        });

        if (response.ok) {
          setNovels(novels.filter(n => n.id !== novelId));
          if (activeNovel?.id === novelId) {
            setActiveNovel(null);
            setMainView('home');
            router.push('/');
          }
        }
      } catch (error) {
        console.error('Error deleting novel:', error);
      }
    }
  };

  const handleOpenCreateChapterModal = (arcId: number, config: Partial<ChapterConfig> = {}) => {
    setModalContext({ type: 'create', arcId });
    setInitialModalConfig(config);
    setIsConfigModalOpen(true);
  };

  const handleOpenRegenerateChapterModal = (chapterId: number, config: Partial<ChapterConfig> = {}) => {
    setModalContext({ type: 'regenerate', chapterId });
    setInitialModalConfig(config);
    setIsConfigModalOpen(true);
  };

  const handleOpenInspirationModal = () => {
    setIsInspirationModalOpen(true);
    fetchInspirations();
  };

  const fetchInspirations = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/inspirations/');
      if (response.ok) {
        const data = await response.json();
        setInspirations(data);
      }
    } catch (error) {
      console.error('Error fetching inspirations:', error);
    }
  };

  const handleSaveInspiration = async (title: string, content: string) => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/inspirations/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, content }),
      });

      if (response.ok) {
        fetchInspirations();
      }
    } catch (error) {
      console.error('Error saving inspiration:', error);
    }
  };

  const handleDeleteInspiration = async (id: number) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/inspirations/${id}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        fetchInspirations();
      }
    } catch (error) {
      console.error('Error deleting inspiration:', error);
    }
  };

  const handleAnalyzeBlueprint = async (novelId: number) => {
    setIsAnalyzing(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/novels/${novelId}/analyze`);
      if (response.ok) {
        const data = await response.json();
        setAnalysis(data);
      }
    } catch (error) {
      console.error('Error analyzing blueprint:', error);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const renderMainContent = () => {
    switch (mainView) {
      case 'home':
        return (
          <HomeView 
            onChatSubmit={async (prompt: string) => {
              // Handle chat submission
              console.log('Chat submitted:', prompt);
            }}
            isSubmitting={false}
            novelConfig={novelConfig}
            onNovelConfigChange={setNovelConfig}
            chatHistory={chatHistory}
            onCreateNovel={handleCreateNovelFromConfig}
            onOpenAutoNovelModal={() => setIsAutoNovelModalOpen(true)}
          />
        );
      case 'works':
        return <MyWorksView 
          novels={novels} 
          onSelectNovel={(novel) => {
            setActiveNovel(novel);
            setMainView('novel');
            router.push(`/?view=novel&novelId=${novel.id}`);
          }} 
          onDeleteNovel={handleDeleteNovel} 
          onExportNovel={(novelId) => {
            // TODO: Implement export functionality
            console.log('Export novel:', novelId);
          }}
          onAnalyzeBlueprint={handleAnalyzeBlueprint}
          isLoading={isLoadingNovels} 
        />;
      case 'novel':
        return activeNovel ? (
          <NovelView 
            novel={activeNovel}
            onNovelUpdate={fetchNovels}
            onSelectChapter={(chapterId) => {
              setViewingChapterId(chapterId);
              setMainView('chapter');
              router.push(`/?view=chapter&chapterId=${chapterId}`);
            }}
            onCreateChapter={handleOpenCreateChapterModal}
            isSubmitting={isSubmitting}
          />
        ) : null;
      case 'library':
        return <InspirationLibraryView 
          inspirations={inspirations}
          onSaveInspiration={handleSaveInspiration}
          onDeleteInspiration={handleDeleteInspiration}
        />;
      case 'chapter':
        return viewingChapterId && activeNovel ? (
          <ChapterView 
            chapterId={viewingChapterId}
            novelId={activeNovel.id}
            onRegenerateChapter={handleOpenRegenerateChapterModal}
            onSelectChapter={(chapterId) => {
              setViewingChapterId(chapterId);
              router.push(`/?view=chapter&chapterId=${chapterId}`);
            }}
          />
        ) : null;
      case 'blueprint':
        return activeNovel ? (
          <BlueprintView 
            novel={activeNovel}
            onAnalyzeBlueprint={handleAnalyzeBlueprint}
            analysis={analysis}
            isAnalyzing={isAnalyzing}
          />
        ) : null;
      case 'editor':
        return activeNovel ? (
          <QualityScoreView 
            novel={activeNovel}
            onViewNovel={(novel) => {
              setActiveNovel(novel);
              setMainView('novel');
              router.push(`/?view=novel&novelId=${novel.id}`);
            }}
          />
        ) : null;
      case 'pipeline':
        return activeNovel ? (
          <PipelineStatus 
            novel={activeNovel}
            onViewNovel={(novel) => {
              setActiveNovel(novel);
              setMainView('novel');
              router.push(`/?view=novel&novelId=${novel.id}`);
            }}
          />
        ) : null;
      default:
        return null;
    }
  };

  return (
    <div className="bg-gray-50">
      <Header 
        onViewChange={setMainView} 
        currentView={mainView}
        activeNovel={activeNovel}
        onCreateNovel={handleCreateNovel}
        onOpenInspirationModal={handleOpenInspirationModal}
        onAutoNovelClick={() => setIsAutoNovelModalOpen(true)}
      />
      
      <main className="p-8">
        {renderMainContent()}
      </main>

      <AutoNovelModal
        isOpen={isAutoNovelModalOpen}
        onClose={() => setIsAutoNovelModalOpen(false)}
        onComplete={(novelId: number) => {
          // Handle auto novel completion
          console.log('Auto novel completed:', novelId);
          setIsAutoNovelModalOpen(false);
          // 刷新小说列表
          fetchNovels();
        }}
      />
    </div>
  );
}

export default HomeComponent;