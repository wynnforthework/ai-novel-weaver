'use client';

import { ReactNode } from 'react';
import ModernNavigation from './ModernNavigation';
import TopNavigation from '../TopNavigation';
import PageLayout from './PageLayout';

export type NavigationType = 'modern' | 'top' | 'none';
export type LayoutType = 'full' | 'container' | 'page';

interface AppLayoutProps {
  children: ReactNode;
  navigationType?: NavigationType;
  layoutType?: LayoutType;
  currentView?: string;
  novelId?: string;
  novelTitle?: string;
  maxWidth?: 'sm' | 'md' | 'lg' | 'xl' | '2xl' | 'full';
  className?: string;
}

/**
 * 统一的应用布局组件
 * 
 * @param navigationType - 导航类型
 *   - 'modern': 使用 ModernNavigation (主要用于主页、列表页)
 *   - 'top': 使用 TopNavigation (用于任务管理等简单页面)
 *   - 'none': 不显示导航 (用于全屏页面如创作工作台)
 * 
 * @param layoutType - 布局类型
 *   - 'full': 全屏布局，不添加容器
 *   - 'container': 添加容器和内边距
 *   - 'page': 使用 PageLayout 组件
 */
export default function AppLayout({
  children,
  navigationType = 'modern',
  layoutType = 'page',
  currentView,
  novelId,
  novelTitle,
  maxWidth = '2xl',
  className = ''
}: AppLayoutProps) {
  
  // 渲染导航栏
  const renderNavigation = () => {
    switch (navigationType) {
      case 'modern':
        return (
          <ModernNavigation 
            currentView={currentView || 'home'}
            novelId={novelId}
            novelTitle={novelTitle}
          />
        );
      case 'top':
        return (
          <TopNavigation 
            currentView={currentView || 'home'}
            novelId={novelId}
            novelTitle={novelTitle}
          />
        );
      case 'none':
      default:
        return null;
    }
  };

  // 渲染内容区域
  const renderContent = () => {
    switch (layoutType) {
      case 'full':
        return (
          <div className={`min-h-screen ${className}`}>
            {children}
          </div>
        );
      
      case 'container':
        const navigationHeight = navigationType === 'none' ? 0 : 
                                navigationType === 'modern' ? 64 : 60;
        return (
          <div 
            className={`min-h-screen bg-gray-50 ${className}`}
            style={{ 
              minHeight: navigationType === 'none' ? '100vh' : `calc(100vh - ${navigationHeight}px)` 
            }}
          >
            <div className="container mx-auto px-4 py-8">
              {children}
            </div>
          </div>
        );
      
      case 'page':
      default:
        return (
          <div className={`page-layout ${className}`}>
            <PageLayout maxWidth={maxWidth}>
              {children}
            </PageLayout>
          </div>
        );
    }
  };

  // 如果没有导航，直接返回内容
  if (navigationType === 'none') {
    return renderContent();
  }

  // 有导航的布局
  return (
    <div className="h-screen overflow-hidden">
      {renderNavigation()}
      {renderContent()}
    </div>
  );
}

// 预定义的布局配置
export const LayoutConfigs = {
  // 主页 - 现代导航 + 页面布局
  home: {
    navigationType: 'modern' as NavigationType,
    layoutType: 'page' as LayoutType,
    currentView: 'home'
  },
  
  // 小说列表 - 现代导航 + 页面布局
  list: {
    navigationType: 'modern' as NavigationType,
    layoutType: 'page' as LayoutType,
    currentView: 'list'
  },
  
  // 任务管理 - 顶部导航 + 容器布局
  taskManager: {
    navigationType: 'top' as NavigationType,
    layoutType: 'container' as LayoutType,
    currentView: 'task_manager'
  },
  
  // 一键拆书 - 无导航 (组件内部自带)
  bookAnalysis: {
    navigationType: 'none' as NavigationType,
    layoutType: 'full' as LayoutType,
    currentView: 'book_analysis'
  },
  
  // 创作工作台 - 无导航 (组件内部自带)
  workbench: {
    navigationType: 'none' as NavigationType,
    layoutType: 'full' as LayoutType,
    currentView: 'workbench'
  },
  
  // 编辑器 - 顶部导航 + 容器布局
  editor: {
    navigationType: 'top' as NavigationType,
    layoutType: 'container' as LayoutType,
    currentView: 'editor'
  }
};
