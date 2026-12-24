@echo off
rem Roda o instalar.ps1 desta pasta (o Windows bloqueia scripts .ps1 abertos com duplo clique).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar.ps1"
pause
