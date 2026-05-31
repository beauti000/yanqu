@echo off
chcp 65001 >nul
echo ==========================================
echo  游戏策划案测试用例生成系统 - 前端启动脚本
echo ==========================================
echo.
echo 正在启动前端服务...
echo.
echo 前端地址: http://localhost:3000
echo 后端地址: http://localhost:8000
echo.
echo 请确保后端服务已启动!
echo.

:: 使用Python启动简单的HTTP服务器
cd /d "%~dp0"
py -m http.server 3000

pause
