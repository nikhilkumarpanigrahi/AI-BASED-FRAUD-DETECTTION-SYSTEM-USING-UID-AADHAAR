# Activates the venv if it exists and starts the Flask app in minimal mode
$venvPath = Join-Path $PSScriptRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $venvPath) {
    Write-Host "Activating virtualenv..."
    & $venvPath
} else {
    Write-Host "No virtualenv found at $venvPath - running system Python"
}

Write-Host "Starting Flask app on http://127.0.0.1:5000"
# Use python -m to avoid depending on FLASK_APP env
python -u app.py
