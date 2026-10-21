@echo off
echo ============================================================
echo Installing compiled pgvector files into PostgreSQL 18...
echo ============================================================

copy /Y "%TEMP%\pgvector\vector.dll" "C:\Program Files\PostgreSQL\18\lib\vector.dll"
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to copy vector.dll. Make sure you right-clicked and selected 'Run as administrator'!
    pause
    exit /b %ERRORLEVEL%
)

copy /Y "%TEMP%\pgvector\vector.control" "C:\Program Files\PostgreSQL\18\share\extension\vector.control"
copy /Y "%TEMP%\pgvector\sql\*.sql" "C:\Program Files\PostgreSQL\18\share\extension\"

echo.
echo ============================================================
echo pgvector successfully installed into PostgreSQL 18!
echo ============================================================
pause
