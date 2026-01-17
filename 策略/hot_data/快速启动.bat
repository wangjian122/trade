@echo off
chcp 65001 >nul
echo ====================================
echo  仅启动Web服务（不安装依赖）
echo ====================================
echo.

echo 初始化数据库...
python database.py

echo.
echo 启动Web服务...
echo ====================================
echo  服务启动成功！
echo  请访问: http://localhost:5000
echo ====================================
echo.
python app.py

pause

