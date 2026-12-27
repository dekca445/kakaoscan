param([int]$Port = 8501)
$projectRoot = $PSScriptRoot
$pythonPath = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw 'Environment belum tersedia. Ikuti langkah instalasi pada README.md.'
}
Push-Location -LiteralPath $projectRoot
try {
    & $pythonPath -m streamlit run app.py --server.address=127.0.0.1 --server.port=$Port
} finally {
    Pop-Location
}
