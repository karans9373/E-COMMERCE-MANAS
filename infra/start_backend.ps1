if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
  Write-Error "Virtual environment not found. Run infra\\setup_windows.ps1 first."
  exit 1
}

if (-not (Test-Path ".\.env")) {
  Copy-Item ".\.env.example" ".\.env"
}

& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
