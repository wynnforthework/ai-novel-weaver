import React, { useState, useEffect } from 'react';
import { apiGet, apiPost } from '../../lib/api-config';

// 简单的SVG图标组件
const PlayIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
  </svg>
);

const SquareIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8 7a1 1 0 000 2h4a1 1 0 100-2H8z" clipRule="evenodd" />
  </svg>
);

const ClockIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
  </svg>
);

const CheckCircleIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
  </svg>
);

const AlertCircleIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
  </svg>
);

const ActivityIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
  </svg>
);

const TrendingUpIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M12 7a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0V8.414l-4.293 4.293a1 1 0 01-1.414 0L8 10.414l-4.293 4.293a1 1 0 01-1.414-1.414l5-5a1 1 0 011.414 0L11 10.586 14.586 7H12z" clipRule="evenodd" />
  </svg>
);

// Pipeline状态接口
interface PipelineStatus {
  novel_id: number;
  status: 'idle' | 'running' | 'completed' | 'failed';
  current_stage?: string;
  progress: number;
  stages_completed: string[];
  stages_remaining: string[];
  error_message?: string;
  execution_history: Array<{
    stage: string;
    agent: string;
    success: boolean;
    executed_at: string;
    feedback?: string;
  }>;
  started_at?: string;
}

// 质量指标接口
interface QualityMetrics {
  novel_id: number;
  overall_score: number;
  dimension_scores: {
    [key: string]: number;
  };
  validation_results: any[];
  last_updated: string;
}

// Agent信息接口
interface AgentInfo {
  name: string;
  type: 'PLANNING' | 'CREATION' | 'VALIDATOR' | 'MEMORY' | 'EVALUATION';
  description: string;
}

interface PipelineStatusProps {
  novelId: number;
  onStatusChange?: (status: PipelineStatus) => void;
}

