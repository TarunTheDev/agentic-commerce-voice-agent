# PowerShell script to run the E-commerce Voice Agent
# This script will restart the agent if it crashes

$ErrorActionPreference = "Continue"
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $scriptPath "backend\src"
$pythonPath = Join-Path $scriptPath ".venv\Scripts\python.exe"
$agentPath = Join-Path $backendPath "agent.py"

Write-Host "Starting E-commerce Voice Agent..." -ForegroundColor Green
Write-Host "Press Ctrl+C to stop." -ForegroundColor Yellow
Write-Host ""

# Keep the agent running
while ($true) {
    try {
        Set-Location $backendPath
        $process = Start-Process -FilePath $pythonPath -ArgumentList "$agentPath dev --no-reload" -NoNewWindow -PassThru -Wait
        
        Write-Host ""
        Write-Host "Agent exited with code $($process.ExitCode). Restarting in 3 seconds..." -ForegroundColor Yellow
    }
    catch {
        Write-Host "Error: $_" -ForegroundColor Red
    }
    Start-Sleep -Seconds 3
}
