'use client';

import React from 'react';
import { cn } from '@/lib/utils';

interface ResponsiveGridProps {
  children: React.ReactNode;
  className?: string;
  cols?: {
    default?: number;
    sm?: number;
    md?: number;
    lg?: number;
    xl?: number;
  };
  gap?: 'sm' | 'md' | 'lg';
  minItemWidth?: string;
}

const gapClasses = {
  sm: 'gap-3',
  md: 'gap-4 sm:gap-6',
  lg: 'gap-6 sm:gap-8'
};

export default function ResponsiveGrid({
  children,
  className,
  cols = { default: 1, sm: 2, lg: 3 },
  gap = 'md',
  minItemWidth = '280px'
}: ResponsiveGridProps) {
  // 构建响应式网格类
  const gridClasses = [];
  
  if (cols.default) gridClasses.push(`grid-cols-${cols.default}`);
  if (cols.sm) gridClasses.push(`sm:grid-cols-${cols.sm}`);
  if (cols.md) gridClasses.push(`md:grid-cols-${cols.md}`);
  if (cols.lg) gridClasses.push(`lg:grid-cols-${cols.lg}`);
  if (cols.xl) gridClasses.push(`xl:grid-cols-${cols.xl}`);

  // 如果指定了最小宽度，使用 auto-fill
  const useAutoFill = minItemWidth && !Object.keys(cols).length;

  return (
    <div 
      className={cn(
        'grid',
        useAutoFill ? gapClasses[gap] : [...gridClasses, gapClasses[gap]],
        className
      )}
      style={useAutoFill ? {
        gridTemplateColumns: `repeat(auto-fill, minmax(${minItemWidth}, 1fr))`
      } : undefined}
    >
      {children}
    </div>
  );
}

// 预设的网格布局组件
export function NovelGrid({ children, className }: { children: React.ReactNode; className?: string }) {
  return (
    <ResponsiveGrid
      cols={{ default: 1, sm: 2, lg: 3, xl: 4 }}
      gap="md"
      className={className}
    >
      {children}
    </ResponsiveGrid>
  );
}

export function FeatureGrid({ children, className }: { children: React.ReactNode; className?: string }) {
  return (
    <ResponsiveGrid
      cols={{ default: 1, md: 2, lg: 3 }}
      gap="lg"
      className={className}
    >
      {children}
    </ResponsiveGrid>
  );
}

export function TwoColumnGrid({ children, className }: { children: React.ReactNode; className?: string }) {
  return (
    <ResponsiveGrid
      cols={{ default: 1, md: 2 }}
      gap="md"
      className={className}
    >
      {children}
    </ResponsiveGrid>
  );
}
