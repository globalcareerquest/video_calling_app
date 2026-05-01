# Find ngrok installation on system

Write-Host "Searching for ngrok.exe..." -ForegroundColor Yellow
Write-Host ""

# Common locations
$searchPaths = @(
    "C:\ngrok",
    "C:\Tools\ngrok",
    "$env:USERPROFILE\ngrok",
    "$env:USERPROFILE\Downloads",
    "$env:LOCALAPPDATA",
    "C:\Program Files",
    "C:\Program Files (x86)"
)

$found = $false

foreach ($path in $searchPaths) {
    if (Test-Path $path) {
        $ngrok = Get-ChildItem -Path $path -Filter "ngrok.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($ngrok) {
            Write-Host "[FOUND] ngrok.exe at:" -ForegroundColor Green
            Write-Host "  $($ngrok.FullName)" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "To use ngrok, run:" -ForegroundColor Yellow
            Write-Host "  `"$($ngrok.FullName)`" http 8501" -ForegroundColor White
            Write-Host ""
            Write-Host "Or add to PATH:" -ForegroundColor Yellow
            Write-Host "  Add this folder to PATH: $($ngrok.DirectoryName)" -ForegroundColor White
            $found = $true
            break
        }
    }
}

if (-not $found) {
    Write-Host "[NOT FOUND] ngrok.exe not found in common locations" -ForegroundColor Red
    Write-Host ""
    Write-Host "Searching entire C: drive (this may take a while)..." -ForegroundColor Yellow
    Write-Host ""
    
    $ngrok = Get-ChildItem -Path "C:\" -Filter "ngrok.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($ngrok) {
        Write-Host "[FOUND] ngrok.exe at:" -ForegroundColor Green
        Write-Host "  $($ngrok.FullName)" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "To use ngrok, run:" -ForegroundColor Yellow
        Write-Host "  `"$($ngrok.FullName)`" http 8501" -ForegroundColor White
    } else {
        Write-Host "[NOT FOUND] ngrok is not installed" -ForegroundColor Red
        Write-Host ""
        Write-Host "Download from: https://ngrok.com/download" -ForegroundColor Yellow
    }
}

Write-Host ""

