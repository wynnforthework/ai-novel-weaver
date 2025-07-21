'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { Separator } from '@/components/ui/separator';
import { cn } from '@/lib/utils';
import { Upload, FileText, Eye, Trash2, Download, BookOpen, Users, Globe, FileCheck } from 'lucide-react';
import PageLayout from './layout/PageLayout';

interface PlotSegment {
  id: string;
  title: string;
  content: string;
  tags: string[];
  chapter_start?: number;
  chapter_end?: number;
  position: string;
}

interface Character {
  id: string;
  name: string;
  role: string;
  description: string;
  personality: string[];
  abilities: string[];
  relationships: Record<string, string>;
}

interface WorldElement {
  id: string;
  name: string;
  type: string;
  description: string;
  importance: string;
}

interface BookOutline {
  id: string;
  type: string;
  title: string;
  content: string;
  level: number;
}

interface AnalysisResult {
  id: string;
  novel_title: string;
  plot_segments: PlotSegment[];
  characters: Character[];
  world_elements: WorldElement[];
  outlines: BookOutline[];
  summary: string;
  created_at: string;
  status: string;
}

interface AnalysisListItem {
  id: string;
  title: string;
  status: string;
  created_at: string;
  plot_count: number;
  character_count: number;
  world_element_count: number;
}

