@echo off
setlocal
title Instalador WSL2 e Docker Desktop para UUH-TAPERA (SearXNG)

echo ================================================================================
echo        Instalador Automatico de WSL2 e Docker Desktop para UUH-TAPERA
echo ================================================================================
echo.

net session >nul 2>&1
if %errorLevel% equ 0 goto EXECUTAR_INSTALACAO

echo [ELEVACAO NECESSARIA] Solicitando permissao de Administrador ao Windows (UAC)...
echo Por favor, clique em "SIM" na janela de confirmacao que surgiu na sua tela.
powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process cmd.exe -ArgumentList '/k \"\"%~f0\"\"' -Verb RunAs"
exit /b

:EXECUTAR_INSTALACAO
cd /d "%~dp0"

echo [1/2] Instalando Subsistema do Windows para Linux (WSL2)...
winget install --id Microsoft.WSL --exact --accept-package-agreements --accept-source-agreements
if %errorLevel% neq 0 (
    echo [AVISO] Tentando instalador nativo do Windows para WSL...
    wsl.exe --install --no-distribution
)

echo.
echo [2/2] Instalando Docker Desktop para Windows via Winget...
winget install --id Docker.DockerDesktop --exact --accept-package-agreements --accept-source-agreements

echo.
echo ================================================================================
echo Processo concluido!
echo.
echo 1. Se o WSL2 solicitar reinicializacao do Windows, reinicie o computador.
echo 2. Abra o "Docker Desktop" no Menu Iniciar para aceitar os termos iniciais.
echo 3. Suba o SearXNG deste projeto:
echo      docker compose -f tools\searxng\docker-compose.yml up -d
echo    Depois teste:  python tools\searxng_client.py "arvores da mata atlantica"
echo ================================================================================
echo.
pause
