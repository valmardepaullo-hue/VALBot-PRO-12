@echo off
title VAL.Bot v9.0 - Starting...
cls
echo ================================================================================
echo                          VAL.Bot v9.0 - Iniciando
echo ================================================================================
echo.
echo [1/3] Navegando para o diretorio correto...
cd /d "%~dp0"
echo [OK] Diretorio: %CD%
echo.
echo [2/3] Verificando arquivos...
if not exist "run_bot.py" (
    echo [ERRO] run_bot.py nao encontrado!
    echo [INFO] Voce esta no diretorio correto?
    pause
    exit /b 1
)
if not exist "dashboard\index_v9.html" (
    echo [ERRO] Dashboard nao encontrado!
    echo [INFO] Arquivo esperado: dashboard\index_v9.html
    pause
    exit /b 1
)
echo [OK] Todos os arquivos encontrados
echo.
echo [3/3] Iniciando bot e dashboard...
echo [INFO] Dashboard estara disponivel em: http://localhost:5000/index_v9.html
echo.
echo ================================================================================
echo.
python run_bot.py
echo.
echo ================================================================================
echo                          Bot encerrado
echo ================================================================================
pause