export default function BookAnalysisWorkbench() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisId, setAnalysisId] = useState<string | null>(null);
  const [analysisStatus, setAnalysisStatus] = useState<string>('');
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [analysisList, setAnalysisList] = useState<AnalysisListItem[]>([]);
  const [activeTab, setActiveTab] = useState<'upload' | 'list' | 'result'>('upload');
  const [selectedAnalysis, setSelectedAnalysis] = useState<string | null>(null);

  // 加载分析列表
  useEffect(() => {
    loadAnalysisList();
  }, []);

  // 如果有正在进行的分析，定期检查状态
  useEffect(() => {
    if (analysisId && analysisStatus === 'processing') {
      const interval = setInterval(() => {
        checkAnalysisStatus(analysisId);
      }, 2000);
      return () => clearInterval(interval);
    }
  }, [analysisId, analysisStatus]);

  const loadAnalysisList = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/book-analysis/list');
      if (response.ok) {
        const data = await response.json();
        setAnalysisList(data);
      }
    } catch (error) {
      console.error('加载分析列表失败:', error);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile && selectedFile.name.endsWith('.txt')) {
      setFile(selectedFile);
    } else {
      alert('请选择txt格式的文件');
    }
  };

  const handleUpload = async () => {
    if (!file) {
      alert('请先选择文件');
      return;
    }

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('http://localhost:8000/api/v1/book-analysis/upload', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setAnalysisId(data.analysis_id);
        setAnalysisStatus('uploaded');
        
        // 开始分析
        await startAnalysis(data.analysis_id);
      } else {
        throw new Error('上传失败');
      }
    } catch (error) {
      console.error('上传失败:', error);
      alert('上传失败，请重试');
    } finally {
      setUploading(false);
    }
  };

  const startAnalysis = async (id: string) => {
    setAnalyzing(true);
    setAnalysisStatus('processing');
    try {
      const response = await fetch('http://localhost:8000/api/v1/book-analysis/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          analysis_id: id,
          analysis_type: 'full'
        }),
      });

      if (response.ok) {
        // 开始轮询状态
        checkAnalysisStatus(id);
      } else {
        throw new Error('开始分析失败');
      }
    } catch (error) {
      console.error('开始分析失败:', error);
      alert('开始分析失败，请重试');
      setAnalyzing(false);
      setAnalysisStatus('failed');
    }
  };

  const checkAnalysisStatus = async (id: string) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/book-analysis/status/${id}`);
      if (response.ok) {
        const data = await response.json();
        setAnalysisStatus(data.status);
        
        if (data.status === 'completed') {
          setAnalyzing(false);
          await loadAnalysisResult(id);
          setActiveTab('result');
          loadAnalysisList(); // 刷新列表
        } else if (data.status === 'failed') {
          setAnalyzing(false);
          alert('分析失败，请重试');
        }
      }
    } catch (error) {
      console.error('检查状态失败:', error);
    }
  };

  const loadAnalysisResult = async (id: string) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/book-analysis/result/${id}`);
      if (response.ok) {
        const data = await response.json();
        setAnalysisResult(data);
        setSelectedAnalysis(id);
      }
    } catch (error) {
      console.error('加载分析结果失败:', error);
    }
  };

  const handleViewResult = async (id: string) => {
    await loadAnalysisResult(id);
    setActiveTab('result');
  };

  const renderUploadSection = () => (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Upload className="w-5 h-5" />
          上传小说文件
        </CardTitle>
        <CardDescription>
          支持TXT格式文件，AI将深度分析小说的各个方面
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* 文件上传区域 */}
        <div
          className={cn(
            "border-2 border-dashed rounded-lg p-8 text-center transition-colors cursor-pointer",
            file ? "border-green-300 bg-green-50" : "border-muted-foreground/25 hover:border-muted-foreground/50"
          )}
          onClick={() => document.getElementById('file-upload')?.click()}
        >
          <input
            type="file"
            accept=".txt"
            onChange={handleFileChange}
            className="hidden"
            id="file-upload"
          />

          {file ? (
            <div className="space-y-2">
              <FileCheck className="w-12 h-12 text-green-600 mx-auto" />
              <div>
                <p className="font-medium text-green-900">{file.name}</p>
                <p className="text-sm text-green-700">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                <p className="text-xs text-muted-foreground mt-1">点击重新选择文件</p>
              </div>
            </div>
          ) : (
            <div className="space-y-2">
              <FileText className="w-12 h-12 text-muted-foreground mx-auto" />
              <div>
                <p className="font-medium">点击选择文件或拖拽文件到此处</p>
                <p className="text-sm text-muted-foreground">仅支持 .txt 格式</p>
              </div>
            </div>
          )}
        </div>

        {/* 操作按钮 */}
        <div className="flex gap-3">
          <Button
            onClick={handleUpload}
            disabled={!file || uploading || analyzing}
            className="flex-1"
            size="lg"
          >
            {uploading ? '上传中...' : analyzing ? '分析中...' : '开始分析'}
          </Button>

          {file && (
            <Button
              variant="outline"
              onClick={() => setFile(null)}
              size="lg"
            >
              重新选择
            </Button>
          )}
        </div>

        {/* 进度指示 */}
        {(uploading || analyzing) && (
          <Card className="bg-muted/50">
            <CardContent className="pt-6">
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary"></div>
                  <p className="text-sm font-medium">
                    {uploading ? '正在上传文件...' : '正在分析小说，请稍候...'}
                  </p>
                </div>
                {analyzing && (
                  <div className="space-y-2">
                    <Progress value={33} className="h-2" />
                    <p className="text-xs text-muted-foreground">
                      状态: {analysisStatus}
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        )}
      </CardContent>
    </Card>
  );

  const renderAnalysisList = () => (
    <div className="space-y-4">
      {analysisList.length === 0 ? (
        <Card>
          <CardContent className="pt-6">
            <div className="text-center py-8">
              <FileText className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <p className="text-muted-foreground">暂无分析记录</p>
              <p className="text-sm text-muted-foreground mt-1">上传小说文件开始分析</p>
            </div>
          </CardContent>
        </Card>
      ) : (
        analysisList.map((item) => (
          <Card key={item.id} className="hover:shadow-md transition-shadow">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div className="flex-1 space-y-2">
                  <div className="flex items-center gap-2">
                    <h3 className="font-medium">{item.title}</h3>
                    <Badge
                      variant={
                        item.status === 'completed' ? 'default' :
                        item.status === 'processing' ? 'secondary' : 'destructive'
                      }
                    >
                      {item.status === 'completed' ? '已完成' :
                       item.status === 'processing' ? '处理中' : '失败'}
                    </Badge>
                  </div>

                  <p className="text-sm text-muted-foreground">
                    创建时间: {new Date(item.created_at).toLocaleString()}
                  </p>

                  <div className="flex gap-4 text-sm">
                    <div className="flex items-center gap-1">
                      <Globe className="w-3 h-3" />
                      <span>情节: {item.plot_count}</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <Users className="w-3 h-3" />
                      <span>角色: {item.character_count}</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <BookOpen className="w-3 h-3" />
                      <span>世界元素: {item.world_element_count}</span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  {item.status === 'completed' && (
                    <Button
                      onClick={() => handleViewResult(item.id)}
                      size="sm"
                      className="gap-2"
                    >
                      <Eye className="w-4 h-4" />
                      查看结果
                    </Button>
                  )}
                  <Button
                    variant="outline"
                    size="sm"
                    className="gap-2"
                  >
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))
      )}
    </div>
  );

  const renderAnalysisResult = () => {
    if (!analysisResult) return null;

    return (
      <div className="space-y-6">
        {/* 小说概览 */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-bold mb-4 text-gray-800">{analysisResult.novel_title}</h2>
          <p className="text-gray-600 mb-4">{analysisResult.summary}</p>
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{analysisResult.plot_segments.length}</div>
              <div className="text-gray-500">情节片段</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">{analysisResult.characters.length}</div>
              <div className="text-gray-500">角色</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">{analysisResult.world_elements.length}</div>
              <div className="text-gray-500">世界元素</div>
            </div>
          </div>
        </div>

        {/* 情节片段 */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-bold mb-4 text-gray-800">情节片段</h3>
          <div className="space-y-4">
            {analysisResult.plot_segments.map((segment) => (
              <div key={segment.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-start justify-between mb-2">
                  <h4 className="font-medium text-gray-900">{segment.title}</h4>
                  <span className="text-sm text-gray-500">{segment.position}</span>
                </div>
                <p className="text-gray-600 mb-3">{segment.content}</p>
                <div className="flex flex-wrap gap-2">
                  {segment.tags.map((tag) => (
                    <span key={tag} className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-xs">
                      {tag}
                    </span>
                  ))}
                </div>
                {segment.chapter_start && (
                  <p className="text-sm text-gray-500 mt-2">
                    章节范围: {segment.chapter_start} - {segment.chapter_end}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* 角色信息 */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-bold mb-4 text-gray-800">角色信息</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {analysisResult.characters.map((character) => (
              <div key={character.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium text-gray-900">{character.name}</h4>
                  <span className="text-sm text-gray-500">{character.role}</span>
                </div>
                <p className="text-gray-600 mb-3">{character.description}</p>
                <div className="space-y-2">
                  <div>
                    <span className="text-sm font-medium text-gray-700">性格:</span>
                    <div className="flex flex-wrap gap-1 mt-1">
                      {character.personality.map((trait) => (
                        <span key={trait} className="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs">
                          {trait}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div>
                    <span className="text-sm font-medium text-gray-700">能力:</span>
                    <div className="flex flex-wrap gap-1 mt-1">
                      {character.abilities.map((ability) => (
                        <span key={ability} className="px-2 py-1 bg-purple-100 text-purple-800 rounded-full text-xs">
                          {ability}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* 世界元素 */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-bold mb-4 text-gray-800">世界元素</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {analysisResult.world_elements.map((element) => (
              <div key={element.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium text-gray-900">{element.name}</h4>
                  <span className="text-sm text-gray-500">{element.type}</span>
                </div>
                <p className="text-gray-600 mb-2">{element.description}</p>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                  element.importance === '重要' ? 'bg-red-100 text-red-800' :
                  element.importance === '一般' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-gray-100 text-gray-800'
                }`}>
                  {element.importance}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* 大纲 */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-xl font-bold mb-4 text-gray-800">小说大纲</h3>
          <div className="space-y-4">
            {analysisResult.outlines
              .sort((a, b) => a.level - b.level)
              .map((outline) => (
                <div key={outline.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-medium text-gray-900">{outline.title}</h4>
                    <span className="text-sm text-gray-500">{outline.type}</span>
                  </div>
                  <p className="text-gray-600">{outline.content}</p>
                </div>
              ))}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="page-layout">
      <PageLayout maxWidth="2xl">
        {/* 页面标题 */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2 flex items-center gap-3">
            <BookOpen className="w-8 h-8" />
            一键拆书工作台
          </h1>
          <p className="text-muted-foreground">上传小说文件，AI自动分析情节、角色、世界观等要素</p>
        </div>

        {/* 标签页 */}
        <Tabs value={activeTab} onValueChange={(value) => setActiveTab(value as any)}>
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="upload" className="flex items-center gap-2">
              <Upload className="w-4 h-4" />
              上传文件
            </TabsTrigger>
            <TabsTrigger value="list" className="flex items-center gap-2">
              <FileText className="w-4 h-4" />
              分析历史
            </TabsTrigger>
            <TabsTrigger
              value="result"
              disabled={!analysisResult}
              className="flex items-center gap-2"
            >
              <Eye className="w-4 h-4" />
              分析结果
            </TabsTrigger>
          </TabsList>

          <TabsContent value="upload" className="mt-6">
            {renderUploadSection()}
          </TabsContent>

          <TabsContent value="list" className="mt-6">
            {renderAnalysisList()}
          </TabsContent>

          <TabsContent value="result" className="mt-6">
            {renderAnalysisResult()}
          </TabsContent>
        </Tabs>
      </PageLayout>
    </div>
  );
}