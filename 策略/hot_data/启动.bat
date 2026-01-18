@echo off
chcp 65001 >nul

REM 禁用代理
set HTTP_PROXY=
set HTTPS_PROXY=
set http_proxy=
set https_proxy=

echo ====================================
echo  概念板块数据分析系统 - 安装脚本
echo ====================================
echo.

echo [1/3] 安装依赖包...
echo 安装 numpy...
python -m pip install numpy==1.24.3 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 安装 pandas...
python -m pip install pandas==2.0.3 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 安装 Flask 相关...
python -m pip install flask==3.0.0 flask-cors==4.0.0 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 安装 akshare...
python -m pip install akshare==1.18.8 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
echo 安装 数据库相关...
python -m pip install pymysql==1.1.0 sqlalchemy==1.4.53 cryptography==41.0.7 --proxy="" -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

echo.
echo [2/3] 初始化数据库...
python database.py

echo.
echo [3/3] 启动Web服务...
echo ====================================
echo  服务启动成功！
echo  请访问: http://localhost:5000
echo ====================================
echo.
python app.py

pause

