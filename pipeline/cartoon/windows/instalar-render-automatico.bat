@echo off
cd /d "%~dp0"
echo Instalando el render automatico de Animalario (revisa la cola cada 5 minutos)...
schtasks /Create /F /SC MINUTE /MO 5 /TN "Animalario Render" /TR "wscript.exe \"%~dp0run-hidden.vbs\""
if errorlevel 1 (echo No se pudo crear la tarea. Copia el error y mandaselo a Claude. & pause & exit /b 1)
if not exist queue mkdir queue
if not exist ..\renders mkdir ..\renders
echo.
echo Listo. La tarea "Animalario Render" corre sola cada 5 minutos mientras tu PC este encendida.
echo Para quitarla: schtasks /Delete /TN "Animalario Render" /F
pause
