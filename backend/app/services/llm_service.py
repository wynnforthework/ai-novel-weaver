import os
import openai
import requests
import json
import time
from dotenv import load_dotenv
from typing import Dict, List, Optional, Any
from enum import Enum
import logging

logger = logging.getLogger(__name__)

# 全局LLM服务实例
_global_llm_service = None

class LLMSettings:
    """前端LLM设置数据结构"""
    def __init__(self, settings_dict: Optional[Dict] = None):
        if settings_dict is None:
            settings_dict = {}

        self.mode = settings_dict.get('mode', 'auto')  # 'auto' or 'manual'
        self.task_specific = settings_dict.get('taskSpecific', False)
        self.default_model = settings_dict.get('defaultModel', 'gpt-4')
        self.default_url = settings_dict.get('defaultUrl', 'https://api.openai.com/v1')

        # 新增：当前选中的提供商
        self.selected_provider = settings_dict.get('selectedProvider', 'openrouter')
        self.selected_custom_provider_id = settings_dict.get('selectedCustomProviderId', None)

        # 任务特定模型
        self.task_models = settings_dict.get('taskModels', {})

        # 内置提供商
        self.providers = settings_dict.get('providers', {
            'openrouter': {
                'url': 'https://openrouter.ai/api/v1',
                'model': 'anthropic/claude-3-sonnet',
                'enabled': True,
                'apiKey': ''
            },
            'moonlight': {
                'url': 'https://api.moonlight.ai/v1',
                'model': 'moonlight/creative-writer',
                'enabled': False,
                'apiKey': ''
            },
            'moonshot': {
                'url': 'https://api.moonshot.cn/v1',
                'model': 'moonshot-v1-8k',
                'enabled': False,
                'apiKey': ''
            }
        })

        # 自定义提供商
        self.custom_providers = settings_dict.get('customProviders', [])

class ModelProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    META = "meta"
    MISTRAL = "mistral"
    COHERE = "cohere"
    THUDM = "thudm"
    MOONSHOTAI = "moonshotai"
    SWITCHPOINT = "switchpoint"
    MANCER = "mancer"
    UNDI95 = "undi95"
    GRYPHE = "gryphe"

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
                 temperature: float = 0.7, cost_per_1k_tokens: float = 0.01, 
                 context_length: int = 4096):
        self.model_id = model_id
        self.provider = provider
        self.name = name
        self.description = description
        self.strengths = strengths
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.cost_per_1k_tokens = cost_per_1k_tokens
        self.context_length = context_length