export default function PipelineStatus({ novelId, onStatusChange }: PipelineStatusProps) {
  const [status, setStatus] = useState<PipelineStatus | null>(null);
  const [metrics, setMetrics] = useState<QualityMetrics | null>(null);
  const [agents, setAgents] = useState<AgentInfo[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [autoRefresh, setAutoRefresh] = useState(false);

  // 获取流水线状态
  const fetchPipelineStatus = async () => {
    try {
      const response = await fetch(`/api/v1/pipeline/novels/${novelId}/pipeline/status`);
      if (!response.ok) {
        throw new Error('Failed to fetch pipeline status');
      }
      const data = await response.json();
      setStatus(data);
      onStatusChange?.(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    }
  };

  // 获取质量指标
  const fetchQualityMetrics = async () => {
    try {
      const response = await fetch(`/api/v1/pipeline/novels/${novelId}/quality`);
      if (!response.ok) {
        throw new Error('Failed to fetch quality metrics');
      }
      const data = await response.json();
      setMetrics(data);
    } catch (err) {
      console.error('Failed to fetch quality metrics:', err);
    }
  };

  // 获取Agent信息
  const fetchAgents = async () => {
    try {
      const response = await fetch('/api/v1/pipeline/agents');
      if (!response.ok) {
        throw new Error('Failed to fetch agents');
      }
      const data = await response.json();
      setAgents(data);
    } catch (err) {
      console.error('Failed to fetch agents:', err);
    }
  };

  // 启动流水线
  const startPipeline = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/v1/pipeline/novels/${novelId}/pipeline/start`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          novel_id: novelId,
          config: {}
        }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to start pipeline');
      }
      
      const data = await response.json();
      setStatus(data);
      setAutoRefresh(true);
      onStatusChange?.(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start pipeline');
    } finally {
      setIsLoading(false);
    }
  };

  // 停止流水线
  const stopPipeline = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/v1/pipeline/novels/${novelId}/pipeline/stop`, {
        method: 'POST',
      });
      
      if (!response.ok) {
        throw new Error('Failed to stop pipeline');
      }
      
      setAutoRefresh(false);
      await fetchPipelineStatus();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to stop pipeline');
    } finally {
      setIsLoading(false);
    }
  };

  // 自动刷新
  useEffect(() => {
    if (autoRefresh && status?.status === 'running') {
      const interval = setInterval(() => {
        fetchPipelineStatus();
        fetchQualityMetrics();
      }, 2000);
      
      return () => clearInterval(interval);
    }
  }, [autoRefresh, status?.status]);

  // 初始化数据
  useEffect(() => {
    fetchPipelineStatus();
    fetchQualityMetrics();
    fetchAgents();
  }, [novelId]);

  // 停止自动刷新当流水线完成或失败
  useEffect(() => {
    if (status?.status === 'completed' || status?.status === 'failed') {
      setAutoRefresh(false);
    }
  }, [status?.status]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running': return 'text-blue-600';
      case 'completed': return 'text-green-600';
      case 'failed': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running': return <ActivityIcon />;
      case 'completed': return <CheckCircleIcon />;
      case 'failed': return <AlertCircleIcon />;
      default: return <ClockIcon />;
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const formatStage = (stage: string) => {
    return stage.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
          <ActivityIcon />
          AI Agent Pipeline
        </h3>
        
        <div className="flex items-center gap-2">
          {status?.status === 'running' ? (
            <button
              onClick={stopPipeline}
              disabled={isLoading}
              className="flex items-center gap-2 px-3 py-1.5 bg-red-100 text-red-700 rounded-md hover:bg-red-200 disabled:opacity-50"
            >
              <SquareIcon />
              Stop
            </button>
          ) : (
            <button
              onClick={startPipeline}
              disabled={isLoading}
              className="flex items-center gap-2 px-3 py-1.5 bg-blue-100 text-blue-700 rounded-md hover:bg-blue-200 disabled:opacity-50"
            >
              <PlayIcon />
              Start Pipeline
            </button>
          )}
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md">
          <p className="text-sm text-red-700">{error}</p>
        </div>
      )}

      {status && (
        <div className="space-y-6">
          {/* 状态概览 */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-gray-50 p-4 rounded-lg">
              <div className="flex items-center gap-2 mb-2">
                {getStatusIcon(status.status)}
                <span className={`font-medium ${getStatusColor(status.status)}`}>
                  {status.status.toUpperCase()}
                </span>
              </div>
              {status.current_stage && (
                <p className="text-sm text-gray-600">
                  Current: {formatStage(status.current_stage)}
                </p>
              )}
            </div>

            <div className="bg-gray-50 p-4 rounded-lg">
              <div className="flex items-center gap-2 mb-2">
                <TrendingUpIcon />
                <span className="font-medium text-gray-900">Progress</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${status.progress * 100}%` }}
                />
              </div>
              <p className="text-sm text-gray-600 mt-1">
                {Math.round(status.progress * 100)}%
              </p>
            </div>

            <div className="bg-gray-50 p-4 rounded-lg">
              <div className="flex items-center gap-2 mb-2">
                <CheckCircleIcon />
                <span className="font-medium text-gray-900">Completed</span>
              </div>
              <p className="text-sm text-gray-600">
                {status.stages_completed.length} / {status.stages_completed.length + status.stages_remaining.length} stages
              </p>
            </div>
          </div>

          {/* 质量指标 */}
          {metrics && (
            <div className="bg-gray-50 p-4 rounded-lg">
              <h4 className="font-medium text-gray-900 mb-3">Quality Metrics</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center">
                  <div className={`text-2xl font-bold ${getScoreColor(metrics.overall_score)}`}>
                    {Math.round(metrics.overall_score * 100)}%
                  </div>
                  <div className="text-sm text-gray-600">Overall</div>
                </div>
                {Object.entries(metrics.dimension_scores).map(([dimension, score]) => (
                  <div key={dimension} className="text-center">
                    <div className={`text-2xl font-bold ${getScoreColor(score)}`}>
                      {Math.round(score * 100)}%
                    </div>
                    <div className="text-sm text-gray-600 capitalize">
                      {dimension.replace(/_/g, ' ')}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 执行历史 */}
          {status.execution_history.length > 0 && (
            <div className="bg-gray-50 p-4 rounded-lg">
              <h4 className="font-medium text-gray-900 mb-3">Execution History</h4>
              <div className="space-y-2 max-h-40 overflow-y-auto">
                {status.execution_history.slice(-5).map((entry, index) => (
                  <div key={index} className="flex items-center gap-3 text-sm">
                    <div className={`w-2 h-2 rounded-full ${entry.success ? 'bg-green-500' : 'bg-red-500'}`} />
                    <span className="text-gray-600">
                      {formatStage(entry.stage)} - {entry.agent}
                    </span>
                    <span className="text-gray-400 ml-auto">
                      {new Date(entry.executed_at).toLocaleTimeString()}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Agent信息 */}
          {agents.length > 0 && (
            <div className="bg-gray-50 p-4 rounded-lg">
              <h4 className="font-medium text-gray-900 mb-3">Available Agents</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {agents.map((agent, index) => (
                  <div key={index} className="flex items-center gap-2 text-sm">
                    <div className={`w-2 h-2 rounded-full ${
                      agent.type === 'PLANNING' ? 'bg-blue-500' :
                      agent.type === 'CREATION' ? 'bg-green-500' :
                      agent.type === 'VALIDATOR' ? 'bg-yellow-500' :
                      agent.type === 'MEMORY' ? 'bg-purple-500' :
                      'bg-pink-500'
                    }`} />
                    <span className="font-medium text-gray-900">{agent.name}</span>
                    <span className="text-gray-500">({agent.type})</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
} 