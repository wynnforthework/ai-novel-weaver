'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Separator } from '@/components/ui/separator';
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from '@/components/ui/sheet';
import { 
  Bot, 
  Clock, 
  CheckCircle, 
  XCircle, 
  AlertCircle, 
  RefreshCw,
  Eye,
  Activity,
  Zap,
  Brain,
  FileText,
  Settings,
  BarChart3
} from 'lucide-react';

interface WorkbenchAgentMonitorProps {
  novelId: number;
  chapterId?: number;
  isVisible?: boolean;
}

interface AgentActivity {
  id: string;
  agent_name: string;
  stage: string;
  status: 'running' | 'completed' | 'failed' | 'waiting';
  started_at: string;
  completed_at?: string;
  chapter_id?: number;
  inputs?: any;
  outputs?: any;
  error_message?: string;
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

export default function WorkbenchAgentMonitor({ novelId, chapterId, isVisible = false }: WorkbenchAgentMonitorProps) {
  const [activities, setActivities] = useState<AgentActivity[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedActivity, setSelectedActivity] = useState<AgentActivity | null>(null);

  // 获取智能体活动数据
  const fetchActivities = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const url = `/api/v1/novels/${novelId}/pipeline/execution-data`;
      const response = await fetch(url);
      
      if (!response.ok) {
        throw new Error('Failed to fetch agent activities');
      }
      
      const data = await response.json();
      
      // 转换数据格式
      const activityList: AgentActivity[] = [];
      if (data.execution_data) {
        Object.entries(data.execution_data).forEach(([key, value]: [string, any]) => {
          activityList.push({
            id: key,
            ...value
          });
        });
      }
      
      // 按时间排序，最新的在前
      activityList.sort((a, b) => new Date(b.started_at).getTime() - new Date(a.started_at).getTime());
      
      setActivities(activityList);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setIsLoading(false);
    }
  };

  // 初始加载
  useEffect(() => {
    if (isVisible) {
      fetchActivities();
    }
  }, [novelId, isVisible]);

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

  const getStageColor = (stage: string) => {
    return STAGE_COLORS[stage] || 'bg-gray-100 text-gray-800';
  };

  const formatTime = (timeStr: string) => {
    try {
      return new Date(timeStr).toLocaleTimeString();
    } catch {
      return timeStr;
    }
  };

  // 统计数据
  const stats = {
    total: activities.length,
    completed: activities.filter(a => a.status === 'completed').length,
    running: activities.filter(a => a.status === 'running').length,
    failed: activities.filter(a => a.status === 'failed').length,
  };

  return (
    <Sheet>
      <SheetTrigger asChild>
        <Button variant="outline" size="sm" className="gap-2">
          <BarChart3 className="w-4 h-4" />
          智能体监控
          {stats.running > 0 && (
            <Badge variant="default" className="ml-1">
              {stats.running}
            </Badge>
          )}
        </Button>
      </SheetTrigger>
      
      <SheetContent side="right" className="w-[600px] sm:w-[800px]">
        <SheetHeader>
          <SheetTitle className="flex items-center gap-2">
            <Bot className="w-5 h-5" />
            智能体执行监控
          </SheetTitle>
          <SheetDescription>
            监控小说 #{novelId} 的智能体执行状态和处理结果
          </SheetDescription>
        </SheetHeader>

        <div className="mt-6 space-y-4">
          {/* 统计概览 */}
          <div className="grid grid-cols-4 gap-4">
            <Card>
              <CardContent className="pt-4">
                <div className="text-center">
                  <div className="text-2xl font-bold">{stats.total}</div>
                  <div className="text-xs text-muted-foreground">总执行</div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">{stats.completed}</div>
                  <div className="text-xs text-muted-foreground">已完成</div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">{stats.running}</div>
                  <div className="text-xs text-muted-foreground">执行中</div>
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="pt-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-red-600">{stats.failed}</div>
                  <div className="text-xs text-muted-foreground">失败</div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* 控制按钮 */}
          <div className="flex justify-between items-center">
            <h3 className="text-lg font-semibold">执行历史</h3>
            <Button
              onClick={fetchActivities}
              variant="outline"
              size="sm"
              disabled={isLoading}
              className="gap-2"
            >
              <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
              刷新
            </Button>
          </div>

          {error && (
            <Card className="bg-destructive/10 border-destructive/20">
              <CardContent className="pt-6">
                <div className="flex items-center gap-2">
                  <XCircle className="w-4 h-4 text-destructive" />
                  <span className="text-destructive font-medium">加载失败</span>
                </div>
                <p className="text-destructive text-sm mt-1">{error}</p>
              </CardContent>
            </Card>
          )}

          {/* 活动列表 */}
          <ScrollArea className="h-[500px]">
            <div className="space-y-2">
              {activities.length === 0 ? (
                <div className="text-center py-8 text-muted-foreground">
                  {isLoading ? '加载中...' : '暂无执行记录'}
                </div>
              ) : (
                activities.map((activity) => (
                  <Card 
                    key={activity.id} 
                    className={`cursor-pointer transition-colors hover:bg-muted/50 ${
                      selectedActivity?.id === activity.id ? 'ring-2 ring-primary' : ''
                    }`}
                    onClick={() => setSelectedActivity(activity)}
                  >
                    <CardContent className="pt-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          {getStatusIcon(activity.status)}
                          {getAgentIcon(activity.agent_name)}
                          <div>
                            <div className="font-medium">{activity.agent_name}</div>
                            <div className="text-sm text-muted-foreground">
                              {formatTime(activity.started_at)}
                              {activity.chapter_id && ` - 章节 ${activity.chapter_id}`}
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge className={getStageColor(activity.stage)}>
                            {activity.stage}
                          </Badge>
                        </div>
                      </div>
                      
                      {activity.error_message && (
                        <div className="mt-2 p-2 bg-destructive/10 border border-destructive/20 rounded text-sm text-destructive">
                          {activity.error_message}
                        </div>
                      )}
                    </CardContent>
                  </Card>
                ))
              )}
            </div>
          </ScrollArea>

          {/* 详细信息 */}
          {selectedActivity && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  {getAgentIcon(selectedActivity.agent_name)}
                  {selectedActivity.agent_name}
                </CardTitle>
                <CardDescription>
                  执行详情 - {formatTime(selectedActivity.started_at)}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm font-medium">状态</label>
                    <div className="flex items-center gap-2 mt-1">
                      {getStatusIcon(selectedActivity.status)}
                      <span>{selectedActivity.status}</span>
                    </div>
                  </div>
                  <div>
                    <label className="text-sm font-medium">阶段</label>
                    <div className="mt-1">
                      <Badge className={getStageColor(selectedActivity.stage)}>
                        {selectedActivity.stage}
                      </Badge>
                    </div>
                  </div>
                </div>
                
                <Separator />
                
                {selectedActivity.inputs && (
                  <div>
                    <label className="text-sm font-medium">输入数据</label>
                    <ScrollArea className="h-32 mt-2">
                      <pre className="text-xs bg-muted p-2 rounded">
                        {JSON.stringify(selectedActivity.inputs, null, 2)}
                      </pre>
                    </ScrollArea>
                  </div>
                )}
                
                {selectedActivity.outputs && (
                  <div>
                    <label className="text-sm font-medium">输出结果</label>
                    <ScrollArea className="h-32 mt-2">
                      <pre className="text-xs bg-muted p-2 rounded">
                        {JSON.stringify(selectedActivity.outputs, null, 2)}
                      </pre>
                    </ScrollArea>
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>
      </SheetContent>
    </Sheet>
  );
}
