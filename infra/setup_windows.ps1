Write-Host "Creating Python virtual environment..."
py -3.12 -m venv .venv

Write-Host "Activating virtual environment and installing backend dependencies..."
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt

Write-Host "Installing frontend dependencies..."
Push-Location .\frontend
npm install
Pop-Location

Write-Host "Setup complete. Copy .env.example to .env and start services."
