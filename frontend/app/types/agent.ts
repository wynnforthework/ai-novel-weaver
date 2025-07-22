/**
 * 智能体执行相关的类型定义
 */

export interface AgentExecution {
  id: string;
  agent_name?: string; // 来自后端API的字段名
  agent?: string;      // 统一后的字段名
  stage: string;
  status: 'running' | 'completed' | 'failed' | 'waiting';
  started_at: string;
  completed_at?: string;
  duration?: number;
  chapter_id?: number;
  inputs?: any;
  outputs?: any;
  error_message?: string;
  execution_count?: number;
  is_loop?: boolean;
}

export interface AgentMonitorProps {
  taskId?: string;
  novelId?: number;
  isVisible?: boolean;
  onToggleVisibility?: () => void;
}

export interface AgentFlowDiagramProps {
  taskId?: string;
  novelId?: number;
  executions: AgentExecution[];
  onRefresh?: () => void;
  isLoading?: boolean;
}
