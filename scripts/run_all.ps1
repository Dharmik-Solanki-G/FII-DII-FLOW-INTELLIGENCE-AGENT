# run_all.ps1 — Start both FastAPI and Streamlit on Windows

Write-Host "Starting FLOWSENSE-IN..." -ForegroundColor Cyan

# Start FastAPI in background
$fastapi = Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload" -WorkingDirectory "$PSScriptRoot\..\backend" -PassThru -NoNewWindow
Write-Host "FastAPI started (PID: $($fastapi.Id))" -ForegroundColor Green

# Wait for FastAPI to be ready
Start-Sleep -Seconds 3

# Start Streamlit in background
$streamlit = Start-Process -FilePath "python" -ArgumentList "-m", "streamlit", "run", "app.py", "--server.port", "8501", "--server.address", "0.0.0.0" -WorkingDirectory "$PSScriptRoot\..\frontend" -PassThru -NoNewWindow
Write-Host "Streamlit started (PID: $($streamlit.Id))" -ForegroundColor Green

Write-Host ""
Write-Host "FLOWSENSE-IN running:" -ForegroundColor Cyan
Write-Host "  API:       http://localhost:8000" -ForegroundColor Yellow
Write-Host "  Dashboard: http://localhost:8501" -ForegroundColor Yellow
Write-Host "  API Docs:  http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Red

try {
    Wait-Process -Id $fastapi.Id, $streamlit.Id
} catch {
    Stop-Process -Id $fastapi.Id -ErrorAction SilentlyContinue
    Stop-Process -Id $streamlit.Id -ErrorAction SilentlyContinue
}
