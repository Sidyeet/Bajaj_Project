@echo off
echo Starting Pay Right AI System...
echo.
echo Please ensure you have added your GEMINI_API_KEY to the .env file.
echo.
echo Installing dependencies if needed...
pip install -r requirements.txt
echo.
echo Starting Server...
echo Open http://127.0.0.1:8000 in your browser.
echo.
uvicorn app.main:app --reload
pause
