@echo off
rem Запуск конвертера в Windows. Текст читается со стандартного ввода.
cd /d "%~dp0"
python src\main.py %*
