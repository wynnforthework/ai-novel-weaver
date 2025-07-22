"""
错误报告API
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import logging
from datetime import datetime

router = APIRouter()
logger = logging.getLogger(__name__)

class ErrorReport(BaseModel):
    message: str
    stack: Optional[str] = None
    componentStack: Optional[str] = None
    timestamp: str
    userAgent: Optional[str] = None
    url: Optional[str] = None
    userId: Optional[str] = None
    sessionId: Optional[str] = None

@router.post("/error-report")
async def report_error(error_report: ErrorReport):
    """
    接收前端错误报告
    """
    try:
        # 记录错误到日志
        logger.error(
            f"Frontend Error Report: {error_report.message}",
            extra={
                "error_details": {
                    "message": error_report.message,
                    "stack": error_report.stack,
                    "componentStack": error_report.componentStack,
                    "timestamp": error_report.timestamp,
                    "userAgent": error_report.userAgent,
                    "url": error_report.url,
                    "userId": error_report.userId,
                    "sessionId": error_report.sessionId
                }
            }
        )
        
        # 这里可以添加更多的错误处理逻辑，比如：
        # - 发送到错误监控服务（如Sentry）
        # - 保存到数据库
        # - 发送邮件通知
        # - 触发自动修复流程
        
        return {
            "status": "success",
            "message": "Error report received",
            "reportId": f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        }
        
    except Exception as e:
        logger.error(f"Failed to process error report: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process error report"
        )

@router.get("/error-report/health")
async def error_report_health():
    """
    错误报告服务健康检查
    """
    return {"status": "healthy", "service": "error-report"}
