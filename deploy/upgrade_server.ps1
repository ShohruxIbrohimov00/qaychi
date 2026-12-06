<#
  MKB TXK Jurnali - server bazasini yangi versiyaga o'tkazish (2026-11-23, server nusxasida sinalgan).

  Nima qiladi (har qadamda xato bo'lsa DARHOL to'xtaydi):
    1) JurnalBackend xizmatini to'xtatadi (baza to'liq diskka yoziladi)
    2) app.db (+ -wal, -shm) zaxirasini oladi:  <BackendDir>\backups\before_upgrade_<sana>\
    3) Eski muvaffaqiyatsiz migratsiyadan qolgan _alembic_tmp_machines jadvalini o'chiradi
    4) Noma'lum '360827986822' migratsiya belgisini 'ed7862ae73a9' ga to'g'rilaydi (sxema aynan shunga mos)
    5) alembic upgrade head
    6) Ma'lumot skriptlari (tartib muhim): migrate_consumables, merge_consumables, fix_reglament_models,
       fix_stale_rejected, backfill_shift_links
    7) Reglament + ehtiyot qismlar + sabablar importi (catalog_export.json)
    8) normalize_txk_cycles
    9) Xizmatni yoqadi va /api/health ni tekshiradi

  OLDIN: yangi backend kodi va kutubxonalar o'rnatilgan bo'lishi kerak (SERVERGA_QOYISH.md, 2-3 qadam).

  Ishlatish (ADMINISTRATOR PowerShell):
    .\upgrade_server.ps1 -BackendDir "D:\server\www\jurnalbackend" -CatalogFile "D:\server\www\jurnalbackend\catalog_export.json"
    .\upgrade_server.ps1 -BackendDir "D:\server\www\jurnalbackend" -DryRun     # faqat ko'rsatadi, bazaga yozmaydi

  Orqaga qaytish: xizmatni to'xtating, zaxiradagi app.db* fayllarni joyiga ko'chiring, eski kodni qaytaring.
