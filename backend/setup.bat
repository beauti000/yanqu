@echo off
chcp 65001 >nul
echo ========================================
echo 游戏策划案测试用例生成系统 - 启动脚本
echo ========================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python并添加到PATH环境变量
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv" (
    echo [1/5] 创建Python虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败
        pause
        exit /b 1
    )
) else (
    echo [1/5] 虚拟环境已存在
)

REM 激活虚拟环境
echo [2/5] 激活虚拟环境...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [错误] 虚拟环境激活失败
    pause
    exit /b 1
)

REM 安装依赖
echo [3/5] 安装依赖包...
pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

REM 创建.env文件
echo [4/5] 检查环境配置...
if not exist ".env" (
    echo [提示] 请复制.env.example为.env并配置API Key
    if not exist ".env.example" (
        echo [警告] .env.example 文件不存在
    ) else (
        copy .env.example .env
        echo 已自动创建.env文件，请编辑该文件配置API Key
    )
) else (
    echo [完成] .env 文件已存在
)

REM 检查前端目录
echo [5/5] 检查前端资源...
if not exist "..\frontend" (
    echo [警告] 前端目录不存在: ..\frontend
) else (
    echo [完成] 前端目录存在
)

echo.
echo ========================================
echo 环境配置完成!
echo ========================================
echo.
echo 正在启动服务...
echo.

REM 启动前端服务（新窗口）
echo [前端] 启动前端HTTP服务器 (端口: 3000)...
start "游戏策划案系统 - 前端服务" cmd /k "cd /d ..\frontend && py -m http.server 3000"
timeout /t 2 /nobreak >nul

REM 启动后端服务（新窗口）
echo [后端] 启动后端API服务器 (端口: 8000)...
start "游戏策划案系统 - 后端服务" cmd /k "call venv\Scripts\activate.bat && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

echo.
echo ========================================
echo 服务启动完成!
echo ========================================
echo.
echo 前端地址: http://localhost:3000
echo 后端地址: http://localhost:8000
echo API文档:  http://localhost:8000/docs
echo.
echo 提示:
echo - 两个服务已在独立窗口中运行
echo - 关闭窗口即可停止对应服务
echo - 首次使用请确保已配置.env文件中的API Key
echo.
pause
