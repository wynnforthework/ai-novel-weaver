/**
 * 平台提供者组件
 * 为整个应用提供平台相关的上下文和功能
 */

'use client';

import React, { createContext, useContext, useEffect, useState } from 'react';
import { usePlatform, useHaptics, useStatusBar } from '../../hooks/usePlatform';

interface PlatformContextType {
  platform: string;
  isReady: boolean;
  isWeb: boolean;
  isAndroid: boolean;
  isIOS: boolean;
  isMobile: boolean;
  isDesktop: boolean;
  haptics: ReturnType<typeof useHaptics>;
  statusBar: ReturnType<typeof useStatusBar>;
}

const PlatformContext = createContext<PlatformContextType | undefined>(undefined);

export const usePlatformContext = () => {
  const context = useContext(PlatformContext);
  if (context === undefined) {
    throw new Error('usePlatformContext must be used within a PlatformProvider');
  }
  return context;
};

interface PlatformProviderProps {
  children: React.ReactNode;
}

export const PlatformProvider: React.FC<PlatformProviderProps> = ({ children }) => {
  const platformInfo = usePlatform();
  const haptics = useHaptics();
  const statusBar = useStatusBar();

  const value: PlatformContextType = {
    ...platformInfo,
    haptics,
    statusBar,
  };

  // 应用启动时的平台特定初始化
  useEffect(() => {
    if (platformInfo.isReady) {
      // 移动端特定初始化
      if (platformInfo.isMobile) {
        // 设置状态栏
        statusBar.setStyle('Light' as any);
        statusBar.setBackgroundColor('#3b82f6');
        
        // 添加移动端特定的CSS类
        document.body.classList.add('mobile-platform');
        if (platformInfo.isAndroid) {
          document.body.classList.add('android-platform');
        } else if (platformInfo.isIOS) {
          document.body.classList.add('ios-platform');
        }
      } else {
        // 桌面端特定初始化
        document.body.classList.add('desktop-platform');
      }
    }
  }, [platformInfo.isReady, platformInfo.isMobile, platformInfo.isAndroid, platformInfo.isIOS]);

  return (
    <PlatformContext.Provider value={value}>
      {children}
    </PlatformContext.Provider>
  );
};