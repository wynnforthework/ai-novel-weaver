'use client';

import { useState, useEffect, useRef, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { 
  Bot, 
  CheckCircle, 
  XCircle, 
  Clock, 
  RefreshCw,
  Activity,
  Zap,
  Brain,
  FileText,
  Settings,
  Eye
} from 'lucide-react';

interface AgentExecution {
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

interface AgentFlowDiagramProps {
  taskId?: string;
  novelId?: number;
  executions: AgentExecution[];
  onRefresh?: () => void;
  isLoading?: boolean;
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
  'blueprint': '#3B82F6',
  'arc_outline': '#8B5CF6',
  'chapter_summary': '#10B981',
  'chapter_content': '#F59E0B',
  'validation': '#EF4444',
  'improvement': '#EC4899',
  'memory_update': '#6366F1',
  'evaluation': '#84CC16',
};

// 定义智能体流程图的节点连接关系
const AGENT_FLOW = {
  'ConfigArchitectAgent': ['StoryBlueprintAgent'],
  'StoryBlueprintAgent': ['ArcOutlineAgent'],
  'ArcOutlineAgent': ['SummaryAgent'],
  'SummaryAgent': ['ContentAgent'],
  'ContentAgent': ['ValidationAgent', 'WorldStateAgent'],
  'ValidationAgent': ['ImprovementAgent'],
  'ImprovementAgent': ['ContentAgent'], // 循环回到内容生成
  'WorldStateAgent': ['CharacterAgent'],
  'CharacterAgent': ['AnalysisAgent'],
  'AnalysisAgent': []
};

export default function AgentFlowDiagram({ 
  taskId, 
  novelId, 
  executions, 
  onRefresh, 
  isLoading = false 
}: AgentFlowDiagramProps) {
  const svgRef = useRef<SVGSVGElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [selectedNode, setSelectedNode] = useState<string | null>(null);
  const [nodePositions, setNodePositions] = useState<Record<string, { x: number; y: number }>>({});
  const [viewBox, setViewBox] = useState({ x: 0, y: 0, width: 800, height: 500 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [scale, setScale] = useState(1);

  // 计算节点位置
  useEffect(() => {
    const positions: Record<string, { x: number; y: number }> = {};
    const agents = Object.keys(AGENT_FLOW);
    
    // 使用层次布局算法
    const layers: string[][] = [];
    const visited = new Set<string>();
    
    // 第一层：没有前置依赖的节点
    const firstLayer = agents.filter(agent => 
      !agents.some(other => AGENT_FLOW[other].includes(agent))
    );
    layers.push(firstLayer);
    firstLayer.forEach(agent => visited.add(agent));
    
    // 后续层：基于依赖关系
    while (visited.size < agents.length) {
      const nextLayer: string[] = [];
      agents.forEach(agent => {
        if (!visited.has(agent)) {
          const dependencies = agents.filter(other => AGENT_FLOW[other].includes(agent));
          if (dependencies.every(dep => visited.has(dep))) {
            nextLayer.push(agent);
          }
        }
      });
      
      if (nextLayer.length === 0) {
        // 处理循环依赖，添加剩余节点
        agents.forEach(agent => {
          if (!visited.has(agent)) {
            nextLayer.push(agent);
          }
        });
      }
      
      layers.push(nextLayer);
      nextLayer.forEach(agent => visited.add(agent));
    }
    
    // 计算位置
    const layerHeight = 120;
    const nodeWidth = 160;
    const startY = 50;
    
    layers.forEach((layer, layerIndex) => {
      const layerY = startY + layerIndex * layerHeight;
      const totalWidth = layer.length * nodeWidth;
      const startX = Math.max(50, (800 - totalWidth) / 2);
      
      layer.forEach((agent, nodeIndex) => {
        positions[agent] = {
          x: startX + nodeIndex * nodeWidth + nodeWidth / 2,
          y: layerY
        };
      });
    });
    
    setNodePositions(positions);
  }, []);

  // 自动居中到正在运行的节点
  const centerOnRunningNode = useCallback(() => {
    const runningExecution = executions.find(e => e.status === 'running');
    if (runningExecution && nodePositions[runningExecution.agent_name]) {
      const nodePos = nodePositions[runningExecution.agent_name];
      const newViewBox = {
        x: nodePos.x - viewBox.width / 2,
        y: nodePos.y - viewBox.height / 2,
        width: viewBox.width,
        height: viewBox.height
      };
      setViewBox(newViewBox);
    }
  }, [executions, nodePositions, viewBox.width, viewBox.height]);

  // 当有新的运行中节点时自动居中
  useEffect(() => {
    if (Object.keys(nodePositions).length > 0) {
      centerOnRunningNode();
    }
  }, [executions, nodePositions, centerOnRunningNode]);

  // 拖拽处理函数
  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    if (e.button === 0) { // 左键
      setIsDragging(true);
      setDragStart({ x: e.clientX, y: e.clientY });
      e.preventDefault();
    }
  }, []);

  const handleMouseMove = useCallback((e: React.MouseEvent) => {
    if (isDragging) {
      const deltaX = e.clientX - dragStart.x;
      const deltaY = e.clientY - dragStart.y;

      setViewBox(prev => ({
        ...prev,
        x: prev.x - deltaX / scale,
        y: prev.y - deltaY / scale
      }));

      setDragStart({ x: e.clientX, y: e.clientY });
    }
  }, [isDragging, dragStart, scale]);

  const handleMouseUp = useCallback(() => {
    setIsDragging(false);
  }, []);

  // 缩放处理
  const handleWheel = useCallback((e: React.WheelEvent) => {
    e.preventDefault();
    const delta = e.deltaY > 0 ? 0.9 : 1.1;
    const newScale = Math.max(0.1, Math.min(3, scale * delta));

    if (newScale !== scale) {
      const rect = containerRef.current?.getBoundingClientRect();
      if (rect) {
        const centerX = e.clientX - rect.left;
        const centerY = e.clientY - rect.top;

        // 计算缩放中心点在SVG坐标系中的位置
        const svgX = viewBox.x + (centerX / rect.width) * viewBox.width;
        const svgY = viewBox.y + (centerY / rect.height) * viewBox.height;

        // 调整viewBox以保持缩放中心点不变
        const newWidth = viewBox.width / newScale * scale;
        const newHeight = viewBox.height / newScale * scale;

        setViewBox({
          x: svgX - (centerX / rect.width) * newWidth,
          y: svgY - (centerY / rect.height) * newHeight,
          width: newWidth,
          height: newHeight
        });

        setScale(newScale);
      }
    }
  }, [scale, viewBox]);

  // 重置视图
  const resetView = useCallback(() => {
    setViewBox({ x: 0, y: 0, width: 800, height: 500 });
    setScale(1);
  }, []);

  const getNodeStatus = (agentName: string) => {
    const agentExecutions = executions.filter(e => e.agent_name === agentName);
    if (agentExecutions.length === 0) return 'waiting';
    
    const latest = agentExecutions[agentExecutions.length - 1];
    return latest.status;
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running': return '#3B82F6';
      case 'completed': return '#10B981';
      case 'failed': return '#EF4444';
      case 'waiting': return '#6B7280';
      default: return '#6B7280';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running':
        return <RefreshCw className="w-4 h-4 animate-spin text-white" />;
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-white" />;
      case 'failed':
        return <XCircle className="w-4 h-4 text-white" />;
      case 'waiting':
        return <Clock className="w-4 h-4 text-white" />;
      default:
        return <Bot className="w-4 h-4 text-white" />;
    }
  };

  const getAgentIcon = (agentName: string) => {
    const IconComponent = AGENT_ICONS[agentName] || Bot;
    return <IconComponent className="w-5 h-5 text-white" />;
  };

  const renderConnections = () => {
    const connections: JSX.Element[] = [];
    
    Object.entries(AGENT_FLOW).forEach(([fromAgent, toAgents]) => {
      const fromPos = nodePositions[fromAgent];
      if (!fromPos) return;
      
      toAgents.forEach(toAgent => {
        const toPos = nodePositions[toAgent];
        if (!toPos) return;
        
        // 计算连接线路径
        const dx = toPos.x - fromPos.x;
        const dy = toPos.y - fromPos.y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        
        // 调整起点和终点，避免与节点重叠
        const nodeRadius = 30;
        const startX = fromPos.x + (dx / distance) * nodeRadius;
        const startY = fromPos.y + (dy / distance) * nodeRadius;
        const endX = toPos.x - (dx / distance) * nodeRadius;
        const endY = toPos.y - (dy / distance) * nodeRadius;
        
        // 检查是否是循环连接
        const isLoop = AGENT_FLOW[toAgent]?.includes(fromAgent);
        
        connections.push(
          <g key={`${fromAgent}-${toAgent}`}>
            <line
              x1={startX}
              y1={startY}
              x2={endX}
              y2={endY}
              stroke={isLoop ? '#EC4899' : '#6B7280'}
              strokeWidth={isLoop ? 3 : 2}
              strokeDasharray={isLoop ? '5,5' : 'none'}
              markerEnd="url(#arrowhead)"
            />
          </g>
        );
      });
    });
    
    return connections;
  };

  const renderNodes = () => {
    return Object.entries(nodePositions).map(([agentName, position]) => {
      const status = getNodeStatus(agentName);
      const statusColor = getStatusColor(status);
      const isSelected = selectedNode === agentName;
      
      return (
        <g 
          key={agentName} 
          transform={`translate(${position.x}, ${position.y})`}
          className="cursor-pointer"
          onClick={() => setSelectedNode(agentName)}
        >
          {/* 节点背景圆圈 */}
          <circle
            r={isSelected ? 35 : 30}
            fill={statusColor}
            stroke={isSelected ? '#1F2937' : 'none'}
            strokeWidth={isSelected ? 3 : 0}
            className="transition-all duration-200"
          />
          
          {/* 状态指示器 */}
          <circle
            r={8}
            cx={20}
            cy={-20}
            fill="white"
            stroke={statusColor}
            strokeWidth={2}
          />
          <g transform="translate(16, -24)">
            {getStatusIcon(status)}
          </g>
          
          {/* 智能体图标 */}
          <g transform="translate(-12, -12)">
            {getAgentIcon(agentName)}
          </g>
          
          {/* 节点标签 */}
          <text
            y={45}
            textAnchor="middle"
            className="text-xs font-medium fill-gray-700"
            style={{ fontSize: '10px' }}
          >
            {agentName.replace('Agent', '')}
          </text>
        </g>
      );
    });
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <Activity className="w-5 h-5" />
              智能体执行流程图
            </CardTitle>
            <CardDescription>
              实时显示AI智能体的执行流程和状态连接
            </CardDescription>
          </div>
          <Button
            onClick={onRefresh}
            variant="outline"
            size="sm"
            disabled={isLoading}
            className="gap-2"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
            刷新
          </Button>
        </div>
      </CardHeader>
      
      <CardContent>
        <div className="space-y-4">
          {/* 图例和控制按钮 */}
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap gap-4 text-xs">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-blue-500 rounded-full"></div>
                <span>运行中</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                <span>已完成</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-red-500 rounded-full"></div>
                <span>失败</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-gray-500 rounded-full"></div>
                <span>等待中</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-6 h-0.5 bg-pink-500" style={{ borderStyle: 'dashed' }}></div>
                <span>循环连接</span>
              </div>
            </div>

            {/* 控制按钮 */}
            <div className="flex gap-2">
              <Button
                onClick={centerOnRunningNode}
                variant="outline"
                size="sm"
                className="gap-2 text-xs"
                disabled={!executions.some(e => e.status === 'running')}
              >
                <Activity className="w-3 h-3" />
                居中运行节点
              </Button>
              <Button
                onClick={resetView}
                variant="outline"
                size="sm"
                className="gap-2 text-xs"
              >
                <Eye className="w-3 h-3" />
                重置视图
              </Button>
            </div>
          </div>
          
          {/* 操作提示 */}
          <div className="text-xs text-gray-500 mb-2">
            💡 提示: 拖拽移动视图，滚轮缩放，点击节点查看详情
          </div>

          {/* SVG 流程图 */}
          <div
            ref={containerRef}
            className="border rounded-lg bg-gray-50 overflow-hidden relative"
            style={{ cursor: isDragging ? 'grabbing' : 'grab' }}
          >
            <svg
              ref={svgRef}
              width="100%"
              height="500"
              viewBox={`${viewBox.x} ${viewBox.y} ${viewBox.width} ${viewBox.height}`}
              className="min-w-[800px] min-h-[500px]"
              onMouseDown={handleMouseDown}
              onMouseMove={handleMouseMove}
              onMouseUp={handleMouseUp}
              onMouseLeave={handleMouseUp}
              onWheel={handleWheel}
            >
              {/* 箭头标记定义 */}
              <defs>
                <marker
                  id="arrowhead"
                  markerWidth="10"
                  markerHeight="7"
                  refX="9"
                  refY="3.5"
                  orient="auto"
                >
                  <polygon
                    points="0 0, 10 3.5, 0 7"
                    fill="#6B7280"
                  />
                </marker>
              </defs>
              
              {/* 渲染连接线 */}
              {renderConnections()}
              
              {/* 渲染节点 */}
              {renderNodes()}
            </svg>
          </div>
          
          {/* 选中节点的详细信息 */}
          {selectedNode && (
            <Card className="bg-blue-50 border-blue-200">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm flex items-center gap-2">
                  {getAgentIcon(selectedNode)}
                  {selectedNode}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium">状态:</span>
                    <Badge 
                      style={{ 
                        backgroundColor: getStatusColor(getNodeStatus(selectedNode)),
                        color: 'white'
                      }}
                    >
                      {getNodeStatus(selectedNode)}
                    </Badge>
                  </div>
                  
                  {executions.filter(e => e.agent_name === selectedNode).length > 0 && (
                    <div>
                      <span className="text-sm font-medium">执行次数:</span>
                      <span className="ml-2 text-sm">
                        {executions.filter(e => e.agent_name === selectedNode).length}
                      </span>
                    </div>
                  )}
                  
                  <div>
                    <span className="text-sm font-medium">连接到:</span>
                    <div className="flex flex-wrap gap-1 mt-1">
                      {AGENT_FLOW[selectedNode]?.map(target => (
                        <Badge key={target} variant="outline" className="text-xs">
                          {target.replace('Agent', '')}
                        </Badge>
                      )) || <span className="text-xs text-gray-500">无后续节点</span>}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
