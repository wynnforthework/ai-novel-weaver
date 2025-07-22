"""
统一的世界数据服务
负责管理和同步所有世界相关数据
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
import logging
import json

from ..models.novel import Novel
from ..models.location import Location, LocationConnection
from ..models.world_state import WorldState

logger = logging.getLogger(__name__)

class WorldDataService:
    """统一的世界数据服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_world_data(self, novel_id: int, include_paths: bool = True, include_regions: bool = True) -> Dict[str, Any]:
        """
        获取统一的世界数据
        优先级: 记忆管理数据 > novel.config > 数据库 > 错误提示
        """
        try:
            # 1. 最优先从记忆管理中获取数据（真实的书中数据）
            memory_data = self._get_data_from_memory(novel_id)
            if memory_data['locations']:
                logger.info(f"Using world data from memory management for novel {novel_id}")
                return memory_data

            # 2. 从novel.config获取初始配置数据
            config_data = self._get_data_from_config(novel_id)
            if config_data['locations']:
                logger.info(f"Using world data from novel config for novel {novel_id}")
                return config_data

            # 3. 从数据库获取数据（可能是过时的）
            db_data = self._get_data_from_database(novel_id, include_paths, include_regions)
            if db_data['locations']:
                logger.warning(f"Using potentially outdated database data for novel {novel_id}")
                return db_data

            # 4. 没有任何数据，返回错误信息而不是假数据
            logger.error(f"No world data found for novel {novel_id}. This indicates a data generation problem.")
            return {
                'locations': [],
                'paths': [],
                'regions': [],
                'world_properties': {},
                'error': 'NO_DATA_FOUND',
                'message': '没有找到世界数据。这可能表示：1) 小说配置中world_map为空；2) 记忆管理代理没有正确更新数据；3) 章节生成过程中记忆更新失败。'
            }

        except Exception as e:
            logger.error(f"Error getting world data for novel {novel_id}: {e}")
            return {
                'locations': [],
                'paths': [],
                'regions': [],
                'world_properties': {},
                'error': 'SYSTEM_ERROR',
                'message': f'系统错误: {e}'
            }

    def _get_data_from_memory(self, novel_id: int) -> Dict[str, Any]:
        """从记忆管理中获取世界数据（最新的书中数据）"""
        try:
            from ..models.world_state import WorldState

            # 获取最新的世界状态
            latest_world_state = self.db.query(WorldState).filter(
                WorldState.novel_id == novel_id
            ).order_by(WorldState.id.desc()).first()

            if not latest_world_state or not latest_world_state.data:
                return {'locations': [], 'paths': [], 'regions': [], 'world_properties': {}}

            world_data = latest_world_state.data
            locations = []

            # 从世界状态数据中提取位置信息
            if isinstance(world_data, dict):
                # 检查locations字段
                if 'locations' in world_data:
                    locations_data = world_data['locations']
                    if isinstance(locations_data, dict):
                        for loc_id, loc_info in locations_data.items():
                            if isinstance(loc_info, dict):
                                locations.append({
                                    'id': loc_id,
                                    'name': loc_info.get('name', loc_id),
                                    'description': loc_info.get('description', ''),
                                    'x': loc_info.get('x', 0.5),
                                    'y': loc_info.get('y', 0.5),
                                    'region': loc_info.get('region', '未知区域'),
                                    'importance': loc_info.get('importance', 5),
                                    'source': 'memory_management'
                                })

                # 检查world_map字段（可能在不同层级）
                world_map = world_data.get('world_map', [])
                if isinstance(world_map, list) and world_map:
                    for i, location_name in enumerate(world_map):
                        if isinstance(location_name, str) and location_name.strip():
                            # 避免重复添加
                            if not any(loc['name'] == location_name for loc in locations):
                                locations.append({
                                    'id': f'memory_map_{i+1}',
                                    'name': location_name.strip(),
                                    'description': f"来自记忆管理的地点: {location_name}",
                                    'x': 0.2 + (i % 3) * 0.3,
                                    'y': 0.3 + (i // 3) * 0.4,
                                    'region': world_data.get('setting', '未知区域'),
                                    'importance': 8,
                                    'source': 'memory_world_map'
                                })

                # 世界属性
                world_properties = {
                    'name': world_data.get('name', latest_world_state.name),
                    'description': world_data.get('description', latest_world_state.description),
                    'last_updated': latest_world_state.created_at.isoformat() if latest_world_state.created_at else None,
                    'source': 'memory_management'
                }

                return {
                    'locations': locations,
                    'paths': [],  # 记忆管理中暂时没有路径数据
                    'regions': [],  # 记忆管理中暂时没有区域数据
                    'world_properties': world_properties
                }

            return {'locations': [], 'paths': [], 'regions': [], 'world_properties': {}}

        except Exception as e:
            logger.warning(f"Failed to get data from memory management: {e}")
            return {'locations': [], 'paths': [], 'regions': [], 'world_properties': {}}

    def _get_data_from_config(self, novel_id: int) -> Dict[str, Any]:
        """从novel.config获取世界数据"""
        try:
            novel = self.db.query(Novel).filter(Novel.id == novel_id).first()
            if not novel or not novel.config:
                return {'locations': [], 'paths': [], 'regions': [], 'world_properties': {}}
            
            novel_config = novel.config.get('novel_config', {})
            world_building = novel_config.get('world_building', {})
            
            locations = []
            regions = []
            
            # 从world_map字段提取位置（如果有）
            world_map = world_building.get('world_map', [])
            if isinstance(world_map, list) and world_map:
                for i, location_name in enumerate(world_map):
                    if isinstance(location_name, str) and location_name.strip():
                        locations.append({
                            'id': f'config_{i+1}',
                            'name': location_name.strip(),
                            'description': f"来自小说配置: {location_name}",
                            'x': 0.2 + (i % 3) * 0.3,
                            'y': 0.3 + (i // 3) * 0.4,
                            'region': world_building.get('setting', '未知区域'),
                            'importance': 7,
                            'source': 'config_world_map'
                        })
            
            # 从location字段提取主要地点
            main_location = world_building.get('location', '')
            if main_location and not any(loc['name'] == main_location for loc in locations):
                locations.append({
                    'id': f'config_main',
                    'name': main_location,
                    'description': f"主要地点: {main_location}",
                    'x': 0.5,
                    'y': 0.5,
                    'region': world_building.get('setting', '未知区域'),
                    'importance': 10,
                    'source': 'config_location'
                })
            
            # 智能解析location字段中的多个地点
            if main_location and ('、' in main_location or '，' in main_location or ',' in main_location):
                # 分割多个地点
                separators = ['、', '，', ',', '；', ';']
                location_names = [main_location]
                for sep in separators:
                    new_names = []
                    for name in location_names:
                        new_names.extend([n.strip() for n in name.split(sep) if n.strip()])
                    location_names = new_names
                
                # 为每个地点创建位置
                for i, loc_name in enumerate(location_names):
                    if loc_name and not any(loc['name'] == loc_name for loc in locations):
                        locations.append({
                            'id': f'config_parsed_{i+1}',
                            'name': loc_name,
                            'description': f"解析的地点: {loc_name}",
                            'x': 0.3 + (i % 2) * 0.4,
                            'y': 0.4 + (i // 2) * 0.3,
                            'region': world_building.get('setting', '未知区域'),
                            'importance': 8,
                            'source': 'config_parsed'
                        })
            
            # 创建区域信息
            setting = world_building.get('setting', '')
            if setting:
                regions.append({
                    'id': 'main_region',
                    'name': '主要区域',
                    'description': setting,
                    'locations': [loc['id'] for loc in locations]
                })
            
            # 世界属性
            world_properties = {
                'name': novel_config.get('basic_settings', {}).get('title', novel.title),
                'description': setting,
                'time_period': world_building.get('time_period', ''),
                'era_setting': world_building.get('era_setting', ''),
                'social_structure': world_building.get('social_structure', ''),
                'special_rules': world_building.get('special_rules', [])
            }
            
            return {
                'locations': locations,
                'paths': [],  # 配置中通常没有路径信息
                'regions': regions,
                'world_properties': world_properties
            }
            
        except Exception as e:
            logger.warning(f"Failed to get data from config: {e}")
            return {'locations': [], 'paths': [], 'regions': [], 'world_properties': {}}
    
    def _get_data_from_database(self, novel_id: int, include_paths: bool, include_regions: bool) -> Dict[str, Any]:
        """从数据库获取世界数据"""
        try:
            # 获取位置数据
            locations = self.db.query(Location).filter(Location.novel_id == novel_id).all()
            locations_data = []
            for location in locations:
                locations_data.append({
                    'id': location.id,
                    'name': location.name,
                    'description': location.description,
                    'x': location.x,
                    'y': location.y,
                    'region': location.region,
                    'importance': location.importance,
                    'source': 'database'
                })
            
            # 获取路径数据
            paths_data = []
            if include_paths:
                connections = self.db.query(LocationConnection).filter(LocationConnection.novel_id == novel_id).all()
                for conn in connections:
                    paths_data.append({
                        'id': conn.id,
                        'source_id': conn.source_id,
                        'target_id': conn.target_id,
                        'type': conn.type,
                        'description': conn.description
                    })
            
            # 获取世界状态
            world_states = self.db.query(WorldState).filter(WorldState.novel_id == novel_id).all()
            world_properties = {}
            if world_states:
                latest_state = sorted(world_states, key=lambda x: x.id, reverse=True)[0]
                if latest_state.data:
                    world_properties = latest_state.data
            
            return {
                'locations': locations_data,
                'paths': paths_data,
                'regions': [],  # 数据库中暂时没有区域数据
                'world_properties': world_properties
            }
            
        except Exception as e:
            logger.warning(f"Failed to get data from database: {e}")
            return {'locations': [], 'paths': [], 'regions': [], 'world_properties': {}}
    
    def _get_default_data(self, novel_id: int) -> Dict[str, Any]:
        """获取默认世界数据"""
        default_locations = [
            {
                'id': 'default_1',
                'name': '主城',
                'description': '故事的主要发生地',
                'x': 0.5,
                'y': 0.5,
                'region': '中央区域',
                'importance': 10,
                'source': 'default'
            },
            {
                'id': 'default_2',
                'name': '森林',
                'description': '神秘的森林区域',
                'x': 0.3,
                'y': 0.7,
                'region': '自然区域',
                'importance': 7,
                'source': 'default'
            },
            {
                'id': 'default_3',
                'name': '山脉',
                'description': '高耸的山脉',
                'x': 0.7,
                'y': 0.3,
                'region': '山地区域',
                'importance': 6,
                'source': 'default'
            }
        ]
        
        return {
            'locations': default_locations,
            'paths': [],
            'regions': [
                {
                    'id': 'default_region',
                    'name': '默认世界',
                    'description': '默认的世界设定',
                    'locations': ['default_1', 'default_2', 'default_3']
                }
            ],
            'world_properties': {
                'name': '默认世界',
                'description': '默认的世界设定',
                'time_period': '未知时代',
                'era_setting': '默认设定',
                'social_structure': '默认社会结构',
                'special_rules': []
            }
        }
    
    def sync_config_to_database(self, novel_id: int) -> bool:
        """将novel.config的数据同步到数据库"""
        try:
            config_data = self._get_data_from_config(novel_id)
            if not config_data['locations']:
                return False
            
            # 删除现有的位置数据
            self.db.query(Location).filter(Location.novel_id == novel_id).delete()
            
            # 创建新的位置数据
            for loc_data in config_data['locations']:
                location = Location(
                    novel_id=novel_id,
                    name=loc_data['name'],
                    description=loc_data['description'],
                    x=loc_data['x'],
                    y=loc_data['y'],
                    region=loc_data['region'],
                    importance=loc_data['importance']
                )
                self.db.add(location)
            
            # 创建或更新世界状态
            world_state = WorldState(
                novel_id=novel_id,
                name=config_data['world_properties']['name'],
                description=config_data['world_properties']['description'],
                data=config_data['world_properties']
            )
            self.db.add(world_state)
            
            self.db.commit()
            logger.info(f"Successfully synced config data to database for novel {novel_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to sync config to database: {e}")
            self.db.rollback()
            return False
