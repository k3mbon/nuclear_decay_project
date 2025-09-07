@echo off
echo === Compiling LaTeX Thesis ===
echo.

REM Try to find pdflatex in various MiKTeX locations
set "PDFLATEX_CMD="

REM Check if pdflatex is in PATH
where pdflatex >nul 2>&1
if %errorlevel% equ 0 (
    set "PDFLATEX_CMD=pdflatex"
    echo ✓ Found pdflatex in PATH
    goto :compile
)

REM Check user's specific MiKTeX installations
if exist "C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe" (
    set "PDFLATEX_CMD=C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe"
    echo ✓ Found pdflatex at: C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\x64\
    goto :compile
)

if exist "C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\pdflatex.exe" (
    set "PDFLATEX_CMD=C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\pdflatex.exe"
    echo ✓ Found pdflatex at: C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\
    goto :compile
)

if exist "C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\x64\pdflatex.exe" (
    set "PDFLATEX_CMD=C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\x64\pdflatex.exe"
    echo ✓ Found pdflatex at: C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\x64\
    goto :compile
)

if exist "C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\pdflatex.exe" (
    set "PDFLATEX_CMD=C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\pdflatex.exe"
    echo ✓ Found pdflatex at: C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\
    goto :compile
)

if exist "C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\x64\pdflatex.exe" (
    set "PDFLATEX_CMD=C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\x64\pdflatex.exe"
    echo ✓ Found pdflatex at: C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\x64\
    goto :compile
)

if exist "C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\pdflatex.exe" (
    set "PDFLATEX_CMD=C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\pdflatex.exe"
    echo ✓ Found pdflatex at: C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\
    goto :compile
)

REM If not found
echo ❌ pdflatex not found in any MiKTeX location
echo 💡 Please ensure MiKTeX is properly installed
echo 🔧 Checked locations:
echo    - System PATH
echo    - C:\Users\angel\AppData\Local\Programs\MiKTeX\
echo    - C:\Users\angel\AppData\Local\MiKTeX\
echo    - C:\Users\angel\AppData\Roaming\MiKTeX\
echo.
pause
exit /b 1

:compile

REM Check if thesis.tex exists
if not exist "thesis.tex" (
    echo ❌ thesis.tex not found
    pause
    exit /b 1
)

echo 🔄 Compiling LaTeX document...
echo.

# First compilation
echo    First pass...
"%PDFLATEX_CMD%" -interaction=nonstopmode thesis.tex >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ First compilation failed
    echo Running with output for debugging...
    "%PDFLATEX_CMD%" -interaction=nonstopmode thesis.tex
    pause
    exit /b 1
)

REM Second compilation for cross-references
echo    Second pass...
"%PDFLATEX_CMD%" -interaction=nonstopmode thesis.tex >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Second compilation failed
    echo Running with output for debugging...
    "%PDFLATEX_CMD%" -interaction=nonstopmode thesis.tex
    pause
    exit /b 1
)

echo ✅ Successfully compiled thesis.pdf
echo.
echo 📄 Your thesis is ready!
echo.

REM Ask about cleanup
set /p cleanup="Clean auxiliary files? (y/n): "
if /i "%cleanup%"=="y" (
    echo.
    echo 🧹 Cleaning auxiliary files...
    del thesis.aux 2>nul
    del thesis.log 2>nul
    del thesis.toc 2>nul
    del thesis.lof 2>nul
    del thesis.lot 2>nul
    del thesis.out 2>nul
    del thesis.fls 2>nul
    del thesis.fdb_latexmk 2>nul
    echo ✅ Cleanup complete
)

echo.
echo 📖 Open thesis.pdf to view your professional thesis!
pause
