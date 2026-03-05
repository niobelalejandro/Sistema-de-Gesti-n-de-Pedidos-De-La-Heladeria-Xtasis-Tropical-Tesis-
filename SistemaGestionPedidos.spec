# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('img', 'img'), ('data', 'data'), ('ventanas', 'ventanas'), ('logicas', 'logicas'), ('utils', 'utils')]
binaries = []
hiddenimports = ['tkcalendar', 'tkcalendar.dateentry', 'PIL', 'PIL._tkinter_finder', 'PIL.Image', 'PIL.ImageTk', 'pandas', 'pandas._libs.tslibs.timedeltas', 'pandas._libs.tslibs.nattype', 'openpyxl', 'openpyxl.styles', 'docx', 'docx.shared', 'docx.enum', 'tkinter', 'tkinter.ttk', 'tkinter.font', 'tkinter.messagebox', 'tkinter.filedialog', 'sqlite3', 'pathlib', 'datetime', 'os', 'sys', 'json', 'importlib', 'importlib.util', 'threading', 'typing', 'math', 're', 'hashlib']
tmp_ret = collect_all('tkcalendar')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('PIL')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('pandas')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('openpyxl')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('docx')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SistemaGestionPedidos',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['img\\iconos\\icono_ejecutable.ico'],
)
