$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$python = '..\.venv\Scripts\python.exe'
& $python manage.py migrate --noinput
if ($LASTEXITCODE) {exit $LASTEXITCODE}
& $python manage.py create_demo
if ($LASTEXITCODE) {exit $LASTEXITCODE}
& $python manage.py runserver 127.0.0.1:8011 --noreload
