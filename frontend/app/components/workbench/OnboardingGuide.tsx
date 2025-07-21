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
      title: '欢迎使用AI小说创作平台！',
      content: '这是一个专为网络小说作者设计的智能创作平台，集成了强大的AI智能体协作系统。让我们快速了解一下主要功能。'
    },
    {
      id: 'auto-novel',
      title: '🚀 一键写小说',
      content: '最强大的功能！只需提供一个创意想法，AI智能体团队会自动为您生成完整的小说，包括结构设计、章节大纲和具体内容。支持创意孵化和自定义配置。'
    },
    {
      id: 'workbench',
      title: '📝 创作工作台',
      content: '专业的创作环境，包含完整的创作流程：创意孵化 → 小说设计 → 章节管理 → 内容创作 → 预览阅读。每个阶段都有专门的工具和AI助手。'
    },
    {
      id: 'agent-monitor',
      title: '🤖 智能体监控',
      content: 'AI智能体执行监控系统，实时查看AI创作进度、执行状态和结果。支持自动居中、拖拽导航和详细的执行日志。'
    },
    {
      id: 'visualization',
      title: '📊 数据可视化',
      content: '小说数据的可视化展示，包括章节结构图、角色关系网络、情节发展曲线等，帮助您更好地理解和优化作品结构。'
    },
    {
      id: 'creative-process',
      title: '💡 创作流程详解',
      content: '1️⃣ 创意孵化：生成角色、情节、设定、主题创意\n2️⃣ 小说设计：配置基本信息和创作参数\n3️⃣ 章节管理：管理卷、弧、章节结构\n4️⃣ 内容创作：编写和优化章节内容\n5️⃣ 预览阅读：查看完整作品效果'
    },
    {
      id: 'ai-features',
      title: '🤖 AI智能体功能',
      content: '• 配置架构师：分析需求，生成创作配置\n• 故事蓝图师：构建故事框架和大纲\n• 弧线设计师：设计情节发展弧线\n• 内容创作师：生成具体章节内容\n• 验证专家：检查内容质量和一致性'
    },
    {
      id: 'tips',
      title: '💡 使用技巧',
      content: '• 善用创意孵化功能激发灵感\n• 利用智能体监控了解AI工作状态\n• 在内容创作中结合AI建议和人工编辑\n• 使用数据可视化分析作品结构\n• 定期保存和备份您的创作成果'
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
