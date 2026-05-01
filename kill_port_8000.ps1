# Kill all processes using port 8000
# Run this script to stop all servers on port 8000

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "KILLING ALL PROCESSES ON PORT 8000" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

Write-Host "Finding processes on port 8000..." -ForegroundColor Yellow

# Method 1: Use Get-NetTCPConnection (more reliable)
$connections = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Where-Object { $_.State -eq "Listen" }

if ($connections) {
    Write-Host "`nFound processes listening on port 8000:" -ForegroundColor Yellow
    $pids = $connections | Select-Object -ExpandProperty OwningProcess -Unique
    
    foreach ($pid in $pids) {
        try {
            $proc = Get-Process -Id $pid -ErrorAction Stop
            Write-Host "  PID: $pid - $($proc.ProcessName)" -ForegroundColor Cyan
            Write-Host "    Killing process $pid..." -ForegroundColor Yellow
            Stop-Process -Id $pid -Force -ErrorAction Stop
            Write-Host "    [OK] Process $pid killed" -ForegroundColor Green
        } catch {
            Write-Host "    [WARN] Could not kill process $pid: $($_.Exception.Message)" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "No processes found listening on port 8000" -ForegroundColor Green
}

# Method 2: Fallback to netstat (for older PowerShell versions)
Write-Host "`nChecking with netstat (fallback)..." -ForegroundColor Yellow
$netstatProcesses = netstat -ano | findstr :8000 | findstr LISTENING

if ($netstatProcesses) {
    $netstatProcesses | ForEach-Object {
        if ($_ -match '\s+(\d+)$') {
            $pid = $matches[1]
            try {
                $proc = Get-Process -Id $pid -ErrorAction SilentlyContinue
                if ($proc) {
                    Write-Host "  Found additional PID: $pid - $($proc.ProcessName)" -ForegroundColor Cyan
                    Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                    Write-Host "    [OK] Process $pid killed" -ForegroundColor Green
                }
            } catch {
                Write-Host "    [WARN] Could not kill process $pid" -ForegroundColor Yellow
            }
        }
    }
}

Write-Host "`nWaiting 2 seconds for ports to be released..." -ForegroundColor Yellow
Start-Sleep -Seconds 2

Write-Host "`nVerifying port 8000 is free..." -ForegroundColor Yellow
$stillRunning = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Where-Object { $_.State -eq "Listen" }

if ($stillRunning) {
    Write-Host "[WARN] Some processes still running on port 8000:" -ForegroundColor Red
    $stillRunning | ForEach-Object {
        $pid = $_.OwningProcess
        try {
            $proc = Get-Process -Id $pid -ErrorAction SilentlyContinue
            Write-Host "  PID: $pid - $($proc.ProcessName)" -ForegroundColor Red
        } catch {
            Write-Host "  PID: $pid (process info unavailable)" -ForegroundColor Red
        }
    }
    Write-Host "`nYou may need to kill them manually or restart your computer." -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "[OK] Port 8000 is now free!" -ForegroundColor Green
    Write-Host "`nYou can now start api_server.py with: python api_server.py" -ForegroundColor Cyan
    exit 0
}


