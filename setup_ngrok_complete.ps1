# Complete ngrok Setup Script
# Verifies installation and helps configure ngrok

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "NGROK SETUP & VERIFICATION" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Step 1: Check if ngrok is installed
Write-Host "Step 1: Checking if ngrok is installed..." -ForegroundColor Yellow
$ngrokPath = Get-Command ngrok -ErrorAction SilentlyContinue

if ($ngrokPath) {
    Write-Host "  [OK] ngrok is installed" -ForegroundColor Green
    Write-Host "  Location: $($ngrokPath.Source)" -ForegroundColor Cyan
    
    # Check version
    try {
        $version = ngrok version 2>&1
        Write-Host "  Version: $version" -ForegroundColor Cyan
    } catch {
        Write-Host "  [WARN] Could not get version" -ForegroundColor Yellow
    }
} else {
    Write-Host "  [FAIL] ngrok is NOT installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "To install ngrok:" -ForegroundColor Yellow
    Write-Host "  1. Visit: https://ngrok.com/download" -ForegroundColor White
    Write-Host "  2. Sign up for free account" -ForegroundColor White
    Write-Host "  3. Download Windows version" -ForegroundColor White
    Write-Host "  4. Extract to folder (e.g., C:\ngrok)" -ForegroundColor White
    Write-Host "  5. Add to PATH or use full path" -ForegroundColor White
    Write-Host ""
    Write-Host "Or install via Chocolatey:" -ForegroundColor Yellow
    Write-Host "  choco install ngrok" -ForegroundColor White
    Write-Host ""
    exit 1
}

Write-Host ""

# Step 2: Check if auth token is configured
Write-Host "Step 2: Checking ngrok configuration..." -ForegroundColor Yellow
try {
    $configCheck = ngrok config check 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] ngrok is configured with auth token" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] ngrok auth token not configured!" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "To configure ngrok:" -ForegroundColor Yellow
        Write-Host "  1. Sign up: https://dashboard.ngrok.com/signup" -ForegroundColor White
        Write-Host "  2. Get token: https://dashboard.ngrok.com/get-started/your-authtoken" -ForegroundColor White
        Write-Host "  3. Run: ngrok config add-authtoken YOUR_TOKEN" -ForegroundColor White
        Write-Host ""
        Write-Host "Enter your ngrok auth token now (or press Enter to skip):" -ForegroundColor Cyan
        $token = Read-Host
        if ($token -and $token.Trim() -ne "") {
            try {
                ngrok config add-authtoken $token.Trim()
                Write-Host "  [OK] Auth token configured!" -ForegroundColor Green
            } catch {
                Write-Host "  [ERROR] Failed to configure token: $_" -ForegroundColor Red
            }
        } else {
            Write-Host "  [INFO] Skipped token configuration" -ForegroundColor Yellow
        }
    }
} catch {
    Write-Host "  [WARN] Could not check configuration: $_" -ForegroundColor Yellow
}

Write-Host ""

# Step 3: Check if servers are running
Write-Host "Step 3: Checking if servers are running..." -ForegroundColor Yellow
$port8000 = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Where-Object { $_.State -eq "Listen" }
$port8501 = Get-NetTCPConnection -LocalPort 8501 -ErrorAction SilentlyContinue | Where-Object { $_.State -eq "Listen" }

if ($port8000) {
    Write-Host "  [OK] Backend server running on port 8000" -ForegroundColor Green
} else {
    Write-Host "  [WARN] Backend server NOT running on port 8000" -ForegroundColor Yellow
    Write-Host "  Start with: python api_server.py" -ForegroundColor White
}

if ($port8501) {
    Write-Host "  [OK] Streamlit running on port 8501" -ForegroundColor Green
} else {
    Write-Host "  [WARN] Streamlit NOT running on port 8501" -ForegroundColor Yellow
    Write-Host "  Start with: cd frontend && streamlit run streamlit_app.py --server.address 0.0.0.0" -ForegroundColor White
}

Write-Host ""

# Step 4: Instructions
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "SETUP COMPLETE - NEXT STEPS" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

if ($port8000 -and $port8501) {
    Write-Host "[OK] Both servers are running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Now start ngrok:" -ForegroundColor Yellow
    Write-Host "  ngrok http 8501" -ForegroundColor White
    Write-Host ""
    Write-Host "Or use the batch file:" -ForegroundColor Yellow
    Write-Host "  .\start_ngrok.bat" -ForegroundColor White
    Write-Host ""
    Write-Host "ngrok will show an HTTPS URL like:" -ForegroundColor Cyan
    Write-Host "  https://abc123.ngrok-free.app" -ForegroundColor White
    Write-Host ""
    Write-Host "Use this URL on your mobile - camera will work!" -ForegroundColor Green
} else {
    Write-Host "[WARN] Servers are not running!" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Start servers first:" -ForegroundColor Yellow
    Write-Host "  Terminal 1: python api_server.py" -ForegroundColor White
    Write-Host "  Terminal 2: cd frontend && streamlit run streamlit_app.py --server.address 0.0.0.0" -ForegroundColor White
    Write-Host ""
    Write-Host "Then start ngrok:" -ForegroundColor Yellow
    Write-Host "  Terminal 3: ngrok http 8501" -ForegroundColor White
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan

