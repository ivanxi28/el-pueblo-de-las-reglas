@echo off
rem Renders all episodes. Usage: render_all.bat [--preview] [--force]
rem Set BLENDER=C:\path\to\blender.exe if Blender is installed somewhere else.
cd /d "%~dp0"
if "%BLENDER%"=="" set "BLENDER=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
"%BLENDER%" -b --factory-startup -P render_all.py -- %*
pause
