"""
游戏策划案测试用例生成系统 - 启动脚本
用于打包后的独立运行
"""
import os
import sys
import shutil
import webbrowser
import threading
import time
import asyncio
from pathlib import Path
from dotenv import load_dotenv

# Tkinter GUI 支持（用于打包后提供窗口关闭按钮）
try:
    import tkinter as tk
    from tkinter import messagebox, ttk
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False

# 全局变量：用于跨线程访问服务器实例和主窗口
_uvicorn_server = None
_server_thread = None
_root_window = None


class DummyStream:
    """无控制台环境下的虚拟输入输出流"""
    def write(self, *args, **kwargs):
        pass
    def flush(self, *args, **kwargs):
        pass
    def isatty(self):
        return False
    def readline(self, *args, **kwargs):
        return ""


def setup_stdio_for_gui():
    """在打包后的无控制台环境中设置安全的标准输入输出"""
    if getattr(sys, 'frozen', False):
        if sys.stdout is None:
            dummy = DummyStream()
            sys.stdout = dummy
            sys.stderr = dummy
            sys.stdin = dummy


def get_app_path():
    """获取应用程序路径（兼容打包后的exe和开发环境）"""
    if getattr(sys, 'frozen', False):
        # 打包后的exe环境
        return Path(sys._MEIPASS)
    else:
        # 开发环境
        return Path(__file__).parent


def get_data_path():
    """获取数据存储路径（用户数据目录）"""
    # 在exe所在目录创建data文件夹存储用户数据
    if getattr(sys, 'frozen', False):
        app_dir = Path(sys.executable).parent
    else:
        app_dir = Path(__file__).parent
    return app_dir / "data"


def setup_environment():
    """设置环境变量和目录"""
    app_path = get_app_path()
    data_path = get_data_path()
    
    # 创建数据目录
    data_path.mkdir(exist_ok=True)
    (data_path / "uploads").mkdir(exist_ok=True)
    
    # 复制.env文件到数据目录（如果不存在）
    env_file = data_path / ".env"
    default_env = app_path / "default.env"
    
    if not env_file.exists() and default_env.exists():
        shutil.copy(default_env, env_file)
    
    # 加载环境变量
    if env_file.exists():
        load_dotenv(env_file)
        # 设置UPLOAD_DIR和DATABASE_URL指向数据目录
        os.environ["UPLOAD_DIR"] = str(data_path / "uploads")
        os.environ["DATABASE_URL"] = f"sqlite:///{data_path}/testcase_generator.db"
    
    return data_path


