<#
  MKB TXK Jurnali — Windows xizmatlari sifatida 24/7 ishga tushirish (NSSM orqali).

  Nima qiladi:
    * "JurnalBackend"  — uvicorn (FastAPI), 127.0.0.1:8000, --reload SIZ (production)
    * "JurnalFrontend" — next start, 127.0.0.1:3000
    * Ikkalasi ham Windows ishga tushganda avtomatik yonadi, yiqilsa 5 soniyada qayta ishga tushadi,
      chiqishlari logs\ papkasiga yoziladi (10 MB dan oshsa aylanadi).

  Ishlatish (ADMINISTRATOR PowerShell, SERVERDA):
    1) Frontend build:    cd <loyiha>\frontend ; npm run build
    2) Baza sxemasi:      cd <loyiha>\backend  ; myenv\Scripts\alembic.exe upgrade head
    3) Testlar:           cd <loyiha>\backend  ; myenv\Scripts\python.exe tests\run_all.py
    4) Xizmatlar:         .\deploy\install-services.ps1 -Nssm "D:\nssm-2.24\nssm-2.24\win64\nssm.exe"

  Qayta o'rnatish xavfsiz: mavjud xizmat avval to'xtatilib o'chiriladi.
  Nginx /api/ -> 127.0.0.1:8000 va / -> 127.0.0.1:3000 ga proxy qilishi kerak.
#>
param(
    [string]$Nssm = "D:\nssm-2.24\nssm-2.24\win64\nssm.exe",
    [string]$ProjectDir = (Split-Path -Parent $PSScriptRoot),
    [int]$BackendPort = 8000,
    [int]$FrontendPort = 3000
)

$ErrorActionPreference = "Stop"

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Bu skriptni Administrator sifatida ishga tushiring."
}
if (-not (Test-Path $Nssm)) { throw "nssm.exe topilmadi: $Nssm" }

$backend  = Join-Path $ProjectDir "backend"
$frontend = Join-Path $ProjectDir "frontend"
$python   = Join-Path $backend "myenv\Scripts\python.exe"
$node     = (Get-Command node.exe -ErrorAction Stop).Source
$nextBin  = Join-Path $frontend "node_modules\next\dist\bin\next"
if (-not (Test-Path $nextBin)) { throw "Next.js topilmadi: $nextBin (frontend papkasida 'npm install' qiling)" }
$logs     = Join-Path $ProjectDir "logs"
New-Item -ItemType Directory -Force $logs | Out-Null

if (-not (Test-Path $python)) { throw "Python venv topilmadi: $python" }
if (-not (Test-Path (Join-Path $frontend ".next\BUILD_ID"))) { throw "Frontend build qilinmagan: avval 'npm run build'" }

function Install-JurnalService($name, $exe, $arguments, $dir) {
    $existing = Get-Service -Name $name -ErrorAction SilentlyContinue
    if ($existing) {
        Write-Host "• $name mavjud — qayta o'rnatilmoqda"
        & $Nssm stop $name | Out-Null
        & $Nssm remove $name confirm | Out-Null
    }
    & $Nssm install $name $exe $arguments | Out-Null
    & $Nssm set $name AppDirectory $dir | Out-Null
    & $Nssm set $name Start SERVICE_AUTO_START | Out-Null
    & $Nssm set $name AppExit Default Restart | Out-Null
    & $Nssm set $name AppRestartDelay 5000 | Out-Null
    & $Nssm set $name AppStdout (Join-Path $logs "$name.out.log") | Out-Null
    & $Nssm set $name AppStderr (Join-Path $logs "$name.err.log") | Out-Null
    & $Nssm set $name AppRotateFiles 1 | Out-Null
    & $Nssm set $name AppRotateOnline 1 | Out-Null
    & $Nssm set $name AppRotateBytes 10485760 | Out-Null
    & $Nssm set $name AppEnvironmentExtra "PYTHONIOENCODING=utf-8" "NODE_ENV=production" | Out-Null
    & $Nssm start $name | Out-Null
    Write-Host "✅ $name ishga tushdi"
}

# Backend: bitta worker (SQLite va ichki scheduler uchun to'g'ri tanlov)
Install-JurnalService "JurnalBackend" $python `
    "-m uvicorn app.main:app --host 127.0.0.1 --port $BackendPort --workers 1 --proxy-headers --forwarded-allow-ips 127.0.0.1" `
    $backend

# npm.cmd emas, to'g'ridan-to'g'ri node: xizmat to'xtatilganda jarayon to'g'ri yopiladi
Install-JurnalService "JurnalFrontend" $node "`"$nextBin`" start -H 127.0.0.1 -p $FrontendPort" $frontend

Start-Sleep -Seconds 8
try {
    $h = Invoke-RestMethod "http://127.0.0.1:$BackendPort/api/health" -TimeoutSec 10
    Write-Host "Health: status=$($h.status) database=$($h.database) scheduler=$($h.scheduler)"
} catch {
    Write-Warning "Backend health javob bermadi. Logni ko'ring: $logs\JurnalBackend.err.log va backend\logs\app.log"
}
