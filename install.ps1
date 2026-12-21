param(
    [ValidateSet("free", "pro", "both")]
    [string]$Edition = "both",
    [ValidateSet("claude", "codex", "agents", "opencode", "hermes", "all")]
    [string]$Target = "claude",
    [string]$Workspace = "",
    [switch]$SkipDeps,
    [switch]$IncludeWhisper,
    [switch]$InstallSystem,
    [switch]$VpsMode
)

$ErrorActionPreference = "Stop"
$PluginRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Workspace) {
    $Workspace = (Get-Location).Path
}

$editions = switch ($Edition) {
    "free" { @("animasi-studio-free") }
    "pro"  { @("animasi-studio-pro") }
    "both" { @("animasi-studio-free", "animasi-studio-pro") }
}

$targetDirs = @()
switch ($Target) {
    "claude"   { $targetDirs += (Join-Path $Workspace ".claude\skills") }
    "codex"    { $targetDirs += (Join-Path $Workspace ".codex\skills") }
    "agents"   { $targetDirs += (Join-Path $Workspace ".agents\skills") }
    "opencode" { $targetDirs += (Join-Path $Workspace ".opencode\skills") }
    "hermes"   { $targetDirs += (Join-Path $Workspace ".hermes\skills") }
    "all" {
        $targetDirs += (Join-Path $Workspace ".claude\skills")
        $targetDirs += (Join-Path $Workspace ".codex\skills")
        $targetDirs += (Join-Path $Workspace ".agents\skills")
        $targetDirs += (Join-Path $Workspace ".opencode\skills")
        $targetDirs += (Join-Path $Workspace ".hermes\skills")
    }
}

foreach ($dir in $targetDirs) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    foreach ($ed in $editions) {
        $src = Join-Path $PluginRoot $ed
        $dst = Join-Path $dir $ed
        if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
        Copy-Item -Recurse -Force -Path $src -Destination $dst

        # Salin shared/ dan adapters-sdk/ ke dalam folder ter-install agar portabel (nol broken link)
        $dstShared = Join-Path $dst "shared"
        $dstSdk = Join-Path $dst "adapters-sdk"
        Copy-Item -Recurse -Force -Path (Join-Path $PluginRoot "shared") -Destination $dstShared
        Copy-Item -Recurse -Force -Path (Join-Path $PluginRoot "adapters-sdk") -Destination $dstSdk

        # Bersihkan __pycache__ jika ikut tersalin
        Get-ChildItem -Path $dst -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
            Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

        # Sesuaikan referensi relatif '../shared/' -> 'shared/' HANYA di salinan ter-install
        Get-ChildItem -Path $dst -Recurse -File | Where-Object {
            ($_.Extension -in @(".md", ".json")) -and ($_.FullName -notlike "*\shared\*")
        } | ForEach-Object {
            $content = [System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::UTF8)
            $updated = $content.Replace("../shared/", "shared/")
            if ($updated -ne $content) {
                [System.IO.File]::WriteAllText($_.FullName, $updated, [System.Text.Encoding]::UTF8)
            }
        }

        Write-Host "[OK] Installed $ed (portabel + shared/ + adapters-sdk/) -> $dst" -ForegroundColor Green
    }
}

# Cek & install otomatis modul Python (PIL, numpy, scipy, faster_whisper) bila belum terpasang
if (-not $SkipDeps) {
    $pyCmd = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pyCmd) { $pyCmd = Get-Command py -ErrorAction SilentlyContinue }

    if ($pyCmd) {
        Write-Host "`n[DEP] Memeriksa & memasang modul Python yang belum terpasang..." -ForegroundColor Cyan
        $bootstrap = Join-Path $PluginRoot "shared\scripts\bootstrap-deps.py"
        $bootArgs = @($bootstrap, "--tier", $Edition)
        if ($IncludeWhisper) { $bootArgs += "--include-whisper" }
        if ($InstallSystem)  { $bootArgs += "--install-system" }
        if ($VpsMode)        { $bootArgs += "--vps-mode" }
        & $pyCmd.Source @bootArgs
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[PERINGATAN] Sebagian modul Python belum berhasil dipasang (exit $LASTEXITCODE). Plugin tetap terpasang." -ForegroundColor Yellow
        }

        Write-Host "`n[ENV] Ringkasan kesiapan alat lokal:" -ForegroundColor Cyan
        & $pyCmd.Source (Join-Path $PluginRoot "shared\scripts\check-env.py")
    } else {
        Write-Host "`n[PERINGATAN] Python tidak ditemukan di PATH. Pasang Python 3.10+ lalu jalankan:" -ForegroundColor Yellow
        Write-Host "  python `"$PluginRoot\shared\scripts\bootstrap-deps.py`" --tier $Edition"
    }
} else {
    Write-Host "`n[DEP] Dilewati (-SkipDeps)." -ForegroundColor Yellow
}

Write-Host "`nSelesai! Restart sesi Claude Code / Codex / Gemini / OpenCode / Hermes agar skill terbaca." -ForegroundColor Cyan
Write-Host "Opsi marketplace lokal Claude Code:" -ForegroundColor Yellow
Write-Host "  claude plugin marketplace add `"$PluginRoot`""
