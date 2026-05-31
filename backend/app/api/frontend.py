"""
前端静态文件服务模块
提供前端单页应用的路由服务
"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse
from pathlib import Path


def setup_frontend_routes(app: FastAPI, static_dir: str = None):
    """
    设置前端路由，将所有非API请求重定向到index.html（支持SPA）
    
    Args:
        app: FastAPI应用实例
        static_dir: 静态文件目录路径，默认使用相对于当前文件的位置
    """
    if static_dir is None:
        # 获取当前文件所在目录，然后定位到static目录
        current_dir = Path(__file__).parent.parent.parent
        static_dir = current_dir / "static"
    else:
        static_dir = Path(static_dir)
    
    # 确保静态目录存在
    if not static_dir.exists():
        raise FileNotFoundError(f"Static directory not found: {static_dir}")
    
    # 挂载静态文件目录
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    
    @app.get("/")
    async def serve_index():
        """服务前端入口页面"""
        index_path = static_dir / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return {"error": "index.html not found"}
    
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """
        支持SPA路由，所有路径都返回index.html
        这样React Router等前端路由库才能正常工作
        """
        # 排除API路径
        if full_path.startswith("api/"):
            return {"error": "API endpoint not found", "path": full_path}, 404
        
        # 排除其他后端路由
        if full_path.startswith("docs") or full_path.startswith("redoc") or full_path.startswith("openapi"):
            return {"error": "Endpoint not found", "path": full_path}, 404
        
        # 首先检查是否是静态文件请求
        static_file = static_dir / full_path
        if static_file.exists() and static_file.is_file():
            return FileResponse(str(static_file))
        
        # 其他路径返回index.html
        index_path = static_dir / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return {"error": "index.html not found"}
    
    return app