#>
param(
    [Parameter(Mandatory = $true)][string]$BackendDir,
    [string]$CatalogFile = "",
    [string]$ServiceName = "JurnalBackend",
    [int]$Port = 8000,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"

$python  = Join-Path $BackendDir "myenv\Scripts\python.exe"
$alembic = Join-Path $BackendDir "myenv\Scripts\alembic.exe"
$db      = Join-Path $BackendDir "app.db"
if (-not $CatalogFile) { $CatalogFile = Join-Path $BackendDir "catalog_export.json" }

foreach ($p in @($python, $alembic, $db, $CatalogFile)) {
    if (-not (Test-Path $p)) { throw "Topilmadi: $p" }
}

function Invoke-Step([string]$title, [scriptblock]$block) {
    Write-Host ""
    Write-Host "=== $title" -ForegroundColor Cyan
    # PowerShell 5.1: native dasturlarning stderr dagi INFO xabarlari xato deb hisoblanmasin
    $old = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { & $block } finally { $ErrorActionPreference = $old }
    if ($LASTEXITCODE -ne 0) { throw "XATO: '$title' muvaffaqiyatsiz (kod $LASTEXITCODE). Baza zaxirasi: $backupDir" }
}

function Get-AlembicCurrent {
    $old = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { return (& $alembic current 2>&1 | ForEach-Object { "$_" } | Out-String) }
    finally { $ErrorActionPreference = $old }
}

Set-Location $BackendDir

# 1) Xizmatni to'xtatish
$svc = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
if ($svc -and $svc.Status -ne "Stopped") {
    Write-Host "Xizmat to'xtatilmoqda: $ServiceName"
    Stop-Service $ServiceName
    Start-Sleep -Seconds 3
}

# 2) Zaxira
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = Join-Path $BackendDir "backups\before_upgrade_$stamp"
New-Item -ItemType Directory -Force $backupDir | Out-Null
foreach ($f in @("app.db", "app.db-wal", "app.db-shm")) {
    $src = Join-Path $BackendDir $f
    if (Test-Path $src) { Copy-Item $src $backupDir }
}
Write-Host "Zaxira olindi: $backupDir" -ForegroundColor Green

$apply = @()
if (-not $DryRun) { $apply = @("--apply") }

if ($DryRun) {
    Write-Host ""
    Write-Host "DRY-RUN: zaxira NUSXASIDA ishlaymiz, asl bazaga tegilmaydi." -ForegroundColor Yellow
    $dryDb = Join-Path $backupDir "dryrun.db"
    Copy-Item (Join-Path $backupDir "app.db") $dryDb
    foreach ($f in @("app.db-wal", "app.db-shm")) {
        $w = Join-Path $backupDir $f
        if (Test-Path $w) { Copy-Item $w ($dryDb + $f.Substring(6)) }
    }
    $env:DATABASE_URL = "sqlite:///" + ($dryDb -replace "\\", "/")
    $apply = @("--apply")       # nusxaga yozamiz — natijani to'liq ko'rish uchun
}

try {
# 3) Qolib ketgan vaqtinchalik jadval
Invoke-Step "Vaqtinchalik jadvalni tozalash" {
    & $python -c "import os,sqlite3; u=os.environ.get('DATABASE_URL','sqlite:///./app.db').replace('sqlite:///',''); c=sqlite3.connect(u); c.execute('DROP TABLE IF EXISTS _alembic_tmp_machines'); c.commit(); print('ok', u)"
}

# 4) Migratsiya belgisi
$current = Get-AlembicCurrent
Write-Host "Hozirgi versiya: $current"
if ($current -match "360827986822" -or $current -match "Can't locate revision") {
    Invoke-Step "Migratsiya belgisini to'g'rilash (360827986822 -> ed7862ae73a9)" {
        & $alembic stamp --purge ed7862ae73a9
    }
}

# 5) Sxema
Invoke-Step "alembic upgrade head" { & $alembic upgrade head }
$current = Get-AlembicCurrent
if ($current -notmatch "\(head\)") { throw "Migratsiyadan keyin versiya head emas: $current" }

# 6) Ma'lumot skriptlari
foreach ($s in @("migrate_consumables", "merge_consumables", "fix_reglament_models", "fix_stale_rejected", "backfill_shift_links")) {
    Invoke-Step "scripts\$s.py" { & $python (Join-Path $BackendDir "scripts\$s.py") @apply }
}

# 7) Katalog importi
Invoke-Step "Reglament va ehtiyot qismlar importi" {
    & $python (Join-Path $BackendDir "scripts\import_catalog.py") $CatalogFile @apply
}

# 8) TXK jadvali
Invoke-Step "scripts\normalize_txk_cycles.py" { & $python (Join-Path $BackendDir "scripts\normalize_txk_cycles.py") @apply }

Invoke-Step "Baza butunligi" {
    & $python -c "import os,sqlite3; u=os.environ.get('DATABASE_URL','sqlite:///./app.db').replace('sqlite:///',''); c=sqlite3.connect(u); r=c.execute('pragma integrity_check').fetchone()[0]; f=c.execute('pragma foreign_key_check').fetchall(); print('integrity:', r, '| FK xatolari:', len(f)); raise SystemExit(0 if r=='ok' and not f else 1)"
}

} finally {
    if ($DryRun) {
        Remove-Item Env:\DATABASE_URL -ErrorAction SilentlyContinue
        if ($svc) { Start-Service $ServiceName }
        Write-Host ""
        Write-Host "DRY-RUN tugadi. Asl bazaga tegilmadi, xizmat qayta yoqildi." -ForegroundColor Green
    }
}
if ($DryRun) { return }

# 9) Yoqish va tekshirish
if ($svc) {
    Start-Service $ServiceName
    Start-Sleep -Seconds 6
    try {
        $h = Invoke-RestMethod "http://127.0.0.1:$Port/api/health" -TimeoutSec 15
        Write-Host "Health: status=$($h.status) database=$($h.database) scheduler=$($h.scheduler)" -ForegroundColor Green
    } catch {
        Write-Warning "Backend javob bermadi. Logni ko'ring: $BackendDir\logs\app.log"
    }
}
Write-Host ""
Write-Host "TAYYOR. Zaxira: $backupDir" -ForegroundColor Green
