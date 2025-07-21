import React from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { BookOpen, List, Search, Zap, Home } from 'lucide-react';

interface TopNavigationProps {
  currentView: string;
  novelId?: string;
  novelTitle?: string;
}

export default function TopNavigation({ currentView, novelId, novelTitle }: TopNavigationProps) {
  const router = useRouter();

  const navItems = [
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

  return (
    <nav className={cn(
      "sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60"
    )}>
      <div className="container-responsive">
        <div className="flex h-16 items-center justify-between">
          {/* Logo and Brand */}
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => router.push('/')}
              className="flex items-center gap-2 font-bold text-lg"
            >
              <BookOpen className="w-6 h-6" />
              <span className="hidden sm:inline">AI创作平台</span>
            </Button>
          </div>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center gap-2">
            {navItems.map((item) => (
              <Button
                key={item.id}
                variant={item.active ? "default" : "ghost"}
                size="sm"
                onClick={() => router.push(item.href)}
                className="gap-2"
              >
                {item.icon}
                {item.label}
              </Button>
            ))}
          </div>

          {/* Current Novel Info */}
          {novelTitle && (
            <div className="hidden lg:flex items-center gap-2 text-sm text-muted-foreground">
              <span>当前作品：</span>
              <Badge variant="outline">{novelTitle}</Badge>
            </div>
          )}

          {/* Mobile Navigation - Simple version for now */}
          <div className="md:hidden">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => router.push('/?view=list')}
            >
              <List className="w-5 h-5" />
            </Button>
          </div>
        </div>
      </div>
    </nav>
  );
}
