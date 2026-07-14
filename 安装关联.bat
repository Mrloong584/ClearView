@echo off
REM 编码: GBK (chcp 936) — 中文 Windows CMD 标准编码
REM 如显示乱码，以 GBK/GB2312 编码重新打开即可
REM
REM 安装说明:
REM   1. 右键本文件 → 以管理员身份运行（如注册失败）
REM   2. 普通双击也可以（注册到 HKCU 通常不需要管理员）
REM
REM 路径自动从脚本所在目录派生，无需修改

chcp 936 >nul
title ClearView - 安装文件关联

set "APP_DIR=%~dp0"
set "APP_DIR=%APP_DIR:~0,-1%"
set "EXE_PATH=%APP_DIR%\ClearView.exe"
set "ICON_PATH=%APP_DIR%\icons\ClearView.ico"
set "REG_KEY=HKEY_CURRENT_USER\Software\Classes\ClearView.json"

echo.
echo   ╔══════════════════════════════╗
echo   ║     ClearView  JSON 查看器  ║
echo   ║     安装文件关联            ║
echo   ╚══════════════════════════════╝
echo.
echo   当前路径: %APP_DIR%
echo.

REM ── 第1步: 清理旧的 FenBiao 关联 ──
echo   [第1步] 清理旧关联...
set "_ERR=0"
for %%K in (
    "HKCU\Software\Classes\FenBiao"
    "HKCU\Software\Classes\.json\shell\FenBiao"
    "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.json\OpenWithList"
    "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\FileExts\.json\UserChoice"
) do (
    reg delete %%K /f >nul 2>&1
    if errorlevel 1 ( set "_ERR=1" )
)
if "%_ERR%"=="1" (
    echo   部分清理失败（可能无旧关联或需管理员权限，可忽略）
) else (
    echo   完成!
)

REM ── 第2步: 用 reg add 动态注册（路径自动派生） ──
echo.
echo   [第2步] 注册 ClearView 关联...

REM 程序标识
reg add "HKCU\Software\Classes\ClearView.json" /ve /d "ClearView JSON 查看器" /f >nul 2>&1
if errorlevel 1 (
    echo   ? 注册失败！请右键本文件 → 以管理员身份运行
    goto :end
)

REM 图标
reg add "HKCU\Software\Classes\ClearView.json\DefaultIcon" /ve /d "\"%ICON_PATH%\"" /f >nul 2>&1

REM 打开命令
reg add "HKCU\Software\Classes\ClearView.json\shell\open\command" /ve /d "\"%EXE_PATH%\" \"%%1\"" /f >nul 2>&1

REM 关联 .json → ClearView.json
reg add "HKCU\Software\Classes\.json\OpenWithProgids" /v "ClearView.json" /d "" /f >nul 2>&1
reg add "HKCU\Software\Classes\.json\shell\open" /ve /d "ClearView" /f >nul 2>&1

echo   完成!
echo   ? 已注册: "%EXE_PATH%"

REM ── 第3步: 设为默认 ──
echo.
echo   [第3步] 手动设置默认打开方式：
echo.
echo   1. 随便找一个 .json 文件，右键 → 打开方式 → 选择其他应用
echo   2. 拉到最下面，点"在这台电脑上查找其他应用"
echo   3. 浏览到: %APP_DIR%
echo   4. 选中 ClearView.exe
echo   5. ★ 务必勾选「始终使用此应用打开 .json 文件」
echo   6. 点确定
echo.
echo   之后双击任何 .json 文件就能用 ClearView 打开了。

:end
echo.
echo   ──────────────────────────────
pause
start "" "%APP_DIR%"
