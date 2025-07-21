"""
LLM模型配置管理API
提供模型查询、配置和切换功能
"""
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from ...services.llm_service import LLMService, TaskType, ModelProvider, get_llm_service_with_settings

router = APIRouter()

# --- Request/Response Models ---
class ModelConfigResponse(BaseModel):
    model_id: str
    provider: str
    name: str
    description: str
    strengths: List[str]
    max_tokens: int
    temperature: float
    cost_per_1k_tokens: float
    context_length: int = 4096

class TaskModelConfigRequest(BaseModel):
    task_type: str
    model_id: str

class TaskModelConfigResponse(BaseModel):
    task_type: str
    model_id: str
    model_name: str

class ModelRecommendationResponse(BaseModel):
    task_type: str
    recommended_models: List[ModelConfigResponse]

class ModelUsageStatsResponse(BaseModel):
    current_models: Dict[str, str]
    available_models_count: int
    providers: List[str]

class ApplyModelToAllTasksRequest(BaseModel):
    model_id: str

class RefreshModelsResponse(BaseModel):
    success: bool
    message: str
    models_count: int

# --- API Endpoints ---

@router.get("/models", response_model=List[ModelConfigResponse])
def get_available_models():
    """获取所有可用的LLM模型"""
    try:
        llm_service = get_llm_service_with_settings()
        available_models = llm_service.get_available_models()
        
        response = []
        for model_config in available_models.values():
            response.append(ModelConfigResponse(
                model_id=model_config.model_id,
                provider=model_config.provider.value,
                name=model_config.name,
                description=model_config.description,
                strengths=model_config.strengths,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature,
                cost_per_1k_tokens=model_config.cost_per_1k_tokens,
                context_length=model_config.context_length
            ))
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get available models: {str(e)}"
        )

@router.post("/models/refresh", response_model=RefreshModelsResponse)
def refresh_online_models():
    """刷新在线模型列表"""
    try:
        llm_service = get_llm_service_with_settings()
        success = llm_service.refresh_available_models()
        
        models_count = len(llm_service.get_available_models())
        
        return RefreshModelsResponse(
            success=success,
            message="Successfully refreshed online models" if success else "Failed to fetch online models, using default configuration",
            models_count=models_count
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to refresh models: {str(e)}"
        )

@router.post("/models/apply-to-all-tasks", response_model=Dict[str, str])
def apply_model_to_all_tasks(request: ApplyModelToAllTasksRequest):
    """将指定模型应用到所有任务类型"""
    try:
        llm_service = get_llm_service_with_settings()
        
        # 应用模型到所有任务（LLMService会自动验证模型ID，包括在线模型）
        llm_service.apply_model_to_all_tasks(request.model_id)
        
        return {
            "message": f"Model {request.model_id} applied to all tasks successfully",
            "model_id": request.model_id
        }
        
    except HTTPException:
        raise
    except ValueError as e:
        # 处理模型不存在的错误
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to apply model to all tasks: {str(e)}"
        )

@router.get("/models/online", response_model=List[ModelConfigResponse])
def get_online_models():
    """获取在线模型列表"""
    try:
        llm_service = LLMService()
        online_models = llm_service.fetch_online_models()
        
        response = []
        for model_config in online_models.values():
            response.append(ModelConfigResponse(
                model_id=model_config.model_id,
                provider=model_config.provider.value,
                name=model_config.name,
                description=model_config.description,
                strengths=model_config.strengths,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature,
                cost_per_1k_tokens=model_config.cost_per_1k_tokens,
                context_length=model_config.context_length
            ))
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get online models: {str(e)}"
        )

@router.get("/recommendations/{task_type}", response_model=ModelRecommendationResponse)
def get_model_recommendations(task_type: str):
    """为特定任务类型获取推荐模型"""
    try:
        # 验证任务类型
        try:
            task_enum = TaskType(task_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid task type: {task_type}"
            )
        
        llm_service = get_llm_service_with_settings()
        recommended_models = llm_service.get_recommended_models_for_task(task_enum)
        
        response_models = []
        for model_config in recommended_models:
            response_models.append(ModelConfigResponse(
                model_id=model_config.model_id,
                provider=model_config.provider.value,
                name=model_config.name,
                description=model_config.description,
                strengths=model_config.strengths,
                max_tokens=model_config.max_tokens,
                temperature=model_config.temperature,
                cost_per_1k_tokens=model_config.cost_per_1k_tokens,
                context_length=model_config.context_length
            ))
        
        return ModelRecommendationResponse(
            task_type=task_type,
            recommended_models=response_models
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get model recommendations: {str(e)}"
        )

