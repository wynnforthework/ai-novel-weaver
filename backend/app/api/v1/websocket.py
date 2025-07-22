"""
WebSocket API for real-time progress updates
"""
import json
import logging
import asyncio
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.websockets import WebSocketState

logger = logging.getLogger(__name__)

router = APIRouter()

# 存储活跃的WebSocket连接
active_connections: Dict[str, Set[WebSocket]] = {}

class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, task_id: str):
        """接受WebSocket连接"""
        await websocket.accept()
        
        if task_id not in self.active_connections:
            self.active_connections[task_id] = set()
        
        self.active_connections[task_id].add(websocket)
        logger.info(f"WebSocket连接已建立，任务ID: {task_id}")
    
    def disconnect(self, websocket: WebSocket, task_id: str):
        """断开WebSocket连接"""
        if task_id in self.active_connections:
            self.active_connections[task_id].discard(websocket)
            
            # 如果没有连接了，清理任务
            if not self.active_connections[task_id]:
                del self.active_connections[task_id]
        
        logger.info(f"WebSocket连接已断开，任务ID: {task_id}")
    
    async def send_progress(self, task_id: str, progress_data: dict):
        """向指定任务的所有连接发送进度更新"""
        if task_id not in self.active_connections:
            return
        
        # 复制连接集合，避免在迭代时修改
        connections = self.active_connections[task_id].copy()
        
        for websocket in connections:
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_text(json.dumps(progress_data))
                else:
                    # 连接已断开，从集合中移除
                    self.active_connections[task_id].discard(websocket)
            except Exception as e:
                logger.error(f"发送WebSocket消息失败: {e}")
                # 移除失败的连接
                self.active_connections[task_id].discard(websocket)
    
    def get_connection_count(self, task_id: str) -> int:
        """获取指定任务的连接数"""
        return len(self.active_connections.get(task_id, set()))

# 全局连接管理器
manager = ConnectionManager()

@router.websocket("/progress/{task_id}")
async def websocket_progress(websocket: WebSocket, task_id: str):
    """
    WebSocket端点，用于实时接收任务进度更新
    
    Args:
        websocket: WebSocket连接
        task_id: 任务ID
    """
    await manager.connect(websocket, task_id)
    
    try:
        # 发送连接确认消息
        await websocket.send_text(json.dumps({
            "type": "connection",
            "message": f"已连接到任务 {task_id} 的进度更新",
            "task_id": task_id
        }))
        
        # 保持连接活跃，等待客户端消息或断开
        while True:
            try:
                # 等待客户端消息（心跳包等）
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                
                # 处理客户端消息
                try:
                    message = json.loads(data)
                    if message.get("type") == "ping":
                        # 响应心跳包
                        await websocket.send_text(json.dumps({
                            "type": "pong",
                            "timestamp": message.get("timestamp")
                        }))
                except json.JSONDecodeError:
                    logger.warning(f"收到无效JSON消息: {data}")
                    
            except asyncio.TimeoutError:
                # 30秒没有收到消息，发送心跳检查
                try:
                    await websocket.send_text(json.dumps({
                        "type": "heartbeat",
                        "message": "连接检查"
                    }))
                except:
                    # 发送失败，连接可能已断开
                    break
                    
    except WebSocketDisconnect:
        logger.info(f"WebSocket客户端主动断开连接，任务ID: {task_id}")
    except Exception as e:
        logger.error(f"WebSocket连接异常: {e}")
    finally:
        manager.disconnect(websocket, task_id)

async def broadcast_progress(task_id: str, progress_data: dict):
    """
    广播进度更新到所有监听该任务的WebSocket连接
    
    Args:
        task_id: 任务ID
        progress_data: 进度数据
    """
    await manager.send_progress(task_id, {
        "type": "progress",
        "task_id": task_id,
        "data": progress_data
    })

def get_websocket_manager():
    """获取WebSocket管理器实例"""
    return manager
