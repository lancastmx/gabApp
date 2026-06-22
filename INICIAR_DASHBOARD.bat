@echo off
color 0B
echo ========================================================
echo       INICIANDO DASHBOARD INTELIGENTE DE VENTAS
echo ========================================================
echo.

:: 1. VERIFICAR SI PYTHON ESTÁ INSTALADO
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [INFO] Python no fue encontrado en tu sistema.
    echo [INFO] Iniciando descarga e instalacion automatica de Python...
    echo [AVISO] Esto puede tardar un par de minutos dependiendo de tu internet. Por favor, no cierres esta ventana.
    
    :: Descargar el instalador oficial de Python usando PowerShell
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.8/python-3.11.8-amd64.exe' -OutFile 'python-installer.exe'"
    
    echo [INFO] Instalando Python silenciosamente en el fondo...
    :: Ejecutar instalador de forma silenciosa y agregarlo a las variables de entorno (PATH)
    python-installer.exe /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
    
    :: Eliminar el instalador descargado para no dejar basura
    del python-installer.exe
    
    echo [INFO] Python se ha instalado correctamente.
    echo.
    echo ========================================================
    echo [ACCION REQUERIDA] La instalacion inicial termino.
    echo Por favor, CIERRA esta ventana negra y vuelve a darle
    echo doble clic a este archivo INICIAR_DASHBOARD.bat para 
    echo abrir tu sistema. Solo tendras que hacer esto una vez.
    echo ========================================================
    pause
    exit
) ELSE (
    echo [INFO] Python detectado correctamente.
)

echo.
echo [INFO] Verificando e instalando componentes internos (librerias)...
:: Se instala lo que falte de forma silenciosa (si ya esta, no tarda nada)
python -m pip install --upgrade pip >nul 2>&1
python -m pip install -r requirements.txt

echo.
echo [INFO] Lanzando el Dashboard... El navegador web se abrira en unos segundos.
python -m streamlit run dashboard.py

pause
