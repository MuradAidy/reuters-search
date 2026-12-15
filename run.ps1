$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Write-Host "Starting Reuters Search Engine..." -ForegroundColor Cyan

docker compose up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "Please start Docker Desktop." -ForegroundColor Red
    exit 1
}

Write-Host "Waiting for Elasticsearch..."

$ready = $false

for ($i = 0; $i -lt 60; $i++) {
    try {
        $response = Invoke-RestMethod "http://localhost:9200/reuters/_count" -TimeoutSec 3
        $ready = $true
        break
    }
    catch {
        Start-Sleep -Seconds 2
    }
}

if (-not $ready) {
    Write-Host "Elasticsearch is unavailable." -ForegroundColor Red
    exit 1
}

Write-Host "Indexed articles: $($response.count)" -ForegroundColor Green

if ($response.count -ne 21578) {
    Write-Host "Incomplete index!" -ForegroundColor Red
    exit 1
}

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    $python = (Get-Command python -ErrorAction Stop).Source
}

Write-Host "Starting FastAPI..." -ForegroundColor Cyan

$server = Start-Process -FilePath $python -ArgumentList "-m uvicorn reuters_search.api:app --host 127.0.0.1 --port 8000" -WorkingDirectory $PSScriptRoot -PassThru -NoNewWindow

for ($i = 0; $i -lt 60; $i++) {

    if ($server.HasExited) {
        Write-Host "FastAPI failed to start." -ForegroundColor Red
        exit 1
    }

    try {
        Invoke-RestMethod "http://localhost:8000/openapi.json" -TimeoutSec 3 | Out-Null

        Start-Process "http://localhost:8000/web/"

        Write-Host "Reuters Search is ready!" -ForegroundColor Green

        Wait-Process -Id $server.Id
        exit 0
    }
    catch {
        Start-Sleep -Seconds 2
    }
}

Stop-Process -Id $server.Id -ErrorAction SilentlyContinue
Write-Host "API startup timed out." -ForegroundColor Red
exit 1
