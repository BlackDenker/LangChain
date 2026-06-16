# Crear entorno virtual
python -m venv venv

# Activar entorno
venv\Scripts\activate

# Terminal 1: levantar FastAPI
uvicorn main:app --reload --port 8000

# Terminal 2: exponer con ngrok (para que Twilio pueda llamarlo)
& "C:\Users\juanp\AppData\Local\Microsoft\WinGet\Packages\Ngrok.Ngrok_Microsoft.Winget.Source_8wekyb3d8bbwe\ngrok.exe" http 8000