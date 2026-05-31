@echo off
chcp 65001 >nul
echo ============================================================
echo    游戏策划案测试用例生成系统 - 打包工具
echo ============================================================
echo.

cd /d "%~dp0"

REM 检测venv路径
if exist "venv\Scripts\python.exe" (
    set PYTHON=venv\Scripts\python.exe
    set VENV_PIP=venv\Scripts\pip.exe
    set VENV_PYINSTALLER=venv\Scripts\python.exe -m PyInstaller
) else (
    set PYTHON=python
    set VENV_PIP=pip
    set VENV_PYINSTALLER=pyinstaller
)

REM 检查Python是否安装
%PYTHON% --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] 检查PyInstaller依赖...
echo.

REM 安装PyInstaller
echo 正在安装 PyInstaller...
%VENV_PIP% install pyinstaller --default-timeout=300
if errorlevel 1 (
    echo [错误] PyInstaller安装失败！
    pause
    exit /b 1
)

echo [2/4] 开始打包...
echo.

REM 执行PyInstaller打包
%VENV_PYINSTALLER% packaging.spec --clean

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [3/4] 打包完成！
echo.

REM 复制配置文件到dist目录
if exist "default.env" (
    copy "default.env" "dist\game-testcase-generator\" /Y >nul
)

echo ============================================================
echo    打包成功！
echo ============================================================
echo.
echo 可执行文件位置:
echo   %~dp0dist\game-testcase-generator\game-testcase-generator.exe
echo.
echo 运行说明:
echo   1. 双击 exe 文件启动程序
echo   2. 程序会自动打开浏览器
echo   3. 首次运行请编辑 data\.env 配置AI模型API密钥
echo.
echo   数据目录: %~dp0dist\game-testcase-generator\data\
echo.
echo ============================================================

REM 打开dist文件夹
explorer "%~dp0dist\game-testcase-generator\"

pause
