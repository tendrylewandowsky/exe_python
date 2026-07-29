# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['agent.py'],
    pathex=[],
    binaries=[],
   datas=[
    ('D:/Utilisateurs/tendrinomena1/AppData/Local/ms-playwright', 'ms-playwright'),
    ('D:/Utilisateurs/tendrinomena1/AppData/Local/Programs/Python/Python313/Lib/site-packages/playwright/_impl/_driver.py',
     'playwright/_impl'),
],
hiddenimports=['playwright.async_api', 'playwright._impl._driver'],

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
    name='agent',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
