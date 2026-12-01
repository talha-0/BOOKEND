@echo off
setlocal EnableDelayedExpansion
title Extract Last Frame

rem ============================================================
rem  Drag one or more RAW clips (from a video's 04_raw folder)
rem  onto this file. The last frame of each is saved as that
rem  video's next start frame, named after the end time:
rem    V2_delirium_woman\04_raw\wan45-75s.mp4
rem      ->  V2_delirium_woman\02_frames\start\start_75s.png
rem
rem  Works for every video (V1-V4): the output folder is found
rem  from where the dropped clip lives.
rem
rem  Clips from anywhere else (120fps, graded, _takes) are
rem  refused: start frames must come from the raw generator
rem  download, or sharpness and saturation creep.
rem ============================================================

rem Optional: full path to ffmpeg.exe (leave empty to use the installed one)
set "FFMPEG=%LOCALAPPDATA%\Flowframes\FlowframesData\pkgs\av\ffmpeg.exe"

if "%~1"=="" (
    echo.
    echo  Drag a raw clip from a video's 04_raw folder onto this .bat file.
    echo.
    pause
    exit /b
)

rem ---- Find ffmpeg ----
if defined FFMPEG if not exist "%FFMPEG%" set "FFMPEG="
if not defined FFMPEG (
    for /f "delims=" %%F in ('where ffmpeg 2^>nul') do if not defined FFMPEG set "FFMPEG=%%F"
)
if not defined FFMPEG (
    echo.
    echo  Could not find ffmpeg. Open this .bat in Notepad and paste the
    echo  full path to ffmpeg.exe after  set "FFMPEG=
    echo.
    pause
    exit /b
)

rem ---- Process every dropped file ----
:loop
if "%~1"=="" goto done

rem Folder the clip is in, and the video folder above it
for %%D in ("%~dp1.") do (
    set "PARENT=%%~nxD"
    set "VDIR=%%~dpD"
)
echo.
echo Video : %~nx1

if /i not "!PARENT!"=="04_raw" (
    echo SKIPPED - this clip is in "!PARENT!", not in 04_raw.
    echo           Start frames must come from the raw approved clip.
    shift
    goto loop
)

set "OUTDIR=!VDIR!02_frames\start"
if not exist "!OUTDIR!" mkdir "!OUTDIR!"

rem Split the file name on dashes, underscores and spaces, and take the
rem first piece that looks like a time: digits followed by "s" (e.g. 45s)
set "BASE=%~n1"
set "NAME="
set "PARTS=!BASE:-= !"
set "PARTS=!PARTS:_= !"
for %%t in (!PARTS!) do (
    if not defined NAME (
        echo %%t| findstr /r /i /x "[0-9][0-9]*s" >nul && set "NAME=%%t"
    )
)
if not defined NAME set "NAME=!BASE!_last"

set "OUT=!OUTDIR!\start_!NAME!.png"
if exist "!OUT!" (echo Saving: start_!NAME!.png  ^(replaces the existing one^)) else (echo Saving: start_!NAME!.png)

if exist "!OUT!" del "!OUT!"
"!FFMPEG!" -hide_banner -loglevel error -y -sseof -1.5 -i "%~1" -map 0:v:0 -update 1 -q:v 1 "!OUT!"

if exist "!OUT!" (
    echo Done: !OUT!
) else (
    echo FAILED for %~nx1
)

shift
goto loop

:done
echo.
echo All finished.
echo.
pause
