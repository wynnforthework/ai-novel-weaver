/**
 * 平台检测和功能Hook
 */

import { useEffect, useState } from 'react';
import { Capacitor } from '@capacitor/core';
import { App } from '@capacitor/app';
import { StatusBar, Style } from '@capacitor/status-bar';
import { Keyboard } from '@capacitor/keyboard';
import { Haptics, ImpactStyle } from '@capacitor/haptics';

export const usePlatform = () => {
  const [platform, setPlatform] = useState<string>('web');
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    const initPlatform = async () => {
      const currentPlatform = Capacitor.getPlatform();
      setPlatform(currentPlatform);

      // 移动端初始化
      if (currentPlatform === 'android' || currentPlatform === 'ios') {
        try {
          // 设置状态栏样式
          await StatusBar.setStyle({ style: Style.Light });
          await StatusBar.setBackgroundColor({ color: '#3b82f6' });

          // 监听应用状态变化
          App.addListener('appStateChange', ({ isActive }) => {
            console.log('App state changed. Is active?', isActive);
          });

          // 监听返回按钮（Android）
          App.addListener('backButton', ({ canGoBack }) => {
            if (!canGoBack) {
              App.exitApp();
            } else {
              window.history.back();
            }
          });

          // 键盘事件监听
          Keyboard.addListener('keyboardWillShow', info => {
            console.log('Keyboard will show with height:', info.keyboardHeight);
          });

          Keyboard.addListener('keyboardWillHide', () => {
            console.log('Keyboard will hide');
          });

        } catch (error) {
          console.error('Platform initialization error:', error);
        }
      }

      setIsReady(true);
    };

    initPlatform();
  }, []);

  return {
    platform,
    isReady,
    isWeb: platform === 'web',
    isAndroid: platform === 'android',
    isIOS: platform === 'ios',
    isMobile: platform === 'android' || platform === 'ios',
    isDesktop: platform === 'web',
  };
};

// 触觉反馈Hook
export const useHaptics = () => {
  const { isMobile } = usePlatform();

  const impact = async (style: ImpactStyle = ImpactStyle.Medium) => {
    if (isMobile) {
      try {
        await Haptics.impact({ style });
      } catch (error) {
        console.warn('Haptics not available:', error);
      }
    }
  };

  const vibrate = async (duration: number = 100) => {
    if (isMobile) {
      try {
        await Haptics.vibrate({ duration });
      } catch (error) {
        console.warn('Vibration not available:', error);
      }
    }
  };

  return {
    impact,
    vibrate,
    isAvailable: isMobile,
  };
};

// 状态栏管理Hook
export const useStatusBar = () => {
  const { isMobile } = usePlatform();

  const setStyle = async (style: Style) => {
    if (isMobile) {
      try {
        await StatusBar.setStyle({ style });
      } catch (error) {
        console.warn('StatusBar not available:', error);
      }
    }
  };

  const setBackgroundColor = async (color: string) => {
    if (isMobile) {
      try {
        await StatusBar.setBackgroundColor({ color });
      } catch (error) {
        console.warn('StatusBar not available:', error);
      }
    }
  };

  const hide = async () => {
    if (isMobile) {
      try {
        await StatusBar.hide();
      } catch (error) {
        console.warn('StatusBar not available:', error);
      }
    }
  };

  const show = async () => {
    if (isMobile) {
      try {
        await StatusBar.show();
      } catch (error) {
        console.warn('StatusBar not available:', error);
      }
    }
  };

  return {
    setStyle,
    setBackgroundColor,
    hide,
    show,
    isAvailable: isMobile,
  };
};