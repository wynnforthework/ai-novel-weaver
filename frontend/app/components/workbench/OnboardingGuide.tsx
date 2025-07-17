import React, { useState, useEffect } from 'react';

interface OnboardingStep {
  id: string;
  title: string;
  content: string;
  target?: string;
  position?: 'top' | 'bottom' | 'left' | 'right';
}

interface OnboardingGuideProps {
  isOpen: boolean;
  onClose: () => void;
  onComplete: () => void;
}

export default function OnboardingGuide({ isOpen, onClose, onComplete }: OnboardingGuideProps) {
  const [currentStep, setCurrentStep] = useState(0);
  const [isVisible, setIsVisible] = useState(false);

  const steps: OnboardingStep[] = [
    {
      id: 'welcome',
      title: '欢迎使用AI创作工作台！',
      content: '这是一个专为网络小说作者设计的智能创作平台。让我们快速了解一下主要功能。'
    },
    {
      id: 'left-panel',
      title: '创作导航',
      content: '左侧面板包含创作流程导航和作品信息。您可以在不同创作阶段间自由切换。',
      target: '.left-panel',
      position: 'right'
    },
    {
      id: 'main-area',
      title: '主工作区',
      content: '中央区域是您的主要工作空间，会根据当前创作阶段显示不同的工具和编辑器。',
      target: '.main-area',
      position: 'top'
    },
    {
      id: 'ai-assistant',
      title: 'AI创作助手',
      content: '右侧的AI助手可以帮助您扩展创意、优化内容、提供写作建议。',
      target: '.ai-assistant',
      position: 'left'
    },
    {
      id: 'stages',
      title: '创作流程',
      content: '从创意孵化到内容创作，再到预览导出，整个创作流程都在一个界面中完成。'
    },
    {
      id: 'shortcuts',
      title: '快捷操作',
      content: '使用 Ctrl+S 保存，Ctrl+Shift+A 切换AI助手。按 ? 键查看所有快捷键。'
    }
  ];

  useEffect(() => {
    if (isOpen) {
      setIsVisible(true);
    }
  }, [isOpen]);

  const nextStep = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1);
    } else {
      handleComplete();
    }
  };

  const prevStep = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleComplete = () => {
    setIsVisible(false);
    onComplete();
    // 标记用户已完成引导
    localStorage.setItem('workbench-onboarding-completed', 'true');
  };

  const handleSkip = () => {
    setIsVisible(false);
    onClose();
    localStorage.setItem('workbench-onboarding-skipped', 'true');
  };

  if (!isVisible) return null;

  const currentStepData = steps[currentStep];

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-800">
              使用指南
            </h3>
            <button
              onClick={handleSkip}
              className="text-gray-500 hover:text-gray-700"
            >
              ✕
            </button>
          </div>
          <div className="mt-2 flex space-x-1">
            {steps.map((_, index) => (
              <div
                key={index}
                className={`h-2 flex-1 rounded ${
                  index <= currentStep ? 'bg-blue-500' : 'bg-gray-200'
                }`}
              />
            ))}
          </div>
        </div>

        {/* 内容 */}
        <div className="p-6">
          <h4 className="text-xl font-semibold text-gray-800 mb-3">
            {currentStepData.title}
          </h4>
          <p className="text-gray-600 leading-relaxed">
            {currentStepData.content}
          </p>

          {/* 特殊步骤的额外内容 */}
          {currentStep === 0 && (
            <div className="mt-4 p-4 bg-blue-50 rounded-lg">
              <h5 className="font-medium text-blue-800 mb-2">主要特性：</h5>
              <ul className="text-sm text-blue-700 space-y-1">
                <li>• 统一的创作工作台，无需页面跳转</li>
                <li>• AI辅助创意扩展和内容生成</li>
                <li>• 多模式编辑器和沉浸式写作</li>
                <li>• 智能建议和实时反馈</li>
                <li>• 多格式导出和版本管理</li>
              </ul>
            </div>
          )}

          {currentStep === steps.length - 1 && (
            <div className="mt-4 p-4 bg-green-50 rounded-lg">
              <h5 className="font-medium text-green-800 mb-2">开始创作吧！</h5>
              <p className="text-sm text-green-700">
                现在您已经了解了基本功能，可以开始您的创作之旅了。
                如果需要帮助，随时点击AI助手按钮。
              </p>
            </div>
          )}
        </div>

        {/* 底部按钮 */}
        <div className="p-6 border-t border-gray-200 flex items-center justify-between">
          <button
            onClick={handleSkip}
            className="text-gray-500 hover:text-gray-700 text-sm"
          >
            跳过引导
          </button>
          
          <div className="flex items-center space-x-3">
            {currentStep > 0 && (
              <button
                onClick={prevStep}
                className="px-4 py-2 text-gray-600 hover:text-gray-800"
              >
                上一步
              </button>
            )}
            <button
              onClick={nextStep}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              {currentStep === steps.length - 1 ? '开始创作' : '下一步'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