def check_first_run(data_path: Path):
    """检查是否首次运行，提示用户配置API密钥"""
    env_file = data_path / ".env"
    
    if not env_file.exists():
        return False
    
    # 读取.env文件检查是否配置了API密钥
    with open(env_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否有示例密钥
    if "your_zhipu_api_key_here" in content or "sk-example-" in content:
        return True
    return False


def print_banner():
    """打印启动横幅"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║       游戏策划案测试用例生成系统                               ║
║       Game Design Test Case Generator                         ║
║                                                               ║
║       版本: 1.0.0                                             ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def open_browser():
    """延迟打开浏览器"""
    time.sleep(2)  # 等待服务器启动
    url = "http://localhost:8000"
    try:
        webbrowser.open(url)
        print(f"[INFO] 已自动打开浏览器: {url}")
    except Exception as e:
        print(f"[WARN] 无法自动打开浏览器: {e}")
        print(f"[INFO] 请手动打开浏览器访问: {url}")


class ServerThread(threading.Thread):
    """在独立线程中运行 Uvicorn 服务器，支持外部优雅停止"""

    def __init__(self):
        super().__init__(name="UvicornServer", daemon=False)
        self._loop = None

    def run(self):
        """线程入口：创建事件循环并启动服务器"""
        import uvicorn
        from app.main import app
        global _uvicorn_server

        try:
            config = uvicorn.Config(
                app,
                host="127.0.0.1",
                port=8000,
                log_level="info",
                log_config=None,
            )
            _uvicorn_server = uvicorn.Server(config)
            asyncio.run(_uvicorn_server.serve())
        except Exception:
            # 将异常写入日志文件，便于在无控制台环境中调试
            import traceback
            log_path = get_data_path() / "startup_error.log"
            with open(log_path, "w", encoding="utf-8") as f:
                f.write("ServerThread run() exception:\n")
                traceback.print_exc(file=f)
            raise

    def stop(self, timeout: float = 3.0):
        """请求服务器停止，并等待其退出"""
        global _uvicorn_server
        if _uvicorn_server is not None:
            _uvicorn_server.should_exit = True
        self.join(timeout=timeout)


def create_main_window(data_path: Path, first_run: bool = False):
    """创建 Tkinter 主窗口，提供服务状态显示和关闭入口"""
    global _root_window

    if not TKINTER_AVAILABLE:
        return None

    root = tk.Tk()
    _root_window = root
    root.title("游戏策划案测试用例生成系统")
    root.geometry("440x280")
    root.resizable(False, False)

    # 尝试设置窗口图标（打包后可能不存在，忽略错误）
    try:
        root.iconbitmap(default="")
    except Exception:
        pass

    # 顶部标题
    title_lbl = tk.Label(
        root,
        text="游戏策划案测试用例生成系统",
        font=("Microsoft YaHei", 14, "bold"),
    )
    title_lbl.pack(pady=(18, 8))

    # 状态指示
    status_lbl = tk.Label(
        root,
        text="● 服务运行中",
        fg="#2e7d32",
        font=("Microsoft YaHei", 11),
    )
    status_lbl.pack(pady=4)

    # 访问地址
    url_lbl = tk.Label(
        root,
        text="http://localhost:8000",
        fg="#1565c0",
        font=("Microsoft YaHei", 10, "underline"),
        cursor="hand2",
    )
    url_lbl.pack(pady=4)
    url_lbl.bind("<Button-1>", lambda e: webbrowser.open("http://localhost:8000"))

    # 按钮区域
    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=16)

    open_btn = tk.Button(
        btn_frame,
        text="打开浏览器",
        width=14,
        command=lambda: webbrowser.open("http://localhost:8000"),
    )
    open_btn.pack(side=tk.LEFT, padx=10)

    exit_btn = tk.Button(
        btn_frame,
        text="退出系统",
        width=14,
        command=lambda: on_closing(root),
    )
    exit_btn.pack(side=tk.LEFT, padx=10)

    # 底部提示
    tip_lbl = tk.Label(
        root,
        text="提示: 点击右上角 X 或“退出系统”按钮可关闭服务",
        fg="#757575",
        font=("Microsoft YaHei", 9),
    )
    tip_lbl.pack(pady=(10, 0))

    # 绑定窗口关闭事件
    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(root))

    # 首次运行提示（延迟弹出，确保窗口已显示）
    if first_run:
        root.after(
            500,
            lambda: messagebox.showwarning(
                "首次运行提示",
                "检测到尚未配置 AI 模型 API 密钥。\n\n"
                f"请编辑配置文件:\n{data_path / '.env'}\n\n"
                "配置完成后刷新页面即可使用。",
            ),
        )

    return root


def on_closing(root: tk.Tk):
    """处理窗口关闭事件：确认后优雅停止服务"""
    if messagebox.askokcancel(
        "确认退出",
        "确定要退出游戏策划案测试用例生成系统吗？\n"
        "退出后浏览器页面将无法访问。",
    ):
        shutdown_app(root)


def shutdown_app(root: tk.Tk = None):
    """优雅关闭应用：停止服务器、销毁窗口、退出进程"""
    global _server_thread, _root_window

    if root is not None:
        try:
            root.destroy()
        except Exception:
            pass
    _root_window = None

    # 尝试优雅停止 uvicorn 服务器
    if _server_thread is not None and _server_thread.is_alive():
        _server_thread.stop(timeout=3.0)

    # 强制退出进程（确保所有线程/子进程彻底终止）
    os._exit(0)


def main():
    """主函数"""
    global _server_thread

    # 必须在任何 print 之前调用，确保无控制台环境不会崩溃
    setup_stdio_for_gui()
    print_banner()

    # 设置环境
    data_path = setup_environment()
    print(f"[INFO] 数据目录: {data_path}")

    # 检查首次运行
    first_run = check_first_run(data_path)
    if first_run:
        print("\n" + "!" * 60)
        print("[IMPORTANT] 首次运行提示:")
        print("  请编辑配置文件配置您的AI模型API密钥")
        print(f"  配置文件位置: {data_path / '.env'}")
        print("  支持的AI模型: 智谱AI (GLM), OpenAI (GPT), 通义千问等")
        print("!" * 60 + "\n")

    # 启动服务器线程（非守护线程，确保主线程退出前有机会优雅关闭）
    print("[INFO] 正在启动服务器...")
    _server_thread = ServerThread()
    _server_thread.start()

    # 等待服务器完成启动（uvicorn 启动非常快，1秒足够）
    time.sleep(1)

    # 在后台启动浏览器
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()

    # 如果有 Tkinter，创建可视化窗口；否则回退到旧行为（仅开发环境）
    if TKINTER_AVAILABLE and getattr(sys, 'frozen', False):
        root = create_main_window(data_path, first_run=first_run)
        if root is not None:
            print("[INFO] GUI 窗口已创建，可通过窗口关闭按钮退出程序")
            try:
                root.mainloop()
            except Exception as e:
                print(f"[ERROR] GUI 主循环异常: {e}")
            finally:
                shutdown_app()
        else:
            # 理论上不会发生，但作为兜底
            _server_thread.join()
    else:
        # 开发环境或无 GUI 支持时，直接阻塞等待服务器
        print("[INFO] 服务地址: http://localhost:8000")
        print("[INFO] API文档: http://localhost:8000/docs")
        print("[INFO] 按 Ctrl+C 停止服务器")
        print("-" * 60)
        try:
            _server_thread.join()
        except KeyboardInterrupt:
            print("\n[INFO] 服务器已停止")
            _server_thread.stop(timeout=3.0)
        except Exception as e:
            print(f"[ERROR] 服务器启动失败: {e}")
            try:
                input("\n按回车键退出...")
            except (RuntimeError, EOFError):
                pass


if __name__ == "__main__":
    main()
