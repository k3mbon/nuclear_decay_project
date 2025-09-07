@echo off
echo ========================================
echo Professional Thesis Compilation (XeLaTeX)
echo ========================================
echo.

REM Change to the script directory
cd /d "%~dp0"

REM Check if thesis.tex exists
if not exist "thesis.tex" (
    echo ERROR: thesis.tex not found!
    echo Please ensure thesis.tex is in the current directory.
    pause
    exit /b 1
)

echo Compiling with XeLaTeX for Cambria Math fonts...
echo.

REM Try to find XeLaTeX
set XELATEX_CMD=
for %%i in (xelatex.exe) do set XELATEX_CMD=%%~$PATH:i

if "%XELATEX_CMD%"=="" (
    REM Try MiKTeX specific paths
    if exist "C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\x64\xelatex.exe" (
        set XELATEX_CMD=C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\x64\xelatex.exe
    ) else if exist "C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\xelatex.exe" (
        set XELATEX_CMD=C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\xelatex.exe
    ) else (
        echo ERROR: XeLaTeX not found!
        echo Please ensure MiKTeX is properly installed.
        pause
        exit /b 1
    )
)

echo Using XeLaTeX: %XELATEX_CMD%
echo.

REM First compilation pass
echo Running first pass...
"%XELATEX_CMD%" -interaction=nonstopmode thesis.tex
if errorlevel 1 (
    echo WARNING: First pass had errors. Continuing...
)

REM Second compilation pass for cross-references
echo Running second pass...
"%XELATEX_CMD%" -interaction=nonstopmode thesis.tex
if errorlevel 1 (
    echo WARNING: Second pass had errors.
)

REM Check if PDF was created
if exist "thesis.pdf" (
    echo.
    echo ========================================
    echo SUCCESS! Thesis compiled successfully!
    echo ========================================
    echo Output: thesis.pdf
    echo Font: Cambria Math ^(professional typography^)
    echo Engine: XeLaTeX
    echo.
    
    REM Get file size
    for %%A in (thesis.pdf) do echo Size: %%~zA bytes
    
    echo.
    echo Opening PDF...
    start "" "thesis.pdf"
) else (
    echo.
    echo ERROR: thesis.pdf was not created!
    echo Please check the LaTeX log for errors.
)

echo.
pause
