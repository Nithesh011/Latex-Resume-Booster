@echo off
echo Running ATS Resume Optimizer Tests
echo ==================================
echo.

python -m pytest tests/ -v
if %errorlevel% neq 0 (
    echo.
    echo Tests failed! Please check the output above.
    pause
    exit /b 1
)

echo.
echo All tests passed!
pause