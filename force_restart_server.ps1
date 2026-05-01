# Force Restart Server Script
# This will kill all Python processes and help you restart cleanly

Write-Host "=" * 70 -ForegroundColor Red
Write-Host "FORCE RESTART SERVER" -ForegroundColor Red
Write-Host "=" * 70 -ForegroundColor Red
Write-Host ""

# Step 1: Kill all processes on port 8000
Write-Host "Step 1: Killing all processes on port 8000..." -ForegroundColor Yellow
$processes = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($processes) {
    foreach ($pid in $processes) {
        try {
            $proc = Get-Process -Id $pid -ErrorAction Stop
            Write-Host "  Killing PID $pid ($($proc.ProcessName))..." -ForegroundColor Yellow
            Stop-Process -Id $pid -Force -ErrorAction Stop
            Write-Host "  [OK] PID $pid killed" -ForegroundColor Green
        } catch {
            Write-Host "  [WARN] Could not kill PID $pid" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "  [INFO] No processes on port 8000" -ForegroundColor Green
}

# Step 2: Kill all Python processes (nuclear option)
Write-Host ""
Write-Host "Step 2: Killing all Python processes..." -ForegroundColor Yellow
$pythonProcs = Get-Process python -ErrorAction SilentlyContinue
if ($pythonProcs) {
    foreach ($proc in $pythonProcs) {
        try {
            Write-Host "  Killing Python process $($proc.Id)..." -ForegroundColor Yellow
            Stop-Process -Id $proc.Id -Force -ErrorAction Stop
            Write-Host "  [OK] Python process $($proc.Id) killed" -ForegroundColor Green
        } catch {
            Write-Host "  [WARN] Could not kill Python process $($proc.Id)" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "  [INFO] No Python processes found" -ForegroundColor Green
}

# Wait
Write-Host ""
Write-Host "Waiting 3 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Step 3: Verify ports are free
Write-Host ""
Write-Host "Step 3: Verifying ports are free..." -ForegroundColor Yellow
$port8000 = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Where-Object { $_.State -eq "Listen" }
if ($port8000) {
    Write-Host "  [WARN] Port 8000 still in use!" -ForegroundColor Red
    Write-Host "  You may need to manually kill the process or restart your computer" -ForegroundColor Yellow
} else {
    Write-Host "  [OK] Port 8000 is free" -ForegroundColor Green
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Green
Write-Host "ALL PROCESSES KILLED" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Green
Write-Host ""
Write-Host "Now start the server:" -ForegroundColor Cyan
Write-Host "  python api_server.py" -ForegroundColor White
Write-Host ""
Write-Host "IMPORTANT: Check the server output for this line:" -ForegroundColor Yellow
Write-Host "  DELETE              /api/rooms/<room_id>" -ForegroundColor White
Write-Host ""
Write-Host "If you DON'T see DELETE in the list, the server is still running old code!" -ForegroundColor Red
Write-Host ""

