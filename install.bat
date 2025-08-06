@echo off
setlocal enabledelayedexpansion

:: Check for admin rights
net session >nul 2>&1
if %ERRORLEVEL% == 0 (
    set ADMIN=true
) else (
    set ADMIN=false
)

echo =======================================
echo   ITSearch Application Installer
echo =======================================

:: Set installation directory
set INSTALL_DIR=%PROGRAMFILES%\ITSearch

:: Check if already installed
if exist "%INSTALL_DIR%" (
    echo Found existing installation at %INSTALL_DIR%
    set /p "CONFIRM=Do you want to update the existing installation? (Y/N) "
    if /i not "!CONFIRM!"=="Y" (
        echo Installation cancelled.
        pause
        exit /b 0
    )
    echo Updating installation...
) else (
    echo Installing to %INSTALL_DIR%
)

:: Create installation directory
mkdir "%INSTALL_DIR%" 2>nul
if not exist "%INSTALL_DIR%" (
    echo Error: Could not create installation directory.
    if not %ADMIN%==true (
        echo Please run this installer as Administrator.
    )
    pause
    exit /b 1
)

:: Copy files
echo Copying files...
xcopy /E /Y /I /Q "dist\ITSearch" "%INSTALL_DIR%"
xcopy /Y /Q "dist\ITSearch.exe" "%INSTALL_DIR%"

:: Create uninstaller
echo Creating uninstaller...
echo @echo off > "%INSTALL_DIR%\uninstall.bat"
echo echo Uninstalling ITSearch... >> "%INSTALL_DIR%\uninstall.bat"
echo rmdir /S /Q "%INSTALL_DIR%" >> "%INSTALL_DIR%\uninstall.bat"
echo echo Uninstallation complete. >> "%INSTALL_DIR%\uninstall.bat"
echo pause >> "%INSTALL_DIR%\uninstall.bat"

:: Create desktop shortcut
echo Creating shortcuts...
set SHORTCUT="%APPDATA%\Microsoft\Windows\Start Menu\Programs\ITSearch.lnk"
set TARGET="%INSTALL_DIR%\ITSearch.exe"
set ICON="%INSTALL_DIR%\ITSearch.exe,0"

powershell -command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\ITSearch.lnk'); $Shortcut.TargetPath = %TARGET%; $Shortcut.IconLocation = %ICON%; $Shortcut.Save()"

:: Add to PATH if admin
if %ADMIN%==true (
    echo Adding to system PATH...
    setx /M PATH "%PATH%;%INSTALL_DIR%"
) else (
    echo Run as Administrator to add to system PATH.
)

echo.
echo =======================================
echo   Installation complete!
echo   A shortcut has been created on your desktop.
echo   To uninstall, run %INSTALL_DIR%\uninstall.bat
echo =======================================

pause
