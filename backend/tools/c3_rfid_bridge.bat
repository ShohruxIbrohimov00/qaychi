@echo off
rem C3-400 RFID ko'prigi. IP ni o'zingiznikiga o'zgartiring.
rem Windows ishga tushganda avtomatik ochilishi uchun shu faylning yorlig'ini
rem  shell:startup  papkasiga qo'ying.
cd /d "%~dp0"
:loop
py -3-32 c3_rfid_bridge.py --ip 192.168.1.67
echo Skript to'xtadi, 5 soniyadan keyin qayta ishga tushadi...
timeout /t 5 >nul
goto loop
