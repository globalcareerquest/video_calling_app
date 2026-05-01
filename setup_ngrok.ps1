# Setup ngrok for HTTPS Camera Access
# This script helps you set up ngrok for mobile camera testing

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "NGROK SETUP FOR MOBILE CAMERA ACCESS" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

# Check if ngrok is installed
Write-Host "Checking if ngrok is installed..." -ForegroundColor Yellow
$ngrokInstalled = Get-Command ngrok -ErrorAction SilentlyContinue

if (-not $ngrokInstalled) {
    Write-Host "[WARN] ngrok is not installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "To install ngrok:" -ForegroundColor Yellow
    Write-Host "1. Visit: https://ngrok.com/download" -ForegroundColor White
    Write-Host "2. Sign up for free account" -ForegroundColor White
    Write-Host "3. Download ngrok for Windows" -ForegroundColor White
    Write-Host "4. Extract to a folder" -ForegroundColor White
    Write-Host "5. Add to PATH or use full path" -ForegroundColor White
    Write-Host ""
    Write-Host "Or install via Chocolatey:" -ForegroundColor Yellow
    Write-Host "  choco install ngrok" -ForegroundColor White
    Write-Host ""
    Write-Host "After installing, run this script again." -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "[OK] ngrok is installed" -ForegroundColor Green
    $ngrokVersion = ngrok version
    Write-Host "  Version: $ngrokVersion" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "SETUP INSTRUCTIONS" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

Write-Host "Step 1: Get ngrok Auth Token" -ForegroundColor Yellow
Write-Host "  1. Sign up at: https://dashboard.ngrok.com/signup" -ForegroundColor White
Write-Host "  2. Go to: https://dashboard.ngrok.com/get-started/your-authtoken" -ForegroundColor White
Write-Host "  3. Copy your authtoken" -ForegroundColor White
Write-Host ""
Write-Host "Step 2: Configure ngrok" -ForegroundColor Yellow
Write-Host "  Run: ngrok config add-authtoken YOUR_TOKEN_HERE" -ForegroundColor White
Write-Host ""
Write-Host "Step 3: Start Your Servers" -ForegroundColor Yellow
Write-Host "  Terminal 1: python api_server.py" -ForegroundColor White
Write-Host "  Terminal 2: cd frontend && streamlit run streamlit_app.py --server.address 0.0.0.0" -ForegroundColor White
Write-Host ""
Write-Host "Step 4: Start ngrok" -ForegroundColor Yellow
Write-Host "  Terminal 3: ngrok http 8501" -ForegroundColor White
Write-Host ""
Write-Host "Step 5: Use HTTPS URL on Mobile" -ForegroundColor Yellow
Write-Host "  ngrok will show: https://abc123.ngrok-free.app" -ForegroundColor White
Write-Host "  Open this URL on mobile → Camera will work!" -ForegroundColor White
Write-Host ""

# Check if authtoken is configured
Write-Host "Checking ngrok configuration..." -ForegroundColor Yellow
$ngrokConfig = $env:USERPROFILE + "\.ngrok2\ngrok.yml"
if (Test-Path $ngrokConfig) {
    Write-Host "[OK] ngrok config file exists" -ForegroundColor Green
} else {
    Write-Host "[INFO] ngrok config not found - you need to add authtoken" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "QUICK START" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""
Write-Host "After setup, to start ngrok:" -ForegroundColor Yellow
Write-Host "  ngrok http 8501" -ForegroundColor White
Write-Host ""
Write-Host "Then use the HTTPS URL on mobile for camera access!" -ForegroundColor Green
Write-Host ""

