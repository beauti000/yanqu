@echo off
echo ========================================
echo 启动Celery Worker
echo ========================================
echo.

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 检查Redis是否运行
echo 提示: 请确保Redis服务正在运行
echo.

REM 启动Celery Worker
echo 启动Celery Worker...
celery -A app.core.celery_app worker --loglevel=info --pool=solo

pause
