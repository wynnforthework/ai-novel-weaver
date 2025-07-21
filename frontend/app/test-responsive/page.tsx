'use client';

import React from 'react';
import ModernNavigation from '../components/layout/ModernNavigation';
import PageLayout from '../components/layout/PageLayout';
import NovelCard from '../components/layout/NovelCard';
import { NovelGrid, FeatureGrid, TwoColumnGrid } from '../components/layout/ResponsiveGrid';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { BookOpen, Smartphone, Monitor, Tablet } from 'lucide-react';

// 模拟小说数据
const mockNovels = [
  {
    id: 1,
    title: '修仙传说',
    high_level_concept: '一个现代程序员穿越到修仙世界，用编程思维修炼的故事。',
    config: {
      language: 'chinese',
      word_count_min: 50000,
      word_count_max: 100000,
    },
    volumes: [{ id: 1 }, { id: 2 }],
  },
  {
    id: 2,
    title: '星际征途',
    high_level_concept: '人类在星际时代的冒险故事，充满科技与未知的探索。',
    config: {
      language: 'chinese',
      word_count_min: 80000,
      word_count_max: 150000,
    },
    volumes: [{ id: 1 }, { id: 2 }, { id: 3 }],
  },
  {
    id: 3,
    title: '魔法学院',
    high_level_concept: '在魔法学院中学习魔法的少年少女们的成长故事。',
    config: {
      language: 'chinese',
      word_count_min: 60000,
      word_count_max: 120000,
    },
    volumes: [{ id: 1 }],
  },
];

export default function TestResponsivePage() {
  return (
    <div className="page-layout">
      <ModernNavigation currentView="test" />
      <PageLayout>
        {/* 页面标题 */}
        <div className="mb-8">
          <h1 className="text-responsive-xl font-bold text-foreground mb-2">
            响应式设计测试页面
          </h1>
          <p className="text-responsive-base text-muted-foreground">
            测试不同设备和分辨率下的显示效果
          </p>
        </div>

        {/* 设备指示器 */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Monitor className="w-5 h-5" />
              当前设备视图
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex gap-4">
              <Badge variant="outline" className="mobile-only">
                <Smartphone className="w-3 h-3 mr-1" />
                手机视图
              </Badge>
              <Badge variant="outline" className="hidden sm:block md:hidden">
                <Tablet className="w-3 h-3 mr-1" />
                平板视图
              </Badge>
              <Badge variant="outline" className="desktop-only">
                <Monitor className="w-3 h-3 mr-1" />
                桌面视图
              </Badge>
            </div>
          </CardContent>
        </Card>

        {/* 响应式网格测试 */}
        <div className="space-y-8">
          <section>
            <h2 className="text-responsive-lg font-semibold mb-4">小说卡片网格</h2>
            <NovelGrid>
              {mockNovels.map((novel) => (
                <NovelCard
                  key={novel.id}
                  novel={novel}
                  onWorkbench={(id) => console.log('Workbench:', id)}
                  onView={(id) => console.log('View:', id)}
                  onDelete={(id) => console.log('Delete:', id)}
                />
              ))}
            </NovelGrid>
          </section>

          <section>
            <h2 className="text-responsive-lg font-semibold mb-4">功能特性网格</h2>
            <FeatureGrid>
              <Card>
                <CardHeader>
                  <CardTitle>一键写小说</CardTitle>
                  <CardDescription>AI自动生成完整小说</CardDescription>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground">
                    输入创意想法，AI将自动生成完整的小说内容。
                  </p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle>一键拆书</CardTitle>
                  <CardDescription>智能分析小说结构</CardDescription>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground">
                    上传小说文件，AI自动分析情节、角色、世界观。
                  </p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle>创作工作台</CardTitle>
                  <CardDescription>专业的写作环境</CardDescription>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground">
                    提供完整的小说创作和编辑工具。
                  </p>
                </CardContent>
              </Card>
            </FeatureGrid>
          </section>

          <section>
            <h2 className="text-responsive-lg font-semibold mb-4">表单响应式测试</h2>
            <TwoColumnGrid>
              <Card>
                <CardHeader>
                  <CardTitle>基本信息</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <label className="text-sm font-medium">小说标题</label>
                    <Input placeholder="输入小说标题" className="mt-1" />
                  </div>
                  <div>
                    <label className="text-sm font-medium">作者</label>
                    <Input placeholder="输入作者名称" className="mt-1" />
                  </div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle>详细描述</CardTitle>
                </CardHeader>
                <CardContent>
                  <div>
                    <label className="text-sm font-medium">故事概念</label>
                    <Textarea 
                      placeholder="描述您的故事概念..." 
                      className="mt-1"
                      rows={4}
                    />
                  </div>
                </CardContent>
              </Card>
            </TwoColumnGrid>
          </section>

          <section>
            <h2 className="text-responsive-lg font-semibold mb-4">按钮响应式测试</h2>
            <Card>
              <CardContent className="pt-6">
                <div className="flex flex-col sm:flex-row gap-3">
                  <Button className="btn-mobile flex-1">
                    <BookOpen className="w-4 h-4 mr-2" />
                    主要操作
                  </Button>
                  <Button variant="outline" className="btn-mobile">
                    次要操作
                  </Button>
                  <Button variant="secondary" className="btn-mobile">
                    其他操作
                  </Button>
                </div>
              </CardContent>
            </Card>
          </section>
        </div>

        {/* 测试说明 */}
        <Card className="mt-8 bg-muted/50">
          <CardHeader>
            <CardTitle>测试说明</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="text-sm space-y-2 text-muted-foreground">
              <li>• 在不同设备上查看页面布局是否正确</li>
              <li>• 检查按钮和表单元素的触摸友好性</li>
              <li>• 验证文本大小在各种屏幕上的可读性</li>
              <li>• 确保导航菜单在移动端正常工作</li>
              <li>• 测试卡片网格的响应式行为</li>
            </ul>
          </CardContent>
        </Card>
      </PageLayout>
    </div>
  );
}
