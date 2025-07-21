from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import logging
import json
import os

from app.services.llm_service import LLMSettings

logger = logging.getLogger(__name__)

router = APIRouter()

# 设置文件路径
SETTINGS_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'llm_settings.json')

# 全局LLM设置实例
_current_llm_settings: Optional[LLMSettings] = None

def _load_settings_from_file() -> Optional[Dict]:
    """从文件加载设置"""
    try:
        if os.path.exists(SETTINGS_FILE_PATH):
            with open(SETTINGS_FILE_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load settings from file: {e}")
    return None

def _save_settings_to_file(settings_dict: Dict):
    """保存设置到文件"""
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE_PATH), exist_ok=True)
        with open(SETTINGS_FILE_PATH, 'w', encoding='utf-8') as f:
            json.dump(settings_dict, f, ensure_ascii=False, indent=2)
        logger.info(f"Settings saved to file: {SETTINGS_FILE_PATH}")
    except Exception as e:
        logger.error(f"Failed to save settings to file: {e}")

# 启动时加载设置
def _initialize_settings():
    """初始化设置"""
    global _current_llm_settings
    settings_dict = _load_settings_from_file()
    if settings_dict:
        _current_llm_settings = LLMSettings(settings_dict)
        logger.info(f"Loaded settings from file: provider={_current_llm_settings.selected_provider}")
    else:
        logger.info("No saved settings found, using defaults")

# 初始化设置
_initialize_settings()

class CustomProvider(BaseModel):
    id: str
    name: str
    url: str
    model: str
    enabled: bool
    apiKey: Optional[str] = None

class LLMSettingsRequest(BaseModel):
    mode: str  # 'auto' or 'manual'
    taskSpecific: bool
    defaultModel: str
    defaultUrl: str
    selectedProvider: str  # 'openrouter', 'moonlight', 'custom', 'none'
    selectedCustomProviderId: Optional[str] = None
    taskModels: Dict[str, Dict[str, str]]
    providers: Dict[str, Dict[str, Any]]
    customProviders: List[CustomProvider]

class LLMSettingsResponse(BaseModel):
    success: bool
    message: str
    settings: Optional[Dict[str, Any]] = None

@router.post("/llm-settings", response_model=LLMSettingsResponse)
async def update_llm_settings(settings: LLMSettingsRequest):
    """更新LLM设置"""
    try:
        global _current_llm_settings

        logger.info(f"🔄 Received LLM settings update request:")
        logger.info(f"   Mode: {settings.mode}")
        logger.info(f"   Selected Provider: {settings.selectedProvider}")
        logger.info(f"   Providers: {settings.providers}")
        logger.info(f"   Custom Provider ID: {settings.selectedCustomProviderId}")

        # 转换为内部格式
        settings_dict = {
            'mode': settings.mode,
            'taskSpecific': settings.taskSpecific,
            'defaultModel': settings.defaultModel,
            'defaultUrl': settings.defaultUrl,
            'selectedProvider': settings.selectedProvider,
            'selectedCustomProviderId': settings.selectedCustomProviderId,
            'taskModels': settings.taskModels,
            'providers': settings.providers,
            'customProviders': [provider.dict() for provider in settings.customProviders]
        }
        
        # 创建LLMSettings实例
        _current_llm_settings = LLMSettings(settings_dict)

        # 保存到文件以持久化
        _save_settings_to_file(settings_dict)

        logger.info(f"LLM settings updated: mode={settings.mode}, selectedProvider={settings.selectedProvider}, defaultModel={settings.defaultModel}")
        logger.info(f"Provider settings: {settings.providers}")
        if settings.selectedCustomProviderId:
            logger.info(f"Selected custom provider ID: {settings.selectedCustomProviderId}")
        
        return LLMSettingsResponse(
            success=True,
            message="LLM设置已更新",
            settings=settings_dict
        )
        
    except Exception as e:
        logger.error(f"Failed to update LLM settings: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新LLM设置失败: {str(e)}")

@router.get("/llm-settings", response_model=Dict[str, Any])
async def get_llm_settings():
    """获取当前LLM设置"""
    try:
        global _current_llm_settings
        
        if _current_llm_settings is None:
            # 返回默认设置
            default_settings = LLMSettings()
            return {
                'mode': default_settings.mode,
                'taskSpecific': default_settings.task_specific,
                'defaultModel': default_settings.default_model,
                'defaultUrl': default_settings.default_url,
                'selectedProvider': default_settings.selected_provider,
                'selectedCustomProviderId': default_settings.selected_custom_provider_id,
                'taskModels': default_settings.task_models,
                'providers': default_settings.providers,
                'customProviders': default_settings.custom_providers
            }
        
        return {
            'mode': _current_llm_settings.mode,
            'taskSpecific': _current_llm_settings.task_specific,
            'defaultModel': _current_llm_settings.default_model,
            'defaultUrl': _current_llm_settings.default_url,
            'selectedProvider': _current_llm_settings.selected_provider,
            'selectedCustomProviderId': _current_llm_settings.selected_custom_provider_id,
            'taskModels': _current_llm_settings.task_models,
            'providers': _current_llm_settings.providers,
            'customProviders': _current_llm_settings.custom_providers
        }
        
    except Exception as e:
        logger.error(f"Failed to get LLM settings: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取LLM设置失败: {str(e)}")

@router.post("/llm-settings/test", response_model=Dict[str, Any])
async def test_llm_provider(provider_config: Dict[str, Any]):
    """测试LLM提供商连接"""
    try:
        import openai
        
        # 创建临时客户端测试连接
        client = openai.OpenAI(
            base_url=provider_config.get('url'),
            api_key=provider_config.get('apiKey', 'test-key'),
            default_headers={
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "AI Novel Weaver",
            }
        )
        
        # 发送测试请求
        response = client.chat.completions.create(
            model=provider_config.get('model', 'gpt-3.5-turbo'),
            messages=[{"role": "user", "content": "Hello, this is a test message."}],
            max_tokens=10,
            timeout=10
        )
        
        if response.choices and response.choices[0].message.content:
            return {
                "success": True,
                "message": "连接测试成功",
                "response": response.choices[0].message.content.strip()
            }
        else:
            return {
                "success": False,
                "message": "连接测试失败：无响应内容"
            }
            
    except Exception as e:
        logger.error(f"LLM provider test failed: {str(e)}")
        return {
            "success": False,
            "message": f"连接测试失败: {str(e)}"
        }

def get_current_llm_settings() -> Optional[LLMSettings]:
    """获取当前的LLM设置（供其他模块使用）"""
    return _current_llm_settings
