@echo off
chcp 65001 >nul

REM 禁用代理
set HTTP_PROXY=
set HTTPS_PROXY=
set http_proxy=
set https_proxy=

echo ====================================
echo  概念板块数据分析系统 v1.0
echo  快速启动脚本（仅启动服务）
echo ====================================
echo.

echo 初始化数据库连接...
python database.py
if errorlevel 1 (
    echo 警告：数据库初始化失败，请检查MySQL连接
    pause
)

echo.
echo 启动Web服务...
echo ====================================
echo  🚀 服务启动成功！
echo  📊 访问地址: http://localhost:5000
echo ====================================
echo.
python app.py

pause
