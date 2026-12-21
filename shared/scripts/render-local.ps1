param(
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path "render-bundle.json")) {
    Write-Error "render-bundle.json tidak ditemukan. Jalankan skrip ini dari dalam folder proyek hasil ekstrak."
    exit 1
}

if (-not (Test-Path "render-bundle.sha256")) {
    Write-Error "render-bundle.sha256 tidak ditemukan. Bundle tidak terverifikasi."
    exit 1
}

# 1. Verifikasi integritas SHA-256 (dan HMAC bila ada) sebelum mengeksekusi perintah apa pun
$manifestBytes = [System.IO.File]::ReadAllBytes((Resolve-Path "render-bundle.json").Path)
$sha = [System.Security.Cryptography.SHA256]::Create()
$actualSha = ($sha.ComputeHash($manifestBytes) | ForEach-Object { $_.ToString("x2") }) -join ""
$sidecarLines = Get-Content "render-bundle.sha256"
$expectedSha = ""
$expectedHmac = ""
foreach ($ln in $sidecarLines) {
    $t = $ln.Trim()
    if ($t.StartsWith("sha256:")) { $expectedSha = $t.Substring(7).Trim() }
    elseif ($t.StartsWith("hmac-sha256:")) { $expectedHmac = $t.Substring(12).Trim() }
    elseif ($t -and -not $expectedSha) { $expectedSha = ($t -split "\s+")[0] }
}
if (-not $expectedSha -or ($actualSha.ToLower() -ne $expectedSha.ToLower())) {
    Write-Error "SHA-256 render-bundle.json TIDAK COCOK. Eksekusi dibatalkan."
    exit 1
}
if ($expectedHmac) {
    $hmacKey = $env:ANIMASI_BUNDLE_HMAC_KEY
    if (-not $hmacKey) {
        Write-Error "Set environment variable ANIMASI_BUNDLE_HMAC_KEY untuk memverifikasi tanda tangan HMAC."
        exit 1
    }
    $hmac = New-Object System.Security.Cryptography.HMACSHA256
    $hmac.Key = [System.Text.Encoding]::UTF8.GetBytes($hmacKey)
    $actualHmac = ($hmac.ComputeHash($manifestBytes) | ForEach-Object { $_.ToString("x2") }) -join ""
    if ($actualHmac.ToLower() -ne $expectedHmac.ToLower()) {
        Write-Error "HMAC render-bundle.json TIDAK COCOK. Eksekusi dibatalkan."
        exit 1
    }
}

$manifest = ([System.Text.Encoding]::UTF8.GetString($manifestBytes)) | ConvertFrom-Json
Write-Host "=== ANIMASI STUDIO — RENDER LOKAL (WINDOWS) ===" -ForegroundColor Cyan
Write-Host "Proyek   : $($manifest.project_name)"
Write-Host "Engine   : $($manifest.engine)"
Write-Host "Target   : $($manifest.output_expectation.resolution) @ $($manifest.output_expectation.target_fps) fps"

# 2. Cek kebutuhan alat
$missing = @()
if ($manifest.requirements.node -and -not (Get-Command node -ErrorAction SilentlyContinue)) { $missing += "node" }
if ($manifest.requirements.python -and -not (Get-Command python -ErrorAction SilentlyContinue)) { $missing += "python" }
if ($manifest.requirements.ffmpeg -and -not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { $missing += "ffmpeg" }
if ($manifest.requirements.blender) {
    $blenderCmd = Get-Command blender -ErrorAction SilentlyContinue
    if (-not $blenderCmd) {
        $found = Get-ChildItem "C:\Program Files\Blender Foundation\Blender*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
        if ($found) {
            $env:Path = "$($found.DirectoryName);$env:Path"
            Write-Host "Blender ditemukan: $($found.FullName)" -ForegroundColor Green
        } else {
            $missing += "blender"
        }
    }
}

if ($missing.Count -gt 0) {
    Write-Host "ALAT BELUM TERPASANG: $($missing -join ', ')" -ForegroundColor Red
    Write-Host "Silakan pasang alat yang kurang lalu jalankan ulang .\render-local.ps1"
    exit 1
}

# 3. Cek & install otomatis modul Python bila bundle membutuhkan Python
if ($manifest.requirements.python -and (Test-Path "bootstrap-deps.py")) {
    if ($DryRun) {
        Write-Host "`n[DEP] (Dry-Run) Cek modul Python via bootstrap-deps.py:" -ForegroundColor Yellow
        python .\bootstrap-deps.py --tier both --check-only
        if ($LASTEXITCODE -ne 0) { Write-Host "  (Saat render penuh, modul yang kurang akan dipasang otomatis.)" -ForegroundColor DarkYellow }
    } else {
        Write-Host "`n[DEP] Memastikan modul Python terpasang..." -ForegroundColor Yellow
        python .\bootstrap-deps.py --tier both
    }
}

# 4. Eksekusi aman tanpa Invoke-Expression (allowlist executable + penanganan open_html)
$allowedBins = @("python", "python3", "node", "npm", "npx", "blender", "ffmpeg")

Write-Host "`n[Langkah Render]" -ForegroundColor Yellow
foreach ($step in $manifest.render_steps.windows) {
    $tokens = @([regex]::Matches($step, '(?:"([^"]*)"|\S+)') | ForEach-Object {
        if ($_.Groups[1].Success) { $_.Groups[1].Value } else { $_.Value }
    })
    if ($tokens.Count -eq 0) { continue }
    $exe = $tokens[0]
    $argList = @()
    if ($tokens.Count -gt 1) { $argList = $tokens[1..($tokens.Count - 1)] }

    if ($exe -eq "open_html") {
        $htmlTarget = if ($argList.Count -gt 0) { $argList[0] } else { "index.html" }
        Write-Host "  > Start-Process $htmlTarget (preview offline HTML5 Canvas)"
        if (-not $DryRun) {
            if (-not (Test-Path $htmlTarget)) {
                Write-Host "GAGAL: file HTML tidak ditemukan: $htmlTarget" -ForegroundColor Red
                exit 1
            }
            Start-Process -FilePath (Resolve-Path $htmlTarget).Path
        }
        continue
    }

    if ($allowedBins -notcontains $exe) {
        Write-Host "DIBLOKIR (bukan executable allowlist): $exe" -ForegroundColor Red
        exit 1
    }

    Write-Host "  > $exe $($argList -join ' ')"
    if (-not $DryRun) {
        & $exe @argList
        if ($LASTEXITCODE -ne 0) {
            Write-Host "GAGAL pada langkah: $exe (exit $LASTEXITCODE)" -ForegroundColor Red
            exit $LASTEXITCODE
        }
    }
}

if ($DryRun) {
    Write-Host "`n[DRY-RUN SELESAI] Tidak ada perintah render yang dijalankan." -ForegroundColor Cyan
} else {
    Write-Host "`n[RENDER LOKAL SELESAI] Periksa hasil di folder: $($manifest.output_expectation.output_dir)" -ForegroundColor Green
}
