@echo off
rem build.bat      : 配布版 winmm.dll（..\build\release）
rem build.bat test : 試験版（入力の受け渡しとログつき、..\build\test）。配らない
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars32.bat" >nul
cd /d "%~dp0"
set O=..\build\release
set DEF=
set EXTRA=
if "%1"=="test" (
  set O=..\build\test
  set DEF=/DDDJP_TEST
  set EXTRA=testio.c
)
if not exist %O% mkdir %O%
rc /nologo /fo %O%\ddjp.res ddjp.rc || exit /b 1
cl /nologo /O2 /MT /W3 /utf-8 /LD /D_CRT_SECURE_NO_WARNINGS %DEF% /Fo%O%\ proxy.c ddjp.c text.c %EXTRA% %O%\ddjp.res /Fe%O%\winmm.dll /link /DEF:winmm.def kernel32.lib user32.lib || exit /b 1
echo BUILD OK %O%\winmm.dll
