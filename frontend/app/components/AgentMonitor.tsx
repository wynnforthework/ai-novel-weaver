'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Separator } from '@/components/ui/separator';
import AgentFlowDiagram from './AgentFlowDiagram';
import { 
  Bot, 
  Clock, 
  CheckCircle, 
  XCircle, 
  AlertCircle, 
  RefreshCw,
  Eye,
  EyeOff,
  Activity,
  Zap,
  Brain,
  FileText,
  Settings
} from 'lucide-react';

interface AgentExecution {
  id: string;
  stage: string;
  agent: string;
  status: 'running' | 'completed' | 'failed' | 'waiting';
  started_at: string;
  completed_at?: string;
  duration?: number;
  inputs?: any;
  outputs?: any;
  error_message?: string;
  execution_count?: number;
  is_loop?: boolean;
}

interface AgentMonitorProps {
  taskId?: string;
  novelId?: number;
  isVisible?: boolean;
  onToggleVisibility?: () => void;
}

const AGENT_ICONS: Record<string, any> = {
  'ConfigArchitectAgent': Settings,
  'StoryBlueprintAgent': FileText,
  'ArcOutlineAgent': Brain,
  'SummaryAgent': FileText,
  'ContentAgent': Zap,
  'WorldStateAgent': Activity,
  'CharacterAgent': Bot,
  'ValidationAgent': CheckCircle,
  'ImprovementAgent': RefreshCw,
  'AnalysisAgent': Eye,
};

const STAGE_COLORS: Record<string, string> = {
  'blueprint': 'bg-blue-100 text-blue-800',
  'arc_outline': 'bg-purple-100 text-purple-800',
  'chapter_summary': 'bg-green-100 text-green-800',
  'chapter_content': 'bg-orange-100 text-orange-800',
  'validation': 'bg-yellow-100 text-yellow-800',
  'improvement': 'bg-red-100 text-red-800',
  'memory_update': 'bg-indigo-100 text-indigo-800',
  'evaluation': 'bg-pink-100 text-pink-800',
};

