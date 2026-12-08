
@echo off
title Compilar God of War Sons of Sparta Wallet Editor

echo ==============================================
echo  God of War: Sons of Sparta - Wallet Editor
echo ==============================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado.
    echo Instale o Python 3.10 ou superior.
    echo Marque a opcao "Add Python to PATH".
    pause
    exit /b 1
)

echo Instalando ou atualizando PyInstaller...
python -m pip install --upgrade pyinstaller

if errorlevel 1 (
    echo.
    echo ERRO ao instalar o PyInstaller.
    pause
    exit /b 1
)

echo.
echo Compilando o programa...

python -m PyInstaller --noconfirm --clean --onefile --windowed --name "GodOfWar_SonsOfSparta_WalletEditor" gow_sons_sparta_editor.py

if errorlevel 1 (
    echo.
    echo ERRO durante a compilacao.
    pause
    exit /b 1
)

echo.
echo ==============================================
echo  COMPILACAO CONCLUIDA
echo ==============================================
echo.
echo Executavel criado em:
echo dist\GodOfWar_SonsOfSparta_WalletEditor.exe
echo.
pause
