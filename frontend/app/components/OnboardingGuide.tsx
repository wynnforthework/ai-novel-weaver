import React, { useState, useEffect } from 'react';
import { X, ChevronLeft, ChevronRight, SkipForward } from 'lucide-react';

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
    localStorage.setItem('onboarding-completed', 'true');
  };

  const handleSkip = () => {
    setIsVisible(false);
    onClose();
    localStorage.setItem('onboarding-skipped', 'true');
  };

  if (!isVisible) return null;

  const currentStepData = steps[currentStep];

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center">
      <div className="bg-white rounded-lg shadow-xl max-w-lg w-full mx-4">
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-gray-800">
                {currentStepData.title}
              </h2>
              <p className="text-sm text-gray-500 mt-1">
                第 {currentStep + 1} 步，共 {steps.length} 步
              </p>
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* 内容 */}
        <div className="p-6">
          <div className="text-gray-700 leading-relaxed whitespace-pre-line">
            {currentStepData.content}
          </div>
        </div>

        {/* 进度条 */}
        <div className="px-6 pb-4">
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${((currentStep + 1) / steps.length) * 100}%` }}
            ></div>
          </div>
        </div>

        {/* 底部按钮 */}
        <div className="p-6 border-t border-gray-200 flex items-center justify-between">
          <div className="flex gap-2">
            <button
              onClick={prevStep}
              disabled={currentStep === 0}
              className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-gray-800 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <ChevronLeft className="w-4 h-4" />
              上一步
            </button>
          </div>

          <div className="flex gap-2">
            <button
              onClick={handleSkip}
              className="flex items-center gap-2 px-4 py-2 text-gray-500 hover:text-gray-700 transition-colors"
            >
              <SkipForward className="w-4 h-4" />
              跳过
            </button>
            <button
              onClick={nextStep}
              className="flex items-center gap-2 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              {currentStep === steps.length - 1 ? '完成' : '下一步'}
              {currentStep < steps.length - 1 && <ChevronRight className="w-4 h-4" />}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
