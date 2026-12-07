@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 滑到停 - 手机试玩服务
python "%~dp0_serve.py"
pause