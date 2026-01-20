@echo off
chcp 65001 >nul

REM 禁用代理
set HTTP_PROXY=
set HTTPS_PROXY=
set http_proxy=
set https_proxy=

echo ====================================
echo  概念板块数据分析系统 v1.0
echo  首次安装启动脚本
echo ====================================
echo.

echo [1/4] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误：未检测到Python环境，请先安装Python 3.8+
    pause
    exit /b 1
)
echo.

echo [2/4] 安装依赖包...
echo 正在安装 numpy...
python -m pip install numpy==1.24.3 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 正在安装 pandas...
python -m pip install pandas==2.0.3 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 正在安装 Flask 相关...
python -m pip install flask==3.0.0 flask-cors==4.0.0 werkzeug==3.0.1 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 正在安装 akshare...
python -m pip install akshare==1.18.8 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 正在安装 数据库相关...
python -m pip install pymysql==1.1.0 sqlalchemy==1.4.53 cryptography==41.0.7 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 正在安装 回测框架...
python -m pip install backtrader --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo.
echo 依赖包安装完成！
echo.

echo [3/4] 初始化数据库...
echo 正在创建数据表...
python database.py
if errorlevel 1 (
    echo 警告：数据库初始化失败，请检查MySQL连接配置
    echo 请确认：
    echo   1. MySQL服务已启动
    echo   2. database.py中的数据库连接信息正确
    pause
)
echo.

echo [4/4] 启动Web服务...
echo ====================================
echo  🚀 服务启动成功！
echo  📊 请访问: http://localhost:5000
echo ====================================
echo  功能模块：
echo    • 热门概念 - 概念板块实时监控
echo    • 板块统计 - 历史热点分析
echo    • 威科夫分析 - 量价趋势判断
echo    • 纪要回测 - 策略回测验证
echo    • 股海迷踪 - 营业部追踪
echo ====================================
echo.
python app.py

pause