export default function AgentMonitor({ taskId, novelId, isVisible = true, onToggleVisibility }: AgentMonitorProps) {
  const [executions, setExecutions] = useState<AgentExecution[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedExecution, setSelectedExecution] = useState<AgentExecution | null>(null);
  const [autoRefresh, setAutoRefresh] = useState(true);

  // 获取智能体执行数据
  const fetchExecutions = async () => {
    if (!taskId && !novelId) return;
    
    setIsLoading(true);
    setError(null);
    
    try {
      let url = '';
      if (taskId) {
        url = `/api/v1/pipeline-executions?task_id=${taskId}`;
      } else if (novelId) {
        url = `/api/v1/novels/${novelId}/pipeline/execution-data`;
      }
      
      const response = await fetch(url);
      if (!response.ok) {
        throw new Error('Failed to fetch agent executions');
      }
      
      const data = await response.json();
      
      // 转换数据格式
      const executionList: AgentExecution[] = [];
      if (data.executions) {
        // 来自 pipeline-executions API
        executionList.push(...data.executions);
      } else if (data.execution_data) {
        // 来自 execution-data API
        Object.entries(data.execution_data).forEach(([key, value]: [string, any]) => {
          executionList.push({
            id: key,
            ...value
          });
        });
      }
      
      setExecutions(executionList);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setIsLoading(false);
    }
  };

  // 自动刷新
  useEffect(() => {
    if (!autoRefresh) return;
    
    const interval = setInterval(fetchExecutions, 2000);
    return () => clearInterval(interval);
  }, [taskId, novelId, autoRefresh]);

  // 初始加载
  useEffect(() => {
    fetchExecutions();
  }, [taskId, novelId]);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running':
        return <RefreshCw className="w-4 h-4 animate-spin text-blue-500" />;
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'failed':
        return <XCircle className="w-4 h-4 text-red-500" />;
      case 'waiting':
        return <Clock className="w-4 h-4 text-yellow-500" />;
      default:
        return <AlertCircle className="w-4 h-4 text-gray-500" />;
    }
  };

  const getAgentIcon = (agentName: string) => {
    const IconComponent = AGENT_ICONS[agentName] || Bot;
    return <IconComponent className="w-4 h-4" />;
  };

  const formatDuration = (duration?: number) => {
    if (!duration) return '-';
    if (duration < 1000) return `${duration}ms`;
    return `${(duration / 1000).toFixed(1)}s`;
  };

  const getStageColor = (stage: string) => {
    return STAGE_COLORS[stage] || 'bg-gray-100 text-gray-800';
  };

  if (!isVisible) {
    return (
      <Button
        onClick={onToggleVisibility}
        variant="outline"
        size="sm"
        className="fixed bottom-4 right-4 z-50 gap-2"
      >
        <Eye className="w-4 h-4" />
        显示智能体监控
      </Button>
    );
  }

  return (
    <Card className="w-full max-w-6xl mx-auto">
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <Bot className="w-5 h-5" />
              智能体执行监控
            </CardTitle>
            <CardDescription>
              实时监控AI智能体的执行状态和处理结果
            </CardDescription>
          </div>
          <div className="flex items-center gap-2">
            <Button
              onClick={() => setAutoRefresh(!autoRefresh)}
              variant={autoRefresh ? "default" : "outline"}
              size="sm"
              className="gap-2"
            >
              <RefreshCw className={`w-4 h-4 ${autoRefresh ? 'animate-spin' : ''}`} />
              自动刷新
            </Button>
            <Button
              onClick={fetchExecutions}
              variant="outline"
              size="sm"
              disabled={isLoading}
            >
              刷新
            </Button>
            {onToggleVisibility && (
              <Button
                onClick={onToggleVisibility}
                variant="outline"
                size="sm"
              >
                <EyeOff className="w-4 h-4" />
              </Button>
            )}
          </div>
        </div>
      </CardHeader>
      
      <CardContent>
        {error && (
          <Card className="bg-destructive/10 border-destructive/20 mb-4">
            <CardContent className="pt-6">
              <div className="flex items-center gap-2">
                <XCircle className="w-4 h-4 text-destructive" />
                <span className="text-destructive font-medium">加载失败</span>
              </div>
              <p className="text-destructive text-sm mt-1">{error}</p>
            </CardContent>
          </Card>
        )}

        <Tabs defaultValue="flowchart" className="w-full">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="flowchart">流程图</TabsTrigger>
            <TabsTrigger value="timeline">时间线</TabsTrigger>
            <TabsTrigger value="stages">阶段视图</TabsTrigger>
            <TabsTrigger value="details">详细信息</TabsTrigger>
          </TabsList>

          <TabsContent value="flowchart" className="space-y-4">
            <AgentFlowDiagram
              taskId={taskId}
              novelId={novelId}
              executions={executions}
              onRefresh={fetchExecutions}
              isLoading={isLoading}
            />
          </TabsContent>

          <TabsContent value="timeline" className="space-y-4">
            <ScrollArea className="h-96">
              <div className="space-y-2">
                {executions.length === 0 ? (
                  <div className="text-center py-8 text-muted-foreground">
                    {isLoading ? '加载中...' : '暂无执行记录'}
                  </div>
                ) : (
                  executions.map((execution) => (
                    <Card 
                      key={execution.id} 
                      className={`cursor-pointer transition-colors hover:bg-muted/50 ${
                        selectedExecution?.id === execution.id ? 'ring-2 ring-primary' : ''
                      }`}
                      onClick={() => setSelectedExecution(execution)}
                    >
                      <CardContent className="pt-4">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            {getStatusIcon(execution.status)}
                            {getAgentIcon(execution.agent)}
                            <div>
                              <div className="font-medium">{execution.agent}</div>
                              <div className="text-sm text-muted-foreground">
                                {execution.started_at}
                              </div>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Badge className={getStageColor(execution.stage)}>
                              {execution.stage}
                            </Badge>
                            {execution.execution_count && execution.execution_count > 1 && (
                              <Badge variant="secondary">
                                第{execution.execution_count}次
                              </Badge>
                            )}
                            <span className="text-sm text-muted-foreground">
                              {formatDuration(execution.duration)}
                            </span>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))
                )}
              </div>
            </ScrollArea>
          </TabsContent>

          <TabsContent value="stages" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {Object.entries(STAGE_COLORS).map(([stage, colorClass]) => {
                const stageExecutions = executions.filter(e => e.stage === stage);
                const completedCount = stageExecutions.filter(e => e.status === 'completed').length;
                const runningCount = stageExecutions.filter(e => e.status === 'running').length;
                const failedCount = stageExecutions.filter(e => e.status === 'failed').length;
                
                return (
                  <Card key={stage}>
                    <CardHeader className="pb-3">
                      <CardTitle className="text-sm">
                        <Badge className={colorClass}>{stage}</Badge>
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-2">
                        <div className="flex justify-between text-sm">
                          <span>已完成</span>
                          <span className="text-green-600">{completedCount}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span>执行中</span>
                          <span className="text-blue-600">{runningCount}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span>失败</span>
                          <span className="text-red-600">{failedCount}</span>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          </TabsContent>

          <TabsContent value="details" className="space-y-4">
            {selectedExecution ? (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    {getAgentIcon(selectedExecution.agent)}
                    {selectedExecution.agent}
                  </CardTitle>
                  <CardDescription>
                    执行详情 - {selectedExecution.started_at}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm font-medium">状态</label>
                      <div className="flex items-center gap-2 mt-1">
                        {getStatusIcon(selectedExecution.status)}
                        <span>{selectedExecution.status}</span>
                      </div>
                    </div>
                    <div>
                      <label className="text-sm font-medium">执行时长</label>
                      <div className="mt-1">{formatDuration(selectedExecution.duration)}</div>
                    </div>
                  </div>
                  
                  <Separator />
                  
                  {selectedExecution.inputs && (
                    <div>
                      <label className="text-sm font-medium">输入数据</label>
                      <ScrollArea className="h-32 mt-2">
                        <pre className="text-xs bg-muted p-2 rounded">
                          {JSON.stringify(selectedExecution.inputs, null, 2)}
                        </pre>
                      </ScrollArea>
                    </div>
                  )}
                  
                  {selectedExecution.outputs && (
                    <div>
                      <label className="text-sm font-medium">输出结果</label>
                      <ScrollArea className="h-32 mt-2">
                        <pre className="text-xs bg-muted p-2 rounded">
                          {JSON.stringify(selectedExecution.outputs, null, 2)}
                        </pre>
                      </ScrollArea>
                    </div>
                  )}
                  
                  {selectedExecution.error_message && (
                    <div>
                      <label className="text-sm font-medium text-destructive">错误信息</label>
                      <div className="mt-2 p-2 bg-destructive/10 border border-destructive/20 rounded text-sm">
                        {selectedExecution.error_message}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                请从时间线中选择一个执行记录查看详情
              </div>
            )}
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}
