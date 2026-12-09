$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
if (!(Test-Path .env)) { Copy-Item .env.example .env; Write-Host 'Edit .env before database migration.' }
Push-Location backend
uv lock
uv sync
uv run python -m app.cli generate-keys
Write-Host 'After configuring DATABASE_URL run: uv run alembic upgrade head'
Pop-Location
Push-Location frontend
npm install
Write-Host 'Frontend: npm run dev'
Pop-Location
