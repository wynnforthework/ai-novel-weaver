'use client';

import React from 'react';
import { cn } from '@/lib/utils';

interface PageLayoutProps {
  children: React.ReactNode;
  className?: string;
  maxWidth?: 'sm' | 'md' | 'lg' | 'xl' | '2xl' | 'full';
  padding?: 'none' | 'sm' | 'md' | 'lg';
}

const maxWidthClasses = {
  sm: 'max-w-2xl',
  md: 'max-w-4xl',
  lg: 'max-w-6xl',
  xl: 'max-w-7xl',
  '2xl': 'max-w-screen-2xl',
  full: 'max-w-none'
};

const paddingClasses = {
  none: '',
  sm: 'p-4',
  md: 'p-6 lg:p-8',
  lg: 'p-8 lg:p-12'
};

export default function PageLayout({ 
  children, 
  className,
  maxWidth = 'xl',
  padding = 'md'
}: PageLayoutProps) {
  return (
    <div className="page-layout">
      <main className="main-content">
        <div className={cn(
          'container-responsive',
          maxWidthClasses[maxWidth],
          paddingClasses[padding],
          className
        )}>
          {children}
        </div>
      </main>
    </div>
  );
}