@router.get("/current-config", response_model=List[TaskModelConfigResponse])
def get_current_model_config():
    """获取当前所有任务类型的模型配置"""
    try:
        llm_service = get_llm_service_with_settings()
        available_models = llm_service.get_available_models()
        
        response = []
        for task_type in TaskType:
            current_model_id = llm_service.get_current_model_for_task(task_type)
            model_config = available_models.get(current_model_id)
            
            response.append(TaskModelConfigResponse(
                task_type=task_type.value,
                model_id=current_model_id,
                model_name=model_config.name if model_config else current_model_id
            ))
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get current model config: {str(e)}"
        )

@router.post("/set-model", response_model=Dict[str, str])
def set_model_for_task(request: TaskModelConfigRequest):
    """为特定任务类型设置模型"""
    try:
        # 验证任务类型
        try:
            task_enum = TaskType(request.task_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid task type: {request.task_type}"
            )
        
        llm_service = get_llm_service_with_settings()
        
        # 验证模型ID
        available_models = llm_service.get_available_models()
        if request.model_id not in available_models:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Model {request.model_id} not found in available models"
            )
        
        # 设置模型
        llm_service.set_model_for_task(task_enum, request.model_id)
        
        return {
            "message": f"Model {request.model_id} set for task {request.task_type}",
            "task_type": request.task_type,
            "model_id": request.model_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set model: {str(e)}"
        )

@router.get("/usage-stats", response_model=ModelUsageStatsResponse)
def get_model_usage_stats():
    """获取模型使用统计"""
    try:
        llm_service = get_llm_service_with_settings()
        stats = llm_service.get_model_usage_stats()
        
        return ModelUsageStatsResponse(
            current_models=stats["current_models"],
            available_models_count=stats["available_models_count"],
            providers=stats["providers"]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get usage stats: {str(e)}"
        )

@router.get("/task-types", response_model=List[Dict[str, str]])
def get_task_types():
    """获取所有可用的任务类型"""
    try:
        task_types = []
        task_names = {
            TaskType.CREATIVE_WRITING: "创意写作",
            TaskType.PLOT_DEVELOPMENT: "情节发展",
            TaskType.CHARACTER_DEVELOPMENT: "人物发展",
            TaskType.DIALOGUE: "对话生成",
            TaskType.WORLD_BUILDING: "世界构建",
            TaskType.EDITING: "编辑润色",
            TaskType.ANALYSIS: "分析评估"
        }
        
        for task_type in TaskType:
            task_types.append({
                "value": task_type.value,
                "name": task_names.get(task_type, task_type.value),
                "description": f"用于{task_names.get(task_type, task_type.value)}的任务"
            })
        
        return task_types
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get task types: {str(e)}"
        )

