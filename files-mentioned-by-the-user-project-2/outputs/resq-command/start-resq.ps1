$project = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:PORT = "5001"
& "$project\.venv-resq\Scripts\python.exe" "$project\run.py"
