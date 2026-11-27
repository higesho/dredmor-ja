@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul
cd /d "%~dp0"
if not exist ..\build\trtest mkdir ..\build\trtest
cl /nologo /O2 /MT /W3 /utf-8 /D_CRT_SECURE_NO_WARNINGS /Fo..\build\trtest\ trtest.c text.c /Fe..\build\trtest\trtest.exe || exit /b 1
echo BUILD OK
