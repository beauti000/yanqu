@echo off
echo ========================================
echo 启动FastAPI Web服务
echo ========================================
echo.

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 启动服务
echo 启动FastAPI服务器...
echo 访问地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
