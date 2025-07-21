'use client';

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';
import { 
  ChevronDown, 
  ChevronRight, 
  CheckCircle, 
  Clock, 
  AlertCircle, 
  Play,
  Repeat,
  Brain,
  FileText,
  Zap,
  Target,
  Eye,
  Sparkles
} from 'lucide-react';

interface ExecutionStep {
  stage: string;
  agent: string;
  inputs: any;
  result: any;
  executed_at: string;
  success: boolean;
  execution_count?: number;
  is_loop?: boolean;
}

interface PipelineExecutionData {
  novel_id: number;
  execution_data: Record<string, ExecutionStep>;
  last_updated: string;
}

interface PipelineExecutionTreeProps {
  novelId: number;
}

// 智能体阶段分组配置
const STAGE_GROUPS = {
  'blueprint': {
    name: '故事蓝图',
    icon: FileText,
    color: 'bg-blue-500',
    description: '构建故事的基础框架'
  },
  'arc_outline': {
    name: '情节弧线',
    icon: Target,
    color: 'bg-purple-500',
    description: '设计故事的发展轨迹'
  },
  'chapter_summary': {
    name: '章节摘要',
    icon: Brain,
    color: 'bg-green-500',
    description: '生成章节概要和结构'
  },
  'chapter_content': {
    name: '内容创作',
    icon: Sparkles,
    color: 'bg-orange-500',
    description: '创作具体的章节内容'
  },
  'improvement': {
    name: '内容改进',
    icon: Zap,
    color: 'bg-yellow-500',
    description: '优化和完善内容质量'
  },
  'evaluation': {
    name: '质量评估',
    icon: Eye,
    color: 'bg-red-500',
    description: '评估内容质量和读者体验'
  }
};

// 智能体图标映射
const getAgentIcon = (agentName: string) => {
  const iconMap: Record<string, React.ComponentType<any>> = {
    'StoryBlueprintAgent': FileText,
    'blueprint_agent': FileText,
    'ArcOutlineAgent': Target,
    'arc_agent': Target,
    'SummaryAgent': Brain,
    'summary_agent': Brain,
    'ContentAgent': Sparkles,
    'content_agent': Sparkles,
    'ImproveAgent': Zap,
    'improve_agent': Zap,
    'ReaderEngagementAgent': Eye,
    'reader_engagement_agent': Eye,
    'TestAgent': Play
  };

  return iconMap[agentName] || Brain;
};

// 获取执行状态
const getExecutionStatus = (step: ExecutionStep) => {
  if (step.success) {
    return {
      icon: CheckCircle,
      color: 'text-green-500',
      bgColor: 'bg-green-50',
      borderColor: 'border-green-200',
      label: '已完成'
    };
  } else {
    return {
      icon: AlertCircle,
      color: 'text-red-500',
      bgColor: 'bg-red-50',
      borderColor: 'border-red-200',
      label: '失败'
    };
  }
};

// 格式化时间
const formatTime = (timestamp: string) => {
  try {
    const date = new Date(timestamp);
    return date.toLocaleString('zh-CN', {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  } catch {
    return timestamp;
  }
};

export default function PipelineExecutionTree({ novelId }: PipelineExecutionTreeProps) {
  const [executionData, setExecutionData] = useState<PipelineExecutionData | null>(null);
  const [loading, setLoading] = useState(true);
  const [expandedStages, setExpandedStages] = useState<Set<string>>(new Set());
  const [expandedSteps, setExpandedSteps] = useState<Set<string>>(new Set());

  // 获取执行数据
  const fetchExecutionData = async (retryCount = 0) => {
    const maxRetries = 3;
    setLoading(true);
    
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 15000);
      
      const response = await fetch(`/api/v1/novels/${novelId}/pipeline/execution-data`, {
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      clearTimeout(timeoutId);
      
      if (response.ok) {
        const data = await response.json();
        setExecutionData(data);
        console.log(`✅ 流水线执行数据获取成功: ${data.execution_data ? Object.keys(data.execution_data).length : 0} 个步骤`);
      } else if (response.status === 404) {
        console.log(`📝 流水线执行数据尚未生成 (小说ID: ${novelId})`);
        setExecutionData({
          novel_id: novelId,
          execution_data: {},
          last_updated: new Date().toISOString()
        });
      } else {
        console.error(`❌ 流水线执行数据获取失败: ${response.status} ${response.statusText}`);
        
        if (response.status >= 500 && retryCount < maxRetries) {
          console.log(`🔄 重试获取流水线执行数据 (${retryCount + 1}/${maxRetries})`);
          setTimeout(() => fetchExecutionData(retryCount + 1), 2000);
          return;
        }
      }
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        console.error('❌ 获取流水线执行数据超时');
      } else {
        console.error('❌ 获取流水线执行数据失败:', error);

        if (retryCount < maxRetries) {
          console.log(`🔄 重试获取流水线执行数据 (${retryCount + 1}/${maxRetries})`);
          setTimeout(() => fetchExecutionData(retryCount + 1), 2000);
          return;
        }
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchExecutionData();
    const interval = setInterval(fetchExecutionData, 5000);
    return () => clearInterval(interval);
  }, [novelId]);

  // 按阶段分组执行步骤
  const groupedSteps = React.useMemo(() => {
    if (!executionData?.execution_data) return {};
    
    const groups: Record<string, ExecutionStep[]> = {};
    
    Object.entries(executionData.execution_data).forEach(([key, step]) => {
      const stage = step.stage;
      if (!groups[stage]) {
        groups[stage] = [];
      }
      groups[stage].push({ ...step, execution_count: groups[stage].length + 1 });
    });
    
    return groups;
  }, [executionData]);

  // 切换阶段展开状态
  const toggleStageExpansion = (stage: string) => {
    const newExpanded = new Set(expandedStages);
    if (newExpanded.has(stage)) {
      newExpanded.delete(stage);
    } else {
      newExpanded.add(stage);
    }
    setExpandedStages(newExpanded);
  };

  // 切换步骤展开状态
  const toggleStepExpansion = (stepKey: string) => {
    const newExpanded = new Set(expandedSteps);
    if (newExpanded.has(stepKey)) {
      newExpanded.delete(stepKey);
    } else {
      newExpanded.add(stepKey);
    }
    setExpandedSteps(newExpanded);
  };

  // 计算总体进度
  const totalSteps = Object.keys(executionData?.execution_data || {}).length;
  const completedSteps = Object.values(executionData?.execution_data || {}).filter(step => step.success).length;
  const progressPercentage = totalSteps > 0 ? (completedSteps / totalSteps) * 100 : 0;

  if (loading) {
    return (
      <Card className="w-full">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Clock className="h-5 w-5 animate-spin" />
            流水线监控
          </CardTitle>
          <CardDescription>正在加载执行数据...</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-16 bg-gray-100 rounded-lg animate-pulse" />
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  if (!executionData || Object.keys(executionData.execution_data).length === 0) {
    return (
      <Card className="w-full">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Clock className="h-5 w-5" />
            流水线监控
          </CardTitle>
          <CardDescription>等待智能体开始执行...</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            <Brain className="h-12 w-12 mx-auto mb-4 opacity-50" />
            <p>小说ID: {novelId}</p>
            <p className="text-sm">智能体尚未开始工作</p>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <TooltipProvider>
      <Card className="w-full">
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Brain className="h-5 w-5" />
              流水线监控
            </div>
            <Badge variant="outline">
              小说 #{novelId}
            </Badge>
          </CardTitle>
          <CardDescription>
            智能体执行状态 · 最后更新: {formatTime(executionData.last_updated)}
          </CardDescription>
          
          {/* 总体进度 */}
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span>总体进度</span>
              <span>{completedSteps}/{totalSteps} 步骤</span>
            </div>
            <Progress value={progressPercentage} className="h-2" />
          </div>
        </CardHeader>
        
        <CardContent className="space-y-4">
          {Object.entries(groupedSteps).map(([stage, steps]) => {
            const stageConfig = STAGE_GROUPS[stage as keyof typeof STAGE_GROUPS] || {
              name: stage,
              icon: Brain,
              color: 'bg-gray-500',
              description: '未知阶段'
            };
            
            const StageIcon = stageConfig.icon;
            const isExpanded = expandedStages.has(stage);
            const stageCompletedSteps = steps.filter(step => step.success).length;
            const stageProgress = (stageCompletedSteps / steps.length) * 100;
            
            return (
              <div key={stage} className="border rounded-lg overflow-hidden">
                <Collapsible open={isExpanded} onOpenChange={() => toggleStageExpansion(stage)}>
                  <CollapsibleTrigger asChild>
                    <Button
                      variant="ghost"
                      className="w-full justify-start p-4 h-auto hover:bg-gray-50"
                    >
                      <div className="flex items-center justify-between w-full">
                        <div className="flex items-center gap-3">
                          {isExpanded ? (
                            <ChevronDown className="h-4 w-4" />
                          ) : (
                            <ChevronRight className="h-4 w-4" />
                          )}
                          <div className={`p-2 rounded-lg ${stageConfig.color} text-white`}>
                            <StageIcon className="h-4 w-4" />
                          </div>
                          <div className="text-left">
                            <div className="font-medium">{stageConfig.name}</div>
                            <div className="text-sm text-gray-500">{stageConfig.description}</div>
                          </div>
                        </div>
                        <div className="flex items-center gap-3">
                          <Badge variant={stageCompletedSteps === steps.length ? "default" : "secondary"}>
                            {stageCompletedSteps}/{steps.length}
                          </Badge>
                          {steps.length > 1 && (
                            <Tooltip>
                              <TooltipTrigger>
                                <Repeat className="h-4 w-4 text-blue-500" />
                              </TooltipTrigger>
                              <TooltipContent>
                                <p>此阶段有多次执行</p>
                              </TooltipContent>
                            </Tooltip>
                          )}
                        </div>
                      </div>
                    </Button>
                  </CollapsibleTrigger>
                  
                  <CollapsibleContent>
                    <div className="px-4 pb-4 space-y-3">
                      <Progress value={stageProgress} className="h-1" />
                      
                      {steps.map((step, index) => {
                        const stepKey = `${stage}_${step.agent}_${index}`;
                        const status = getExecutionStatus(step);
                        const StatusIcon = status.icon;
                        const AgentIcon = getAgentIcon(step.agent);
                        const isStepExpanded = expandedSteps.has(stepKey);
                        
                        return (
                          <div key={stepKey} className={`border rounded-lg ${status.borderColor} ${status.bgColor}`}>
                            <Collapsible open={isStepExpanded} onOpenChange={() => toggleStepExpansion(stepKey)}>
                              <CollapsibleTrigger asChild>
                                <Button
                                  variant="ghost"
                                  className="w-full justify-start p-3 h-auto"
                                >
                                  <div className="flex items-center justify-between w-full">
                                    <div className="flex items-center gap-3">
                                      {isStepExpanded ? (
                                        <ChevronDown className="h-3 w-3" />
                                      ) : (
                                        <ChevronRight className="h-3 w-3" />
                                      )}
                                      <StatusIcon className={`h-4 w-4 ${status.color}`} />
                                      {React.createElement(AgentIcon, { className: "h-4 w-4 text-gray-600" })}
                                      <div className="text-left">
                                        <div className="font-medium text-sm">{step.agent}</div>
                                        <div className="text-xs text-gray-500">
                                          {formatTime(step.executed_at)}
                                        </div>
                                      </div>
                                    </div>
                                    <div className="flex items-center gap-2">
                                      {step.execution_count && step.execution_count > 1 && (
                                        <Badge variant="outline" className="text-xs">
                                          第{step.execution_count}次
                                        </Badge>
                                      )}
                                      <Badge variant={step.success ? "default" : "destructive"} className="text-xs">
                                        {status.label}
                                      </Badge>
                                    </div>
                                  </div>
                                </Button>
                              </CollapsibleTrigger>
                              
                              <CollapsibleContent>
                                <div className="px-6 pb-3 space-y-3">
                                  <Separator />
                                  
                                  {/* 输入参数 */}
                                  <div>
                                    <h4 className="text-sm font-medium mb-2">输入参数</h4>
                                    <div className="bg-gray-50 rounded p-2 text-xs font-mono max-h-32 overflow-y-auto">
                                      <pre>{JSON.stringify(step.inputs, null, 2)}</pre>
                                    </div>
                                  </div>
                                  
                                  {/* 执行结果 */}
                                  <div>
                                    <h4 className="text-sm font-medium mb-2">执行结果</h4>
                                    <div className="bg-gray-50 rounded p-2 text-xs font-mono max-h-32 overflow-y-auto">
                                      <pre>{JSON.stringify(step.result, null, 2)}</pre>
                                    </div>
                                  </div>
                                </div>
                              </CollapsibleContent>
                            </Collapsible>
                          </div>
                        );
                      })}
                    </div>
                  </CollapsibleContent>
                </Collapsible>
              </div>
            );
          })}
        </CardContent>
      </Card>
    </TooltipProvider>
  );
}
