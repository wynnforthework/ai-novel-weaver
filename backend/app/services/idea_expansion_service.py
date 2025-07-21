"""
创意扩展服务
"""

import json
import logging
from typing import Dict, Any, Optional, List
from .llm_service import LLMService

logger = logging.getLogger(__name__)

class IdeaExpansionService:
    """创意扩展服务"""
    
    def __init__(self):
        from .llm_service import get_llm_service_with_settings
        self.llm_service = get_llm_service_with_settings()
    
    async def expand_idea(
        self, 
        idea: str, 
        genre: Optional[str] = None, 
        style: Optional[str] = None,
        novel_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        扩展创意想法为完整的故事框架
        
        Args:
            idea: 原始创意想法
            genre: 小说类型
            style: 写作风格
            novel_id: 小说ID（可选，用于上下文）
            
        Returns:
            扩展后的故事框架
        """
        try:
            # 构建提示词
            prompt = self._build_expansion_prompt(idea, genre, style)
            
            # 调用LLM
            response = await self.llm_service.generate_text(
                prompt=prompt,
                max_tokens=2000,
                temperature=0.8
            )
            
            # 解析响应
            expanded_content = self._parse_expansion_response(response)
            
            return {
                "success": True,
                "original_idea": idea,
                "genre": genre,
                "style": style,
                "expanded_content": expanded_content
            }
            
        except Exception as e:
            logger.error(f"创意扩展失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "original_idea": idea
            }
    
    def _build_expansion_prompt(self, idea: str, genre: Optional[str], style: Optional[str]) -> str:
        """构建创意扩展的提示词"""
        
        genre_info = {
            'xuanhuan': '玄幻小说，包含修仙、异界、魔法等元素',
            'dushi': '都市小说，现代都市背景，商战、情感等题材',
            'lishi': '历史小说，古代背景，历史人物和事件',
            'kehuan': '科幻小说，未来科技、星际探索等',
            'junshi': '军事小说，战争、军旅、谍战等',
            'youxi': '游戏小说，网游、电竞、虚拟现实等'
        }
        
        style_info = {
            'shuangwen': '爽文风格，快节奏，强代入感，主角快速成长',
            'zhengju': '正剧风格，严肃深度，现实主义，注重人物刻画',
            'qingxin': '清新风格，温馨治愈，日常生活，情感细腻',
            'xuanyi': '悬疑风格，推理解谜，烧脑情节，层层揭秘'
        }
        
        prompt = f"""作为一名专业的网络小说策划师，请将以下创意想法扩展为完整的小说框架。

原始创意：{idea}

"""
        
        if genre and genre in genre_info:
            prompt += f"小说类型：{genre_info[genre]}\n"
        
        if style and style in style_info:
            prompt += f"写作风格：{style_info[style]}\n"
        
        prompt += """
请按照以下结构扩展这个创意，返回JSON格式：

{
    "title": "建议的小说标题",
    "summary": "200字左右的故事简介",
    "conflict": "核心冲突描述",
    "worldSetting": "世界观和背景设定",
    "characters": [
        {
            "name": "角色姓名",
            "role": "主角/配角/反派",
            "description": "角色描述"
        }
    ],
    "plotPoints": [
        "主要情节点1",
        "主要情节点2",
        "主要情节点3",
        "主要情节点4",
        "主要情节点5"
    ],
    "themes": ["主题1", "主题2"],
    "hooks": "吸引读者的亮点"
}

要求：
1. 标题要有吸引力，符合网文特点
2. 简介要突出核心卖点和冲突
3. 角色要有鲜明特点，至少包含主角和主要配角
4. 情节点要有逻辑性，体现起承转合
5. 世界观要完整可信
6. 考虑目标读者群体的喜好

请直接返回JSON，不要添加其他说明文字。
"""
        
        return prompt
    
    def _parse_expansion_response(self, response: str) -> Dict[str, Any]:
        """解析LLM响应"""
        try:
            # 尝试直接解析JSON
            return json.loads(response.strip())
        except json.JSONDecodeError:
            # 如果直接解析失败，尝试提取JSON部分
            try:
                # 查找JSON开始和结束位置
                start = response.find('{')
                end = response.rfind('}') + 1
                if start != -1 and end > start:
                    json_str = response[start:end]
                    return json.loads(json_str)
            except:
                pass
            
            # 如果都失败了，返回默认结构
            logger.warning(f"无法解析LLM响应为JSON: {response}")
            return {
                "title": "待完善",
                "summary": "基于您的创意，我们可以进一步开发这个故事...",
                "conflict": "待定义",
                "worldSetting": "待构建",
                "characters": [
                    {
                        "name": "主角",
                        "role": "主角",
                        "description": "待设计"
                    }
                ],
                "plotPoints": [
                    "故事开端",
                    "冲突引入", 
                    "情节发展",
                    "高潮部分",
                    "结局收尾"
                ],
                "themes": ["成长", "冒险"],
                "hooks": "独特的创意设定"
            }

    async def get_idea_templates(self) -> List[Dict[str, Any]]:
        """获取创意模板"""
        return [
            {
                "id": "chuanyue_chongsheng",
                "name": "穿越重生",
                "description": "现代人穿越到古代/异界",
                "template": "一个{职业}意外{穿越方式}到{目标世界}，发现自己{特殊身份}，必须{主要目标}。",
                "variables": {
                    "职业": ["程序员", "医生", "学生", "军人", "商人"],
                    "穿越方式": ["车祸后", "睡觉时", "游戏中", "实验事故"],
                    "目标世界": ["修仙世界", "古代王朝", "异世大陆", "未来世界"],
                    "特殊身份": ["拥有系统", "记忆觉醒", "天赋异禀", "身份特殊"],
                    "主要目标": ["修炼成仙", "统一天下", "拯救世界", "回到现代"]
                }
            },
            {
                "id": "xitong_liu",
                "name": "系统流",
                "description": "获得神秘系统辅助成长",
                "template": "主角获得{系统类型}，可以{系统功能}，从{起点}开始，目标是{终极目标}。",
                "variables": {
                    "系统类型": ["修炼系统", "商业系统", "游戏系统", "科技系统"],
                    "系统功能": ["快速升级", "兑换物品", "预知未来", "复制能力"],
                    "起点": ["普通学生", "废材少年", "小职员", "农村青年"],
                    "终极目标": ["成为强者", "商业帝国", "科技巨头", "拯救世界"]
                }
            },
            {
                "id": "dushi_xiuxian",
                "name": "都市修仙",
                "description": "现代都市中的修仙者",
                "template": "在现代都市中，主角发现{修仙契机}，开始{修炼之路}，面对{现代挑战}。",
                "variables": {
                    "修仙契机": ["古籍传承", "意外觉醒", "高人指点", "奇遇获得"],
                    "修炼之路": ["古武修炼", "法术修行", "炼丹制器", "阵法研究"],
                    "现代挑战": ["商业竞争", "都市生活", "情感纠葛", "隐秘势力"]
                }
            }
        ]