@router.post("/test-model", response_model=Dict[str, Any])
def test_model_generation(model_id: str, prompt: str = "你好，请介绍一下你自己。"):
    """测试指定模型的生成能力"""
    try:
        llm_service = get_llm_service_with_settings()
        
        # 验证模型ID
        available_models = llm_service.get_available_models()
        if model_id not in available_models:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Model {model_id} not found in available models"
            )
        
        # 生成测试文本
        result = llm_service.generate_text(
            prompt=prompt,
            model=model_id,
            max_tokens=200
        )
        
        model_config = available_models[model_id]
        
        return {
            "model_id": model_id,
            "model_name": model_config.name,
            "prompt": prompt,
            "result": result,
            "status": "success"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        return {
            "model_id": model_id,
            "prompt": prompt,
            "result": f"Error: {str(e)}",
            "status": "error"
        } 

@router.get("/presets", response_model=List[Dict[str, Any]])
def get_model_presets():
    """获取预设的模型配置方案"""
    try:
        presets = [
            {
                "id": "creative_focus",
                "name": "创意写作优先",
                "description": "专注于创意写作和故事构思的模型配置",
                "icon": "✨",
                "config": {
                    "creative_writing": "anthropic/claude-3-opus-20240229",
                    "plot_development": "anthropic/claude-3-sonnet-20240229",
                    "character_development": "anthropic/claude-3-sonnet-20240229",
                    "dialogue": "openai/gpt-4o",
                    "world_building": "anthropic/claude-3-opus-20240229",
                    "editing": "openai/gpt-4o",
                    "analysis": "anthropic/claude-3-opus-20240229"
                },
                "strengths": ["创意表达", "文学性", "深度思考"]
            },
            {
                "id": "balanced_performance",
                "name": "平衡性能",
                "description": "在质量和成本之间取得平衡的通用配置",
                "icon": "⚖️",
                "config": {
                    "creative_writing": "anthropic/claude-3-sonnet-20240229",
                    "plot_development": "openai/gpt-4o",
                    "character_development": "anthropic/claude-3-haiku-20240307",
                    "dialogue": "openai/gpt-4o-mini",
                    "world_building": "google/gemini-pro-1.5",
                    "editing": "openai/gpt-4o",
                    "analysis": "anthropic/claude-3-sonnet-20240229"
                },
                "strengths": ["性价比", "稳定性", "通用性"]
            },
            {
                "id": "cost_effective",
                "name": "成本优化",
                "description": "优化成本的经济型配置，适合大量内容生成",
                "icon": "💰",
                "config": {
                    "creative_writing": "anthropic/claude-3-haiku-20240307",
                    "plot_development": "openai/gpt-4o-mini",
                    "character_development": "anthropic/claude-3-haiku-20240307",
                    "dialogue": "openai/gpt-3.5-turbo",
                    "world_building": "meta-llama/llama-3.1-70b-instruct",
                    "editing": "openai/gpt-4o-mini",
                    "analysis": "anthropic/claude-3-haiku-20240307"
                },
                "strengths": ["低成本", "快速响应", "批量处理"]
            },
            {
                "id": "quality_premium",
                "name": "极致质量",
                "description": "追求最高质量的配置，适合精品创作",
                "icon": "👑",
                "config": {
                    "creative_writing": "anthropic/claude-3-opus-20240229",
                    "plot_development": "openai/gpt-4o",
                    "character_development": "anthropic/claude-3-opus-20240229",
                    "dialogue": "openai/gpt-4o",
                    "world_building": "google/gemini-pro-1.5",
                    "editing": "openai/gpt-4o",
                    "analysis": "anthropic/claude-3-opus-20240229"
                },
                "strengths": ["最高质量", "深度分析", "精细化处理"]
            },
            {
                "id": "chinese_optimized",
                "name": "中文优化",
                "description": "针对中文写作优化的模型配置",
                "icon": "🇨🇳",
                "config": {
                    "creative_writing": "anthropic/claude-3-sonnet-20240229",
                    "plot_development": "openai/gpt-4o",
                    "character_development": "anthropic/claude-3-sonnet-20240229",
                    "dialogue": "openai/gpt-4o",
                    "world_building": "anthropic/claude-3-sonnet-20240229",
                    "editing": "openai/gpt-4o",
                    "analysis": "anthropic/claude-3-sonnet-20240229"
                },
                "strengths": ["中文理解", "文化背景", "语言表达"]
            },
            {
                "id": "speed_focused",
                "name": "速度优先",
                "description": "注重响应速度的快速生成配置",
                "icon": "⚡",
                "config": {
                    "creative_writing": "anthropic/claude-3-haiku-20240307",
                    "plot_development": "openai/gpt-4o-mini",
                    "character_development": "anthropic/claude-3-haiku-20240307",
                    "dialogue": "openai/gpt-3.5-turbo",
                    "world_building": "anthropic/claude-3-haiku-20240307",
                    "editing": "openai/gpt-4o-mini",
                    "analysis": "anthropic/claude-3-haiku-20240307"
                },
                "strengths": ["快速响应", "高效处理", "实时交互"]
            }
        ]
        
        return presets
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get model presets: {str(e)}"
        )

@router.post("/apply-preset", response_model=Dict[str, str])
def apply_model_preset(preset_id: str):
    """应用预设的模型配置"""
    try:
        # 获取预设配置
        presets = get_model_presets()
        preset = next((p for p in presets if p["id"] == preset_id), None)
        
        if not preset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Preset {preset_id} not found"
            )
        
        llm_service = get_llm_service_with_settings()
        
        # 应用配置
        applied_count = 0
        for task_type_str, model_id in preset["config"].items():
            try:
                task_type = TaskType(task_type_str)
                llm_service.set_model_for_task(task_type, model_id)
                applied_count += 1
            except ValueError:
                continue  # 跳过无效的任务类型
        
        return {
            "message": f"Applied preset '{preset['name']}' successfully",
            "preset_id": preset_id,
            "applied_configs": str(applied_count)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to apply preset: {str(e)}"
        ) 