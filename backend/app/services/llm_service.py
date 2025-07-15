import os
import openai
from dotenv import load_dotenv
from typing import Dict, List, Optional
from enum import Enum

class ModelProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    META = "meta"
    MISTRAL = "mistral"
    COHERE = "cohere"

class TaskType(Enum):
    CREATIVE_WRITING = "creative_writing"
    PLOT_DEVELOPMENT = "plot_development"
    CHARACTER_DEVELOPMENT = "character_development"
    DIALOGUE = "dialogue"
    WORLD_BUILDING = "world_building"
    EDITING = "editing"
    ANALYSIS = "analysis"

class ModelConfig:
    """模型配置类"""
    def __init__(self, model_id: str, provider: ModelProvider, name: str, 
                 description: str, strengths: List[str], max_tokens: int = 4000,
                 temperature: float = 0.7, cost_per_1k_tokens: float = 0.01):
        self.model_id = model_id
        self.provider = provider
        self.name = name
        self.description = description
        self.strengths = strengths
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.cost_per_1k_tokens = cost_per_1k_tokens

class LLMService:
    """
    A service to interact with multiple Large Language Models (LLMs) via OpenRouter.
    
    This class handles API key management and provides a simple interface
    for generating text completions with different models optimized for different tasks.
    
    To use this service, you need to have an OpenRouter API key.
    1. Create a file named .env in the `backend` directory (if it doesn't exist).
    2. Add the following line to the .env file, replacing the old OPENAI_API_KEY:
       OPENROUTER_API_KEY="your_openrouter_api_key_here"
    
    The .env file is included in .gitignore and will not be committed to git.
    """
    
    def __init__(self):
        # Construct the path to the .env file located in the `backend` directory
        dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
        # Load environment variables from the specified .env file
        load_dotenv(dotenv_path=dotenv_path)
        
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables. "
                             "Please set it in the backend/.env file.")
        
        # Initialize the OpenAI client to point to the OpenRouter API
        self.client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            default_headers={
                "HTTP-Referer": "http://localhost:3000", # Can be your app's URL
                "X-Title": "AI Novel Weaver", # Can be your app's name
            },
        )
        
        # 初始化可用模型配置
        self.available_models = self._initialize_model_configs()
        
        # 默认模型配置
        self.default_models = {
            TaskType.CREATIVE_WRITING: "anthropic/claude-3-sonnet-20240229",
            TaskType.PLOT_DEVELOPMENT: "openai/gpt-4o",
            TaskType.CHARACTER_DEVELOPMENT: "anthropic/claude-3-haiku-20240307",
            TaskType.DIALOGUE: "openai/gpt-4o-mini",
            TaskType.WORLD_BUILDING: "google/gemini-pro-1.5",
            TaskType.EDITING: "openai/gpt-4o",
            TaskType.ANALYSIS: "anthropic/claude-3-opus-20240229"
        }
        
        # 当前选择的模型（可以被用户覆盖）
        self.current_models = self.default_models.copy()

    def _initialize_model_configs(self) -> Dict[str, ModelConfig]:
        """初始化可用模型配置"""
        return {
            # OpenAI Models
            "openai/gpt-4o": ModelConfig(
                model_id="openai/gpt-4o",
                provider=ModelProvider.OPENAI,
                name="GPT-4o",
                description="OpenAI最新的多模态模型，平衡性能和成本",
                strengths=["逻辑推理", "代码生成", "综合分析", "结构化输出"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.005
            ),
            "openai/gpt-4o-mini": ModelConfig(
                model_id="openai/gpt-4o-mini",
                provider=ModelProvider.OPENAI,
                name="GPT-4o Mini",
                description="轻量级版本，速度快，成本低",
                strengths=["快速响应", "成本效益", "简单任务"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.0015
            ),
            "openai/gpt-3.5-turbo": ModelConfig(
                model_id="openai/gpt-3.5-turbo",
                provider=ModelProvider.OPENAI,
                name="GPT-3.5 Turbo",
                description="经典模型，性价比高",
                strengths=["对话", "简单写作", "快速处理"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.001
            ),
            
            # Anthropic Models
            "anthropic/claude-3-opus-20240229": ModelConfig(
                model_id="anthropic/claude-3-opus-20240229",
                provider=ModelProvider.ANTHROPIC,
                name="Claude 3 Opus",
                description="Anthropic最强模型，擅长复杂推理和创意写作",
                strengths=["创意写作", "深度分析", "复杂推理", "长文本处理"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.015
            ),
            "anthropic/claude-3-sonnet-20240229": ModelConfig(
                model_id="anthropic/claude-3-sonnet-20240229",
                provider=ModelProvider.ANTHROPIC,
                name="Claude 3 Sonnet",
                description="平衡性能和成本的Claude模型",
                strengths=["创意写作", "对话", "内容生成", "文本分析"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.003
            ),
            "anthropic/claude-3-haiku-20240307": ModelConfig(
                model_id="anthropic/claude-3-haiku-20240307",
                provider=ModelProvider.ANTHROPIC,
                name="Claude 3 Haiku",
                description="快速且经济的Claude模型",
                strengths=["快速响应", "简洁回答", "成本效益"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.00025
            ),
            
            # Google Models
            "google/gemini-pro-1.5": ModelConfig(
                model_id="google/gemini-pro-1.5",
                provider=ModelProvider.GOOGLE,
                name="Gemini Pro 1.5",
                description="Google的多模态模型，支持长上下文",
                strengths=["长文本处理", "多模态", "信息检索", "综合分析"],
                max_tokens=8000,
                temperature=0.7,
                cost_per_1k_tokens=0.0025
            ),
            
            # Meta Models
            "meta-llama/llama-3.1-70b-instruct": ModelConfig(
                model_id="meta-llama/llama-3.1-70b-instruct",
                provider=ModelProvider.META,
                name="Llama 3.1 70B",
                description="Meta的开源模型，性能强劲",
                strengths=["开源", "多语言", "指令遵循", "代码生成"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.0004
            ),
            
            # Mistral Models
            "mistralai/mistral-large": ModelConfig(
                model_id="mistralai/mistral-large",
                provider=ModelProvider.MISTRAL,
                name="Mistral Large",
                description="Mistral的旗舰模型，多语言支持优秀",
                strengths=["多语言", "推理", "代码生成", "欧洲数据保护"],
                max_tokens=4000,
                temperature=0.7,
                cost_per_1k_tokens=0.008
            ),
        }

    def get_available_models(self) -> Dict[str, ModelConfig]:
        """获取所有可用模型配置"""
        return self.available_models

    def get_models_by_provider(self, provider: ModelProvider) -> Dict[str, ModelConfig]:
        """根据提供商筛选模型"""
        return {k: v for k, v in self.available_models.items() if v.provider == provider}

    def get_recommended_models_for_task(self, task_type: TaskType) -> List[ModelConfig]:
        """为特定任务类型推荐模型"""
        task_keywords = {
            TaskType.CREATIVE_WRITING: ["创意写作", "内容生成"],
            TaskType.PLOT_DEVELOPMENT: ["逻辑推理", "结构化输出", "综合分析"],
            TaskType.CHARACTER_DEVELOPMENT: ["创意写作", "对话", "快速响应"],
            TaskType.DIALOGUE: ["对话", "快速响应", "简洁回答"],
            TaskType.WORLD_BUILDING: ["长文本处理", "综合分析", "信息检索"],
            TaskType.EDITING: ["文本分析", "结构化输出", "逻辑推理"],
            TaskType.ANALYSIS: ["深度分析", "复杂推理", "综合分析"]
        }
        
        keywords = task_keywords.get(task_type, [])
        recommended = []
        
        for model_config in self.available_models.values():
            score = sum(1 for keyword in keywords if keyword in model_config.strengths)
            if score > 0:
                recommended.append((model_config, score))
        
        # 按推荐分数排序
        recommended.sort(key=lambda x: x[1], reverse=True)
        return [config for config, _ in recommended[:5]]  # 返回前5个推荐

    def set_model_for_task(self, task_type: TaskType, model_id: str):
        """为特定任务类型设置模型"""
        if model_id not in self.available_models:
            raise ValueError(f"Model {model_id} not found in available models")
        self.current_models[task_type] = model_id

    def get_current_model_for_task(self, task_type: TaskType) -> str:
        """获取当前任务类型使用的模型"""
        return self.current_models.get(task_type, "openai/gpt-4o")

    def generate_text(self, prompt: str, model: Optional[str] = None, 
                     task_type: Optional[TaskType] = None, max_tokens: Optional[int] = None,
                     temperature: Optional[float] = None, max_retries: int = 3) -> str:
        """
        Generates text using the specified model via OpenRouter.

        Args:
            prompt: The prompt to send to the LLM.
            model: The OpenRouter model identifier. If None, uses the model for task_type.
            task_type: The type of task being performed. Used to select appropriate model if model is None.
            max_tokens: The maximum number of tokens to generate.
            temperature: The temperature for generation.
            max_retries: Maximum number of retry attempts for failed API calls.

        Returns:
            The generated text as a string.
        """
        import time
        import logging
        
        logger = logging.getLogger(__name__)
        
        # 确定使用的模型
        if model is None:
            if task_type is not None:
                model = self.get_current_model_for_task(task_type)
            else:
                model = "openai/gpt-4o"  # 默认模型
        
        # 获取模型配置
        model_config = self.available_models.get(model)
        if model_config:
            if max_tokens is None:
                max_tokens = min(model_config.max_tokens, 4000)
            if temperature is None:
                temperature = model_config.temperature
        else:
            max_tokens = max_tokens or 1500
            temperature = temperature or 0.7

        logger.info(f"Sending prompt to LLM (model: {model}, task: {task_type}, max_tokens: {max_tokens})")
        logger.debug(f"Prompt preview: {prompt[:200]}...")
        
        last_error = None
        for attempt in range(max_retries):
            try:
                # 设置更长的超时时间
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You are a world-class novelist and writing assistant."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature,
                    timeout=120.0  # 增加超时时间到120秒
                )
                
                content = response.choices[0].message.content
                if content is None:
                    logger.warning(f"LLM returned empty content on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)  # 指数退避
                        continue
                    else:
                        return "Error: LLM returned empty content after all retries."
                
                logger.info(f"LLM generation successful with model {model} on attempt {attempt + 1}")
                return content.strip()
                
            except Exception as e:
                last_error = e
                logger.warning(f"LLM API call failed on attempt {attempt + 1}: {str(e)}")
                
                # 检查是否是超时错误
                if "timeout" in str(e).lower() or "timed out" in str(e).lower():
                    logger.warning(f"Request timed out on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        wait_time = 2 ** attempt
                        logger.info(f"Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                else:
                    # 对于非超时错误，也进行重试但等待时间更短
                    if attempt < max_retries - 1:
                        logger.info(f"Retrying in 1 second...")
                        time.sleep(1)
                        continue
        
        # 所有重试都失败了
        logger.error(f"All {max_retries} attempts failed. Last error: {last_error}")
        return f"Error: Could not generate text after {max_retries} attempts. Last error: {last_error}"

    def get_model_usage_stats(self) -> Dict[str, Dict]:
        """获取模型使用统计（简化版本，实际应用中可以从数据库获取）"""
        return {
            "current_models": {task.value: model_id for task, model_id in self.current_models.items()},
            "available_models_count": len(self.available_models),
            "providers": list(set(config.provider.value for config in self.available_models.values()))
        } 