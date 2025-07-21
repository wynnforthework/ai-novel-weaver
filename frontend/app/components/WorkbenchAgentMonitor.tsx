'use client';

import { Button } from '@/components/ui/button';
import { Bot } from 'lucide-react';

interface WorkbenchAgentMonitorProps {
  novelId: number;
  chapterId?: number;
  isVisible?: boolean;
}

export default function WorkbenchAgentMonitor({ novelId, chapterId, isVisible = false }: WorkbenchAgentMonitorProps) {
  const handleOpenAgentMonitor = () => {
    // 打开独立的智能体监控页面
    window.location.href = `/?view=agent_monitor&novelId=${novelId}${chapterId ? `&chapterId=${chapterId}` : ''}`;
  };

  if (!isVisible) return null;

  return (
    <Button
      variant="outline"
      size="sm"
      onClick={handleOpenAgentMonitor}
      className="gap-2"
    >
      <Bot className="w-4 h-4" />
      <span className="hidden sm:inline">智能体监控</span>
    </Button>
  );
}