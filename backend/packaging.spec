# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置文件
游戏策划案测试用例生成系统
"""

import sys
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.abspath(SPEC)) if SPEC else os.path.dirname(os.path.abspath(__file__))

block_cipher = None

# 收集所有必要的数据文件
datas = [
    # 静态文件目录
    ('static', 'static'),
    # 默认配置文件
    ('default.env', '.'),
    # Python包
    ('app', 'app'),
]

# 需要隐藏导入的模块（动态导入的模块）
hiddenimports = [
    # FastAPI 和相关
    'fastapi',
    'fastapi.middleware.cors',
    'fastapi.staticfiles',
    'fastapi.responses',
    'uvicorn',
    'uvicorn.logging',
    'uvicorn.protocols',
    'uvicorn.protocols.http',
    'uvicorn.protocols.http.auto',
    'uvicorn.protocols.websockets',
    'uvicorn.protocols.websockets.auto',
    'uvicorn.lifespan',
    'uvicorn.lifespan.on',
    
    # 数据库
    'sqlalchemy',
    'sqlalchemy.orm',
    'sqlalchemy.ext',
    'sqlalchemy.ext.automap',
    'alembic',
    'alembic.context',
    
    # 文档解析
    'docx',
    'docx.document',
    'docx.table',
    'docx.paragraph',
    'docx.shared',
    'docx.opc',
    'PyPDF2',
    'pdfplumber',
    'markdown',
    'markdown.extensions',
    
    # Excel处理
    'openpyxl',
    'openpyxl.workbook',
    'openpyxl.worksheet',
    'openpyxl.reader',
    'openpyxl.drawing',
    'openpyxl.drawing.image',
    
    # 图片处理 (Excel图片解析必需)
    'PIL',
    'PIL.Image',
    'PIL.ImageFile',
    'PIL.PngImagePlugin',
    'PIL.JpegImagePlugin',
    'PIL.GifImagePlugin',
    'PIL.BmpImagePlugin',
    'PIL.WebPImagePlugin',
    
    # LLM集成
    'openai',
    'zhipuai',
    
    # 其他依赖
    'pydantic',
    'pydantic_settings',
    'pydantic_settings.main',
    'dotenv',
    'loguru',
    'tenacity',
    'tenacity.stop',
    'tenacity.wait',
    'tenacity.retry',
    'tenacity.after',
    'tenacity.before',
    'beautifulsoup4',
    'bs4',
    'bs4.element',
    'lxml',
    
    # Python标准库（有时需要显式导入）
    'multiprocessing',
    'multiprocessing.process',
    'asyncio',
    'concurrent.futures',
    'pathlib',
    
    # 跨机器兼容性：显式包含 encodings 及关键标准库模块
    # 避免目标电脑出现 "Failed to start embedded python interpreter"
    # 注意：只保留纯 Python 模块，内置模块（如 _math, _socket 等）由 PyInstaller 自动处理
    'encodings',
    'encodings.utf_8',
    'encodings.utf_8_sig',
    'encodings.utf_16',
    'encodings.utf_16_be',
    'encodings.utf_16_le',
    'encodings.utf_32',
    'encodings.utf_32_be',
    'encodings.utf_32_le',
    'encodings.latin_1',
    'encodings.ascii',
    'encodings.cp437',
    'encodings.cp936',
    'encodings.gb2312',
    'encodings.gb18030',
    'encodings.gbk',
    'encodings.mbcs',
    'encodings.idna',
    'encodings.raw_unicode_escape',
    'encodings.unicode_escape',
    'codecs',
    'io',
    'copyreg',
    'collections.abc',
    'importlib',
    'importlib.machinery',
    'importlib.util',
    'zipimport',
    'json',
    'json.decoder',
    'json.encoder',
    'json.scanner',
    'datetime',
    'typing',
    'typing_extensions',
    'dataclasses',
    'locale',
    'socket',
    'tempfile',
    'shutil',
    'zipfile',
    'sysconfig',
    'platform',
    'subprocess',
    'ctypes',
    'ctypes.wintypes',
    'html',
    'html.parser',
    'xml',
    'xml.etree',
    'xml.etree.ElementTree',
    'xml.etree.cElementTree',
    'xml.dom',
    'xml.dom.minidom',
    'xml.parsers',
    'xml.parsers.expat',
    'xml.sax',
    'xml.sax.handler',
    'xml.sax.saxutils',
    'xml.sax.xmlreader',
]

a = Analysis(
    ['startup.py'],  # 入口文件
    pathex=[PROJECT_ROOT],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 注意: tkinter 已移除，因为打包后的 GUI 模式需要窗口关闭按钮支持
        'matplotlib',
        'numpy',
        'scipy',
        'PyQt5',
        'PyQt6',
        'PySide2',
        'PySide6',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# 打包选项
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 创建exe（PyInstaller 6.x 语法：exclude_binaries=True，二进制文件由COLLECT收集）
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='game-testcase-generator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

# 收集所有文件到目录（onedir模式）
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='game-testcase-generator',
)
