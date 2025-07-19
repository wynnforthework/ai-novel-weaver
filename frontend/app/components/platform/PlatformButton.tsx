/**
 * 平台适配的按钮组件
 * 在移动端提供触觉反馈，在桌面端提供悬停效果
 */

'use client';

import React from 'react';
import { usePlatformContext } from './PlatformProvider';
import { ImpactStyle } from '@capacitor/haptics';

interface PlatformButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  hapticFeedback?: boolean;
  hapticStyle?: ImpactStyle;
  children: React.ReactNode;
}

export const PlatformButton: React.FC<PlatformButtonProps> = ({
  variant = 'primary',
  size = 'md',
  hapticFeedback = true,
  hapticStyle = ImpactStyle.Light,
  children,
  onClick,
  className = '',
  disabled,
  ...props
}) => {
  const { haptics, isMobile } = usePlatformContext();

  const handleClick = async (event: React.MouseEvent<HTMLButtonElement>) => {
    // 触觉反馈
    if (hapticFeedback && isMobile && !disabled) {
      await haptics.impact(hapticStyle);
    }

    // 执行原始点击事件
    if (onClick) {
      onClick(event);
    }
  };

  // 基础样式
  const baseStyles = 'inline-flex items-center justify-center font-medium rounded-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed';

  // 尺寸样式
  const sizeStyles = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
  };

  // 变体样式
  const variantStyles = {
    primary: 'bg-blue-600 text-white hover:bg-blue-700 focus:ring-blue-500 active:bg-blue-800',
    secondary: 'bg-gray-200 text-gray-900 hover:bg-gray-300 focus:ring-gray-500 active:bg-gray-400',
    danger: 'bg-red-600 text-white hover:bg-red-700 focus:ring-red-500 active:bg-red-800',
    ghost: 'bg-transparent text-gray-700 hover:bg-gray-100 focus:ring-gray-500 active:bg-gray-200',
  };

  // 移动端特定样式
  const mobileStyles = isMobile ? 'touch-manipulation select-none' : '';

  // 组合所有样式
  const combinedClassName = [
    baseStyles,
    sizeStyles[size],
    variantStyles[variant],
    mobileStyles,
    className,
  ].filter(Boolean).join(' ');

  return (
    <button
      className={combinedClassName}
      onClick={handleClick}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  );
};