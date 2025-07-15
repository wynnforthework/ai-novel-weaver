# AI Agent系统
# 基于智能代理的模块化协作框架

from .base import BaseAgent, AgentResult, AgentContext, AgentType, ValidationResult
from .memory import MemoryFabric
from .orchestrator import PipelineOrchestrator
from .planning import StoryBlueprintAgent, ArcOutlineAgent, PlanningEvaluationAgent
from .creation import SummaryAgent, ContentAgent, GenericImproveAgent
from .validator import GenericValidatorAgent, WorldConsistencyValidatorAgent, VoiceConsistencyValidatorAgent, LogicValidatorAgent
from .memory_agents import WorldStateAgent, CharacterAgent, ForeshadowTrackerAgent, TimelineAgent, VoiceAgent
from .evaluation import ReaderEngagementAgent, StyleMonitorAgent, SimulatedReaderAgent

__all__ = [
    'BaseAgent',
    'AgentResult', 
    'AgentContext',
    'AgentType',
    'ValidationResult',
    'MemoryFabric',
    'PipelineOrchestrator',
    'StoryBlueprintAgent',
    'ArcOutlineAgent', 
    'PlanningEvaluationAgent',
    'SummaryAgent',
    'ContentAgent',
    'GenericImproveAgent',
    'GenericValidatorAgent',
    'WorldConsistencyValidatorAgent',
    'VoiceConsistencyValidatorAgent',
    'LogicValidatorAgent',
    'WorldStateAgent',
    'CharacterAgent',
    'ForeshadowTrackerAgent',
    'TimelineAgent',
    'VoiceAgent',
    'ReaderEngagementAgent',
    'StyleMonitorAgent',
    'SimulatedReaderAgent'
] 