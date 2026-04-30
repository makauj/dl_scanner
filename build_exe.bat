@echo off
setlocal enabledelayedexpansion

set "PROJECT_DIR=%~dp0"
set "SOURCE_DIR="
set "PACK_DIR=%PROJECT_DIR%build_assets\tesseract_package"

if exist "%PROJECT_DIR%build_assets\tesseract\tesseract.exe" (
	set "SOURCE_DIR=%PROJECT_DIR%build_assets\tesseract"
) else if exist "%ProgramFiles%\Tesseract-OCR\tesseract.exe" (
	set "SOURCE_DIR=%ProgramFiles%\Tesseract-OCR"
) else if exist "%ProgramFiles(x86)%\Tesseract-OCR\tesseract.exe" (
	set "SOURCE_DIR=%ProgramFiles(x86)%\Tesseract-OCR"
)

if not defined SOURCE_DIR (
	echo Tesseract was not found in Program Files.
	echo Copy a portable Tesseract folder into build_assets\tesseract or install Tesseract locally before building.
	exit /b 1
)

if exist "%PACK_DIR%" rmdir /s /q "%PACK_DIR%"
mkdir "%PACK_DIR%"

xcopy "%SOURCE_DIR%\*" "%PACK_DIR%\" /E /I /Y >nul

python -m PyInstaller --noconfirm --onefile --name dl_scanner --add-data "%PACK_DIR%;tesseract" main.py