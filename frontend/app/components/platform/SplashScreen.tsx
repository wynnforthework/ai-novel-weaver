/**
 * 启动画面组件
 * 在应用加载时显示，支持移动端和桌面端
 */

'use client';

import React, { useEffect, useState } from 'react';
import { usePlatformContext } from './PlatformProvider';

interface SplashScreenProps {
  onReady: () => void;
  minDisplayTime?: number;
}

export const SplashScreen: React.FC<SplashScreenProps> = ({ 
  onReady, 
  minDisplayTime = 2000 
}) => {
  const { isReady, isMobile } = usePlatformContext();
  const [isVisible, setIsVisible] = useState(true);

  useEffect(() => {
    let timer: NodeJS.Timeout;

    if (isReady) {
      // 确保启动画面至少显示指定时间
      timer = setTimeout(() => {
        setIsVisible(false);
        onReady();
      }, minDisplayTime);
    }

    return () => {
      if (timer) {
        clearTimeout(timer);
      }
    };
  }, [isReady, minDisplayTime, onReady]);

  if (!isVisible) {
    return null;
  }

  return (
    <div className={`fixed inset-0 z-50 flex items-center justify-center ${
      isMobile ? 'bg-blue-600' : 'bg-gradient-to-br from-blue-600 to-purple-700'
    }`}>
      <div className="text-center">
        {/* Logo */}
        <div className="mb-8">
          <div className="w-24 h-24 mx-auto mb-4 bg-white rounded-full flex items-center justify-center shadow-lg">
            <span className="text-4xl">📚</span>
          </div>
          <h1 className="text-3xl font-bold text-white mb-2">
            AI小说编织者
          </h1>
          <p className="text-blue-100 text-lg">
            智能创作，无限可能
          </p>
        </div>

        {/* 加载动画 */}
        <div className="flex items-center justify-center space-x-2">
          <div className="w-3 h-3 bg-white rounded-full animate-bounce"></div>
          <div className="w-3 h-3 bg-white rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
          <div className="w-3 h-3 bg-white rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
        </div>

        {/* 加载文本 */}
        <p className="text-blue-100 mt-4 text-sm">
          正在启动创作工具...
        </p>

        {/* 版本信息 */}
        <div className="absolute bottom-8 left-1/2 transform -translate-x-1/2">
          <p className="text-blue-200 text-xs">
            版本 1.0.0
          </p>
        </div>
      </div>
    </div>
  );
};