class ModelConfigManager:
    """模型配置管理器 - 处理配置的持久化"""
    
    def __init__(self):
        self.config_file = os.path.join(os.path.dirname(__file__), '..', '..', 'model_config.json')
        # 使用更通用的默认模型，避免硬编码特定提供商
        self.default_models = {
            TaskType.CREATIVE_WRITING: "moonshot-v1-8k",
            TaskType.PLOT_DEVELOPMENT: "moonshot-v1-8k",
            TaskType.CHARACTER_DEVELOPMENT: "moonshot-v1-8k",
            TaskType.DIALOGUE: "moonshot-v1-8k",
            TaskType.WORLD_BUILDING: "moonshot-v1-8k",
            TaskType.EDITING: "moonshot-v1-8k",
            TaskType.ANALYSIS: "moonshot-v1-8k"
        }
    
    def load_config(self) -> Dict[TaskType, str]:
        """从文件加载模型配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 转换字符串键为TaskType枚举
                    return {TaskType(key): value for key, value in data.items()}
            else:
                logger.info("Model config file not found, using default configuration")
                return self.default_models.copy()
        except Exception as e:
            logger.error(f"Failed to load model config: {e}")
            return self.default_models.copy()
    
    def save_config(self, config: Dict[TaskType, str]):
        """保存模型配置到文件"""
        try:
            # 转换TaskType枚举为字符串键
            data = {key.value: value for key, value in config.items()}
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Model config saved to {self.config_file}")
        except Exception as e:
            logger.error(f"Failed to save model config: {e}")

# 全局配置管理器实例
_config_manager = ModelConfigManager()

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
    
    def __init__(self, llm_settings: Optional[LLMSettings] = None):
        # Construct the path to the .env file located in the `backend` directory
        dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
        # Load environment variables from the specified .env file
        load_dotenv(dotenv_path=dotenv_path)

        # 使用前端设置或默认设置
        self.settings = llm_settings or LLMSettings()

        # 获取API密钥和URL
        self.api_key, self.base_url, self.current_model = self._get_current_provider_config()

        if not self.api_key:
            # 如果没有配置API密钥，尝试从环境变量获取
            self.api_key = self._get_api_key_from_env()
            if not self.api_key:
                logger.warning("No API key found in settings or environment variables")

        # Initialize the OpenAI client
        self.client = self._create_openai_client()

        # 初始化可用模型配置
        self.available_models = self._initialize_model_configs()

        # 从持久化配置加载当前模型设置
        self.current_models = _config_manager.load_config()

        logger.info(f"LLMService initialized with settings mode: {self.settings.mode}, base_url: {self.base_url}")
        logger.info(f"Current models: {[(task.value, model) for task, model in self.current_models.items()]}")

    def _get_current_provider_config(self) -> tuple[str, str, str]:
        """根据设置获取当前提供商的配置"""
        logger.info(f"🔍 Getting provider config:")
        logger.info(f"   Mode: {self.settings.mode}")
        logger.info(f"   Selected provider: {self.settings.selected_provider}")
        logger.info(f"   Available providers: {list(self.settings.providers.keys())}")

        # 如果是手动模式，使用默认配置
        if self.settings.mode == 'manual':
            logger.info(f"📝 Manual mode: using default config")
            logger.info(f"   URL: {self.settings.default_url}")
            logger.info(f"   Model: {self.settings.default_model}")
            return "", self.settings.default_url, self.settings.default_model

        # 自动模式：根据选中的提供商获取配置
        if self.settings.selected_provider == 'openrouter':
            config = self.settings.providers.get('openrouter', {})
            logger.info(f"🔗 Using OpenRouter config: {config}")
            api_key = config.get('apiKey', '')
            return api_key, config.get('url', ''), config.get('model', '')
        elif self.settings.selected_provider == 'moonlight':
            config = self.settings.providers.get('moonlight', {})
            logger.info(f"🌙 Using Moonlight config: {config}")
            logger.info(f"   URL: {config.get('url', 'NOT_SET')}")
            logger.info(f"   Model: {config.get('model', 'NOT_SET')}")
            logger.info(f"   Enabled: {config.get('enabled', 'NOT_SET')}")
            api_key = config.get('apiKey', '')
            logger.info(f"   API Key: {'***' if api_key else '(空)'}")
            return api_key, config.get('url', ''), config.get('model', '')
        elif self.settings.selected_provider == 'moonshot':
            config = self.settings.providers.get('moonshot', {})
            logger.info(f"🚀 Using Moonshot config: {config}")
            logger.info(f"   URL: {config.get('url', 'NOT_SET')}")
            logger.info(f"   Model: {config.get('model', 'NOT_SET')}")
            logger.info(f"   Enabled: {config.get('enabled', 'NOT_SET')}")
            api_key = config.get('apiKey', '')
            logger.info(f"   API Key: {'***' if api_key else '(空)'}")
            return api_key, config.get('url', ''), config.get('model', '')
        elif self.settings.selected_provider == 'custom' and self.settings.selected_custom_provider_id:
            # 查找选中的自定义提供商
            for provider in self.settings.custom_providers:
                if provider.get('id') == self.settings.selected_custom_provider_id:
                    logger.info(f"🔧 Using custom provider config: {provider}")
                    return provider.get('apiKey', ''), provider.get('url', ''), provider.get('model', '')

        # 默认配置
        logger.warning(f"⚠️ No matching provider found, using default config")
        logger.info(f"   URL: {self.settings.default_url}")
        logger.info(f"   Model: {self.settings.default_model}")
        return "", self.settings.default_url, self.settings.default_model

    def _get_api_key_from_env(self) -> str:
        """根据当前选择的提供商从环境变量获取API密钥"""
        provider = self.settings.selected_provider

        # 根据提供商选择对应的环境变量
        env_key_map = {
            'openrouter': 'OPENROUTER_API_KEY',
            'moonlight': 'MOONLIGHT_API_KEY',
            'moonshot': 'MOONSHOT_API_KEY',
            'custom': None  # 自定义提供商不使用环境变量
        }

        env_key = env_key_map.get(provider)
        if env_key:
            api_key = os.getenv(env_key)
            if api_key:
                logger.info(f"🔑 Found API key for {provider} in environment variable {env_key}")
                return api_key

        # 如果没有找到特定提供商的密钥，尝试通用密钥
        fallback_keys = ['OPENROUTER_API_KEY', 'MOONSHOT_API_KEY', 'OPENAI_API_KEY']
        for key in fallback_keys:
            api_key = os.getenv(key)
            if api_key:
                logger.info(f"🔑 Using fallback API key from {key} for {provider}")
                return api_key

        logger.warning(f"⚠️ No API key found for provider {provider}")
        return ""

    def _create_openai_client(self) -> openai.OpenAI:
        """创建OpenAI客户端"""
        headers = {
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "AI Novel Weaver",
        }

        return openai.OpenAI(
            base_url=self.base_url,
            api_key=self.api_key or "dummy-key",  # 如果没有API密钥，使用占位符
            default_headers=headers,
        )

    def update_settings(self, llm_settings: LLMSettings):
        """更新LLM设置"""
        self.settings = llm_settings
        self.api_key, self.base_url, self.current_model = self._get_current_provider_config()
        self.client = self._create_openai_client()
        logger.info(f"LLM settings updated: mode={self.settings.mode}, base_url={self.base_url}")

    def _get_provider_from_model_id(self, model_id: str) -> ModelProvider:
        """根据模型ID判断提供商"""
        if model_id.startswith("openai/"):
            return ModelProvider.OPENAI
        elif model_id.startswith("anthropic/"):
            return ModelProvider.ANTHROPIC
        elif model_id.startswith("google/"):
            return ModelProvider.GOOGLE
        elif model_id.startswith("meta-llama/"):
            return ModelProvider.META
        elif model_id.startswith("mistralai/"):
            return ModelProvider.MISTRAL
        elif model_id.startswith("cohere/"):
            return ModelProvider.COHERE
        elif model_id.startswith("thudm/"):
            return ModelProvider.THUDM
        elif model_id.startswith("moonshotai/"):
            return ModelProvider.MOONSHOTAI
        elif model_id.startswith("switchpoint/"):
            return ModelProvider.SWITCHPOINT
        elif model_id.startswith("mancer/"):
            return ModelProvider.MANCER
        elif model_id.startswith("undi95/"):
            return ModelProvider.UNDI95
        elif model_id.startswith("gryphe/"):
            return ModelProvider.GRYPHE
        else:
            return ModelProvider.OPENAI  # 默认为OpenAI

    def _generate_model_strengths(self, model_name: str, description: str) -> List[str]:
        """根据模型名称和描述生成模型优势"""
        strengths = []
        
        # 基于模型名称的优势
        if "claude" in model_name.lower():
            strengths.extend(["创意写作", "深度分析", "复杂推理"])
        elif "gpt" in model_name.lower():
            strengths.extend(["逻辑推理", "代码生成", "综合分析"])
        elif "gemini" in model_name.lower():
            strengths.extend(["多模态", "信息检索", "长文本处理"])
        elif "llama" in model_name.lower():
            strengths.extend(["开源", "多语言", "指令遵循"])
        elif "mistral" in model_name.lower():
            strengths.extend(["多语言", "推理", "代码生成"])
        
        # 基于描述的优势
        if description:
            desc_lower = description.lower()
            if "creative" in desc_lower or "writing" in desc_lower:
                strengths.append("创意写作")
            if "fast" in desc_lower or "speed" in desc_lower:
                strengths.append("快速响应")
            if "cost" in desc_lower or "economic" in desc_lower:
                strengths.append("成本效益")
            if "reasoning" in desc_lower or "logic" in desc_lower:
                strengths.append("逻辑推理")
            if "code" in desc_lower or "programming" in desc_lower:
                strengths.append("代码生成")
            if "long" in desc_lower and "context" in desc_lower:
                strengths.append("长文本处理")
            if "multimodal" in desc_lower:
                strengths.append("多模态")
            if "analysis" in desc_lower:
                strengths.append("深度分析")
        
        # 移除重复项并返回
        return list(set(strengths)) if strengths else ["通用任务"]

    def fetch_online_models(self) -> Dict[str, ModelConfig]:
        """从OpenRouter API获取在线模型列表"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "AI Novel Weaver"
            }
            
            response = requests.get("https://openrouter.ai/api/v1/models", headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            online_models = {}
            
            for model_data in data.get("data", []):
                model_id = model_data.get("id")
                name = model_data.get("name", model_id)
                description = model_data.get("description", "")
                context_length = model_data.get("context_length", 4096)
                
                # 获取定价信息
                pricing = model_data.get("pricing", {})
                prompt_cost = float(pricing.get("prompt", 0))
                completion_cost = float(pricing.get("completion", 0))
                # 计算平均成本每1k tokens
                avg_cost_per_1k = ((prompt_cost + completion_cost) / 2) * 1000
                
                # 判断提供商
                provider = self._get_provider_from_model_id(model_id)
                
                # 生成模型优势
                strengths = self._generate_model_strengths(name, description)
                
                # 创建模型配置
                model_config = ModelConfig(
                    model_id=model_id,
                    provider=provider,
                    name=name,
                    description=description[:200] + "..." if len(description) > 200 else description,
                    strengths=strengths,
                    max_tokens=min(context_length // 2, 4000),  # 保守估计
                    temperature=0.7,
                    cost_per_1k_tokens=avg_cost_per_1k,
                    context_length=context_length
                )
                
                online_models[model_id] = model_config
            
            logger.info(f"Successfully fetched {len(online_models)} models from OpenRouter API")
            return online_models
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch online models: {str(e)}")
            # 返回空字典，使用默认配置
            return {}
        except Exception as e:
            logger.error(f"Error processing online models: {str(e)}")
            return {}

    def refresh_available_models(self) -> bool:
        """刷新可用模型列表，优先使用在线模型"""
        try:
            # 首先尝试获取在线模型
            online_models = self.fetch_online_models()
            
            if online_models:
                # 如果成功获取在线模型，则使用在线模型
                self.available_models = online_models
                logger.info(f"Model list refreshed with {len(online_models)} online models")
                return True
            else:
                # 如果获取在线模型失败，使用默认配置
                self.available_models = self._initialize_model_configs()
                logger.warning("Failed to fetch online models, using default configuration")
                return False
                
        except Exception as e:
            logger.error(f"Error refreshing models: {str(e)}")
            return False

    def apply_model_to_all_tasks(self, model_id: str):
        """将指定模型应用到所有任务类型"""
        # 首先检查模型是否在可用模型列表中
        if model_id not in self.available_models:
            # 如果不在，尝试从在线模型中获取
            online_models = self.fetch_online_models()
            if model_id in online_models:
                # 如果在线模型中存在，将其添加到可用模型列表中
                self.available_models[model_id] = online_models[model_id]
                logger.info(f"Added online model {model_id} to available models")
            else:
                raise ValueError(f"Model {model_id} not found in available models or online models")
        
        # 将模型应用到所有任务类型
        for task_type in TaskType:
            self.current_models[task_type] = model_id
        
        # 持久化配置
        _config_manager.save_config(self.current_models)
        
        logger.info(f"Applied model {model_id} to all tasks and saved configuration")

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
            
            # Moonshot Models
            "moonshot-v1-auto": ModelConfig(
                model_id="moonshot-v1-auto",
                provider=ModelProvider.MOONSHOTAI,
                name="Moonshot v1 Auto",
                description="Moonshot的自动模型，支持长文本生成",
                strengths=["长文本", "创意写作", "多语言", "内容生成"],
                max_tokens=8000,  # 更高的token限制
                temperature=0.7,
                cost_per_1k_tokens=0.005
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
        
        # 持久化配置
        _config_manager.save_config(self.current_models)
        
        logger.info(f"Set model {model_id} for task {task_type.value} and saved configuration")

    def get_current_model_for_task(self, task_type: TaskType) -> str:
        """获取当前任务类型使用的模型"""
        # 在手动模式下，所有任务都使用当前提供商的模型
        if self.settings.mode == 'manual':
            return self.current_model or self.settings.default_model

        # 非手动模式下，使用任务特定模型或默认模型
        return self.current_models.get(task_type, self.current_model or self.settings.default_model)

    def _select_model_for_task(self, task_type: Optional[TaskType]) -> str:
        """根据前端设置选择模型"""
        # 如果是手动模式，强制使用当前提供商的模型，忽略任务特定设置
        if self.settings.mode == 'manual':
            logger.info(f"手动模式：使用当前提供商模型 {self.current_model}")
            return self.current_model or self.settings.default_model

        # 如果启用了任务特定模型（仅在非手动模式下）
        if self.settings.task_specific and task_type:
            task_key = self._task_type_to_key(task_type)
            task_model_config = self.settings.task_models.get(task_key)
            if task_model_config:
                logger.info(f"任务特定模式：为任务 {task_type} 使用模型 {task_model_config.get('model')}")
                return task_model_config.get('model', self.settings.default_model)

        # 自动模式：使用当前提供商的模型
        logger.info(f"自动模式：使用当前提供商模型 {self.current_model}")
        return self.current_model or self.settings.default_model

    def _task_type_to_key(self, task_type: TaskType) -> str:
        """将TaskType转换为前端设置中的键"""
        mapping = {
            TaskType.CREATIVE_WRITING: 'story_generation',
            TaskType.CHARACTER_DEVELOPMENT: 'character_development',
            TaskType.WORLD_BUILDING: 'world_building',
            TaskType.PLOT_DEVELOPMENT: 'story_generation',
            TaskType.DIALOGUE: 'character_development',
            TaskType.EDITING: 'story_generation',
            TaskType.ANALYSIS: 'story_generation'
        }
        return mapping.get(task_type, 'story_generation')

    def generate_text(self, prompt: str, model: Optional[str] = None, 
                     task_type: Optional[TaskType] = None, max_tokens: Optional[int] = None,
                     temperature: Optional[float] = None, max_retries: int = 3,
                     response_format: Optional[dict] = None) -> str:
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
            model = self._select_model_for_task(task_type)

        logger.info(f"Using model: {model} for task: {task_type}")
        # 获取模型配置
        model_config = self.available_models.get(model)
        if model_config:
            if max_tokens is None:
                max_tokens = min(model_config.max_tokens, 4000)
            else:
                # 确保不超过模型的最大token限制
                max_tokens = min(max_tokens, model_config.max_tokens)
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
                # 构建请求参数
                request_params = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": "You are a world-class novelist and writing assistant."},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "timeout": 120.0  # 增加超时时间到120秒
                }
                
                # 如果指定了response_format，添加到请求参数中
                if response_format:
                    request_params["response_format"] = response_format
                    logger.info(f"Using response format: {response_format}")
                
                # 设置更长的超时时间
                response = self.client.chat.completions.create(**request_params)
                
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
                
                # 检查是否是认证错误 (401) - 立即终止，不重试
                if "401" in str(e) or "incorrect_api_key" in str(e).lower() or "invalid api key" in str(e).lower() or "unauthorized" in str(e).lower():
                    logger.error(f"Authentication error: {str(e)}")
                    return f"Error: Invalid API key. Please check your API key configuration. Details: {str(e)}"

                # 检查是否是余额不足错误 (402) - 立即终止，不重试
                elif "402" in str(e) or "more credits" in str(e).lower() or "can only afford" in str(e).lower():
                    logger.error(f"Insufficient credits error: {str(e)}")
                    return f"Error: Insufficient API credits. Please add more credits to your account. Details: {str(e)}"

                # 检查是否是权限错误 (403) - 立即终止，不重试
                elif "403" in str(e) or "forbidden" in str(e).lower() or "access denied" in str(e).lower():
                    logger.error(f"Permission error: {str(e)}")
                    return f"Error: Access denied. Please check your API permissions. Details: {str(e)}"

                # 检查是否是速率限制错误 (429)
                elif "429" in str(e) or "rate" in str(e).lower() and "limit" in str(e).lower():
                    logger.warning(f"Rate limit hit on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        # 对于速率限制，使用更长的等待时间
                        wait_time = 20 + (attempt * 10)  # 20秒起步，每次增加10秒
                        logger.info(f"Rate limited, waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                    else:
                        # 如果是最后一次尝试，返回特殊错误信息
                        logger.error("Rate limit exceeded after all retries")
                        return "Error: API rate limit exceeded. Please try again later."
                
                # 检查是否是超时错误
                elif "timeout" in str(e).lower() or "timed out" in str(e).lower():
                    logger.warning(f"Request timed out on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        wait_time = 2 ** attempt
                        logger.info(f"Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                else:
                    # 对于其他错误，也进行重试但等待时间更短
                    if attempt < max_retries - 1:
                        logger.info(f"Retrying in 2 seconds...")
                        time.sleep(2)
                        continue
        
        # 所有重试都失败了
        logger.error(f"All {max_retries} attempts failed. Last error: {last_error}")
        return f"Error: Could not generate text after {max_retries} attempts. Last error: {last_error}"


def get_llm_service_with_settings() -> 'LLMService':
    """
    获取配置了最新设置的LLM服务实例
    这个函数应该被所有需要LLM服务的地方使用，以确保使用最新的前端设置
    """
    global _global_llm_service

    try:
        # 尝试导入设置获取函数
        from ..api.v1.llm_settings import get_current_llm_settings
        current_settings = get_current_llm_settings()

        # 如果没有服务实例，创建新的
        if _global_llm_service is None:
            _global_llm_service = LLMService(current_settings)
        elif current_settings is not None:
            # 如果有新设置，更新现有服务
            _global_llm_service.update_settings(current_settings)

    except ImportError:
        # 如果无法导入设置，使用默认设置
        if _global_llm_service is None:
            _global_llm_service = LLMService()

    return _global_llm_service