# Windows Packaging

## Backend EXE

Use PyInstaller:

```bash
pip install pyinstaller
pyinstaller --name ai-trading-backend --onefile backend/run_backend.py
```

## Frontend Distribution

- Build static assets with `npm run build`
- Serve from FastAPI, or wrap in Electron/Tauri for desktop distribution

## Operational Notes

- Run Redis and PostgreSQL locally or via Docker Desktop
- Store `.env` outside shared directories when possible
- Use Windows Credential Manager or a dedicated secrets store for production
