@echo off
chcp 65001 >nul
echo ====================================
echo 消闲派交易记录查看器
echo ====================================
echo.

cd /d %~dp0\web

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未检测到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

echo [1/2] 检查依赖包...
pip install flask pandas openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple >nul 2>&1

echo.
echo [2/2] 启动Web服务器...
echo.
echo ====================================
echo 请在浏览器中打开: http://127.0.0.1:5001
echo 按 Ctrl+C 可以停止服务
echo ====================================
echo.

python app.py

pause


