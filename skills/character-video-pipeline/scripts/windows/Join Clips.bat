@echo off
setlocal EnableDelayedExpansion
title Join Clips

rem ============================================================
rem  Joins clips into one video, in order of the end time in
rem  their names (e.g. wan30-45s... comes before wan45-75s...).
rem
rem  Two ways to use it:
rem   1. Drag a FOLDER onto it (e.g. V2_delirium_woman\05_post\120fps):
rem      joins every .mp4 directly in that folder (not _takes)
rem   2. Drag individual clips onto it: joins only those clips
rem
rem  Output goes to that video's 07_final folder, named after the
rem  last end time and the folder the clips came from:
rem    ...\05_post\120fps\  ->  07_final\full_video_0-375s_120fps.mp4
rem  (If the clips are not inside a V1-V4 folder, the output is
rem   saved next to the clips' folder instead.)
rem ============================================================

rem Optional: full path to ffmpeg.exe (leave empty to use the installed one)
set "FFMPEG=%LOCALAPPDATA%\Flowframes\FlowframesData\pkgs\av\ffmpeg.exe"

if defined FFMPEG if not exist "%FFMPEG%" set "FFMPEG="
if not defined FFMPEG (
    for /f "delims=" %%F in ('where ffmpeg 2^>nul') do if not defined FFMPEG set "FFMPEG=%%F"
)
if not defined FFMPEG (
    echo Could not find ffmpeg. Paste its full path after  set "FFMPEG=  in this file.
    pause
    exit /b
)

if "%~1"=="" (
    echo.
    echo  Drag a folder of clips, or the clips themselves, onto this .bat file.
    echo.
    pause
    exit /b
)

set "KEYS=%TEMP%\joinclips_keys.txt"
set "SORTED=%TEMP%\joinclips_sorted.txt"
set "LIST=%TEMP%\joinclips_list.txt"
if exist "%KEYS%" del "%KEYS%"
if exist "%LIST%" del "%LIST%"

rem ---- Where do the clips live? ----
if exist "%~f1\*" (
    set "SRCDIR=%~f1"
) else (
    for %%D in ("%~dp1.") do set "SRCDIR=%%~fD"
)
for %%D in ("!SRCDIR!") do set "SRCNAME=%%~nxD"
call :findvideo "!SRCDIR!"
if defined VDIR (
    set "OUTDIR=!VDIR!\07_final"
) else (
    for %%D in ("!SRCDIR!\..") do set "OUTDIR=%%~fD"
)
if not exist "!OUTDIR!" mkdir "!OUTDIR!"

rem ---- Collect clips ----
if exist "%~f1\*" (
    echo Joining all .mp4 files in:
    echo %~f1
    for %%F in ("%~f1\*.mp4") do call :addclip "%%~fF"
    goto collected
)

:argloop
if "%~1"=="" goto collected
call :addclip "%~f1"
shift
goto argloop

:collected

if not exist "%KEYS%" (
    echo.
    echo No clips with a time like "45s" in their name were found.
    pause
    exit /b
)

rem ---- Sort by end time and build the ffmpeg list ----
sort "%KEYS%" /o "%SORTED%"

set "COUNT=0"
set "LASTEND="
echo.
echo Order:
for /f "usebackq tokens=1,2* delims=*" %%a in ("%SORTED%") do (
    set /a COUNT+=1
    set "LASTEND=%%b"
    echo   !COUNT!. %%~nxc
    echo file '%%c'>>"%LIST%"
)

set "OUT=!OUTDIR!\full_video_0-!LASTEND!s_!SRCNAME!.mp4"
echo.
echo Joining !COUNT! clips into:
echo !OUT!
echo.

rem Fast, lossless join (works when all clips have the same format)
"!FFMPEG!" -hide_banner -loglevel error -y -f concat -safe 0 -i "%LIST%" -c copy -movflags +faststart "!OUT!"

if errorlevel 1 (
    echo Fast join failed - clips differ in format. Re-encoding instead, this takes longer...
    "!FFMPEG!" -hide_banner -loglevel error -stats -y -f concat -safe 0 -i "%LIST%" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "!OUT!"
)

if exist "!OUT!" (
    echo.
    echo Done: !OUT!
) else (
    echo.
    echo FAILED to create the video.
)

del "%KEYS%" "%SORTED%" "%LIST%" 2>nul
echo.
pause
exit /b


rem ---- Subroutine: walk up from a folder to the V1-V4 video folder ----
:findvideo
set "VDIR="
set "CUR=%~f1"
:findvideo_up
for %%D in ("!CUR!") do (
    set "NM=%%~nxD"
    set "UP=%%~dpD"
)
set "C1=!NM:~0,1!"
set "C2=!NM:~1,1!"
if /i "!C1!"=="V" if "!C2!" geq "0" if "!C2!" leq "9" (
    set "VDIR=!CUR!"
    exit /b
)
set "UP=!UP:~0,-1!"
if "!UP!"=="" exit /b
if "!UP!"=="!CUR!" exit /b
if "!UP:~-1!"==":" exit /b
set "CUR=!UP!"
goto findvideo_up


rem ---- Subroutine: find the end time in a file name and record it ----
:addclip
set "FILE=%~1"
set "BASE=%~n1"
set "END="
set "PARTS=!BASE:-= !"
set "PARTS=!PARTS:_= !"
for %%t in (!PARTS!) do (
    if not defined END (
        echo %%t| findstr /r /i /x "[0-9][0-9]*s" >nul && set "END=%%t"
    )
)
if not defined END (
    echo   Skipped ^(no time in name^): %~nx1
    exit /b
)
set "END=!END:~0,-1!"
set "PAD=000000!END!"
set "PAD=!PAD:~-6!"
>>"%KEYS%" echo !PAD!*!END!*!FILE!
exit /b
