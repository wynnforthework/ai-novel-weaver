'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Sheet, SheetContent, SheetTrigger } from '@/components/ui/sheet';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { Menu, BookOpen, Search, Zap, Home, List, Settings, HelpCircle, Plus, CheckSquare } from 'lucide-react';

interface NavigationItem {
  id: string;
  label: string;
  href: string;
  icon: React.ReactNode;
  active?: boolean;
  badge?: string;
}

interface ModernNavigationProps {
  currentView: string;
  novelId?: string;
  novelTitle?: string;
  className?: string;
}

export default function ModernNavigation({ 
  currentView, 
  novelId, 
  novelTitle,
  className 
}: ModernNavigationProps) {
  const router = useRouter();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const navigationItems: NavigationItem[] = [
    {
      id: 'home',
      label: '首页',
      href: '/',
      icon: <Home className="w-4 h-4" />,
      active: currentView === 'home' || (!currentView && !novelId)
    },
    {
      id: 'list',
      label: '小说列表',
      href: '/?view=list',
      icon: <List className="w-4 h-4" />,
      active: currentView === 'list'
    },
    {
      id: 'book_analysis',
      label: '一键拆书',
      href: '/?view=book_analysis',
      icon: <Search className="w-4 h-4" />,
      active: currentView === 'book_analysis'
    },
    ...(novelId ? [
      {
        id: 'workbench',
        label: '创作工作台',
        href: `/?view=workbench&novelId=${novelId}`,
        icon: <Zap className="w-4 h-4" />,
        active: currentView === 'workbench'
      }
    ] : [])
  ];

  const handleNavigation = (href: string) => {
    router.push(href);
    setIsMobileMenuOpen(false);
  };

  const handleSettings = () => {
    window.location.href = '/?view=settings';
    setIsMobileMenuOpen(false);
  };

  const handleHelp = () => {
    // 触发新手帮助引导
    const event = new CustomEvent('openOnboardingGuide');
    window.dispatchEvent(event);
    setIsMobileMenuOpen(false);
  };

  const handleTaskManager = () => {
    window.location.href = '/?view=task_manager';
    setIsMobileMenuOpen(false);
  };

  const handleAutoNovel = () => {
    // 跳转到一键写小说页面
    window.location.href = '/?view=auto_novel';
    setIsMobileMenuOpen(false);
  };

  const handleCreateNovel = () => {
    // 触发新建小说模态框
    const event = new CustomEvent('openCreateNovelModal');
    window.dispatchEvent(event);
    setIsMobileMenuOpen(false);
  };

  const NavItems = ({ mobile = false }: { mobile?: boolean }) => (
    <div className={cn(
      "flex gap-1",
      mobile ? "flex-col space-y-2" : "flex-row"
    )}>
      {navigationItems.map((item) => (
        <Button
          key={item.id}
          variant={item.active ? "default" : "ghost"}
          size={mobile ? "default" : "sm"}
          onClick={() => handleNavigation(item.href)}
          className={cn(
            "justify-start gap-2",
            mobile && "w-full",
            item.active && "bg-primary text-primary-foreground"
          )}
        >
          {item.icon}
          {item.label}
          {item.badge && (
            <Badge variant="secondary" className="ml-auto">
              {item.badge}
            </Badge>
          )}
        </Button>
      ))}
    </div>
  );

  return (
    <nav className={cn(
      "sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60",
      className
    )}>
      <div className="container-responsive">
        <div className="flex h-16 items-center justify-between">
          {/* Logo and Brand */}
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => handleNavigation('/')}
              className="flex items-center gap-2 font-bold text-lg"
            >
              <BookOpen className="w-6 h-6" />
              <span className="hidden sm:inline">AI创作平台</span>
            </Button>
          </div>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center gap-4">
            <NavItems />
          </div>

          {/* Right Side Actions */}
          <div className="hidden md:flex items-center gap-2">
            {/* Current Novel Info */}
            {novelTitle && (
              <div className="flex items-center gap-2 text-sm text-muted-foreground mr-4">
                <span>当前作品：</span>
                <Badge variant="outline">{novelTitle}</Badge>
              </div>
            )}

            {/* Action Buttons */}
            <Button
              variant="ghost"
              size="sm"
              onClick={handleTaskManager}
              className="gap-2"
              title="任务管理"
            >
              <CheckSquare className="w-4 h-4" />
              <span className="hidden lg:inline">任务管理</span>
            </Button>

            <Button
              variant="ghost"
              size="sm"
              onClick={handleAutoNovel}
              className="gap-2"
              title="一键写小说"
            >
              <Zap className="w-4 h-4" />
              <span className="hidden lg:inline">一键写小说</span>
            </Button>

            <Button
              variant="ghost"
              size="sm"
              onClick={handleCreateNovel}
              className="gap-2"
              title="新建小说"
            >
              <Plus className="w-4 h-4" />
              <span className="hidden lg:inline">新建小说</span>
            </Button>

            <div className="w-px h-6 bg-border mx-2" />

            <Button
              variant="ghost"
              size="sm"
              onClick={handleHelp}
              className="gap-2"
              title="帮助"
            >
              <HelpCircle className="w-4 h-4" />
            </Button>

            <Button
              variant="ghost"
              size="sm"
              onClick={handleSettings}
              className="gap-2"
              title="设置"
            >
              <Settings className="w-4 h-4" />
            </Button>
          </div>

          {/* Mobile Menu */}
          <div className="md:hidden">
            <Sheet open={isMobileMenuOpen} onOpenChange={setIsMobileMenuOpen}>
              <SheetTrigger asChild>
                <Button variant="ghost" size="sm">
                  <Menu className="w-5 h-5" />
                </Button>
              </SheetTrigger>
              <SheetContent side="right" className="w-80">
                <div className="flex flex-col gap-6 mt-6">
                  <div className="flex items-center gap-2">
                    <BookOpen className="w-6 h-6" />
                    <span className="font-bold text-lg">AI创作平台</span>
                  </div>
                  
                  {novelTitle && (
                    <div className="p-3 bg-muted rounded-lg">
                      <div className="text-sm text-muted-foreground mb-1">当前作品</div>
                      <div className="font-medium">{novelTitle}</div>
                    </div>
                  )}
                  
                  <NavItems mobile />

                  {/* Mobile Action Buttons */}
                  <div className="space-y-2">
                    <Button
                      variant="ghost"
                      size="default"
                      onClick={handleTaskManager}
                      className="w-full justify-start gap-2"
                    >
                      <CheckSquare className="w-4 h-4" />
                      任务管理
                    </Button>

                    <Button
                      variant="ghost"
                      size="default"
                      onClick={handleAutoNovel}
                      className="w-full justify-start gap-2"
                    >
                      <Zap className="w-4 h-4" />
                      一键写小说
                    </Button>

                    <Button
                      variant="ghost"
                      size="default"
                      onClick={handleCreateNovel}
                      className="w-full justify-start gap-2"
                    >
                      <Plus className="w-4 h-4" />
                      新建小说
                    </Button>

                    <div className="border-t pt-2 mt-2">
                      <Button
                        variant="ghost"
                        size="default"
                        onClick={handleHelp}
                        className="w-full justify-start gap-2"
                      >
                        <HelpCircle className="w-4 h-4" />
                        帮助
                      </Button>

                      <Button
                        variant="ghost"
                        size="default"
                        onClick={handleSettings}
                        className="w-full justify-start gap-2"
                      >
                        <Settings className="w-4 h-4" />
                        设置
                      </Button>
                    </div>
                  </div>
                </div>
              </SheetContent>
            </Sheet>
          </div>
        </div>
      </div>
    </nav>
  );
}
