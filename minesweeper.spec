# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['minesweeper.py'],
    pathex=[],
    binaries=[],
    datas=[('1.png', '.'), ('2.png', '.'), ('3.png', '.'), ('4.png', '.'), ('5.png', '.'), ('6.png', '.'), ('7.png', '.'), ('8.png', '.'), ('clicked.png', '.'), ('default.png', '.'), ('flag.png', '.'), ('found_mine.png', '.'), ('mine.png', '.'), ('not_mine.png', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='minesweeper',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='minesweeper',
)
