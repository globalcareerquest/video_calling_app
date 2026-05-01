# Restart Servers Script
# This script stops and restarts both backend and Streamlit servers

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "RESTARTING SERVERS" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Step 1: Kill processes on port 8000 (Backend)
Write-Host "Step 1: Stopping backend server (port 8000)..." -ForegroundColor Yellow
$backendProcesses = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($backendProcesses) {
    foreach ($pid in $backendProcesses) {
        try {
            $proc = Get-Process -Id $pid -ErrorAction Stop
            Write-Host "  Killing process $pid ($($proc.ProcessName))..." -ForegroundColor Yellow
            Stop-Process -Id $pid -Force -ErrorAction Stop
            Write-Host "  [OK] Process $pid stopped" -ForegroundColor Green
        } catch {
            Write-Host "  [WARN] Could not kill process $pid" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "  [INFO] No processes found on port 8000" -ForegroundColor Green
}

# Step 2: Kill processes on port 8501 (Streamlit)
Write-Host ""
Write-Host "Step 2: Stopping Streamlit server (port 8501)..." -ForegroundColor Yellow
$streamlitProcesses = Get-NetTCPConnection -LocalPort 8501 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($streamlitProcesses) {
    foreach ($pid in $streamlitProcesses) {
        try {
            $proc = Get-Process -Id $pid -ErrorAction Stop
            Write-Host "  Killing process $pid ($($proc.ProcessName))..." -ForegroundColor Yellow
            Stop-Process -Id $pid -Force -ErrorAction Stop
            Write-Host "  [OK] Process $pid stopped" -ForegroundColor Green
        } catch {
            Write-Host "  [WARN] Could not kill process $pid" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "  [INFO] No processes found on port 8501" -ForegroundColor Green
}

# Wait for ports to be released
Write-Host ""
Write-Host "Waiting 3 seconds for ports to be released..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Step 3: Verify ports are free
Write-Host ""
Write-Host "Step 3: Verifying ports are free..." -ForegroundColor Yellow
$port8000 = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Where-Object { $_.State -eq "Listen" }
$port8501 = Get-NetTCPConnection -LocalPort 8501 -ErrorAction SilentlyContinue | Where-Object { $_.State -eq "Listen" }

if ($port8000) {
    Write-Host "  [WARN] Port 8000 still in use!" -ForegroundColor Red
} else {
    Write-Host "  [OK] Port 8000 is free" -ForegroundColor Green
}

if ($port8501) {
    Write-Host "  [WARN] Port 8501 still in use!" -ForegroundColor Red
} else {
    Write-Host "  [OK] Port 8501 is free" -ForegroundColor Green
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "SERVERS STOPPED" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""
Write-Host "Now start the servers manually:" -ForegroundColor Yellow
Write-Host ""
Write-Host "Terminal 1 - Backend:" -ForegroundColor Cyan
Write-Host "  python api_server.py" -ForegroundColor White
Write-Host ""
Write-Host "Terminal 2 - Streamlit:" -ForegroundColor Cyan
Write-Host "  cd frontend" -ForegroundColor White
Write-Host "  streamlit run streamlit_app.py --server.address 0.0.0.0" -ForegroundColor White
Write-Host ""

