# Shared helpers for the ComfortableUI setup and launcher (Windows PowerShell 5.1 or newer)
$CuiHome = Join-Path $env:LOCALAPPDATA 'ComfortableUI'
$CuiCfg  = Join-Path $CuiHome 'launcher.json'

function Say($text, $color = 'Gray') { Write-Host $text -ForegroundColor $color }
function Step($n, $text) { Write-Host ''; Write-Host "[$n] $text" -ForegroundColor Cyan }

function Load-Cfg {
    if (Test-Path $CuiCfg) { try { return Get-Content $CuiCfg -Raw | ConvertFrom-Json } catch {} }
    return [pscustomobject]@{ comfyStart = '' }
}
function Save-Cfg($cfg) {
    New-Item -ItemType Directory -Force -Path $CuiHome | Out-Null
    $cfg | ConvertTo-Json | Set-Content -Path $CuiCfg -Encoding UTF8
}

# Apps in the Start menu (works for normal installs and Store apps)
function Find-StartApp($name) {
    # Windows' own lookup by name; only the matching shortcut comes back
    try { return Get-StartApps -Name $name | Where-Object { $_.Name -eq $name -or $_.Name -like ($name + ' *') } | Select-Object -First 1 } catch { return $null }
}
function Start-StartApp($app) { if ($app) { Start-Process ('shell:AppsFolder\' + $app.AppID); return $true }; return $false }

function Test-ComfyUp {
    try {
        $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 -Uri 'http://127.0.0.1:8188/system_stats'
        return ($r.StatusCode -eq 200)
    } catch { return $false }
}

# Comfy Desktop (the new name of ComfyUI's app), the older ComfyUI app, or the start file the person picked.
# Looks only for those two names, in the Start menu and their default install folders. Nothing else on the PC is listed.
function Find-Comfy($cfg) {
    if ($cfg.comfyStart -and (Test-Path $cfg.comfyStart)) { return @{ kind = 'file'; path = $cfg.comfyStart } }
    foreach ($n in @('Comfy Desktop', 'ComfyUI')) {
        $app = Find-StartApp $n
        if ($app) { return @{ kind = 'app'; app = $app } }
    }
    foreach ($p in @("$env:LOCALAPPDATA\Programs\Comfy Desktop\Comfy Desktop.exe", "$env:ProgramFiles\Comfy Desktop\Comfy Desktop.exe",
                     "$env:LOCALAPPDATA\Programs\@comfyorgcomfyui-electron\ComfyUI.exe", "$env:LOCALAPPDATA\Programs\ComfyUI\ComfyUI.exe", "$env:ProgramFiles\ComfyUI\ComfyUI.exe")) {
        if (Test-Path $p) { return @{ kind = 'file'; path = $p } }
    }
    return $null
}
# Is ComfyUI's app already open (even if no Build is chosen yet)? Asks only about those two program names.
function Test-ComfyRunning {
    return [bool](Get-Process -Name 'Comfy Desktop', 'ComfyUI' -ErrorAction SilentlyContinue)
}
function Start-Comfy($found) {
    if (-not $found) { return $false }
    if (Test-ComfyRunning) { return $true }
    if ($found.kind -eq 'app') { return Start-StartApp $found.app }
    $dir = Split-Path -Parent $found.path
    # started in its own window, so its log messages don't fill this one
    if ($found.path -match '\.(bat|cmd)$') { Start-Process -FilePath 'cmd.exe' -ArgumentList '/c', ('"' + $found.path + '"') -WorkingDirectory $dir }
    else { Start-Process -FilePath $found.path -WorkingDirectory $dir -WindowStyle Normal }
    return $true
}
function Wait-Comfy($seconds = 240) {
    Write-Host '    In the ComfyUI window, open a Build (click "Desktop" or your Cloud build).' -ForegroundColor Yellow
    Write-Host '    ComfyUI only answers once a Build is open.' -ForegroundColor Yellow
    Write-Host -NoNewline '    Waiting for ComfyUI to be ready'
    $t = 0
    while ($t -lt $seconds) {
        if (Test-ComfyUp) { Write-Host ''; return $true }
        Start-Sleep -Seconds 3; $t += 3; Write-Host -NoNewline '.'
    }
    Write-Host ''
    return $false
}

function Find-Claude { return (Find-StartApp 'Claude') }
function Test-ClaudeRunning { return [bool](Get-Process -Name 'claude' -ErrorAction SilentlyContinue) }

function Find-CuiApp { return (Find-StartApp 'ComfortableUI') }

function Pick-File($title) {
    Add-Type -AssemblyName System.Windows.Forms
    $d = New-Object System.Windows.Forms.OpenFileDialog
    $d.Title = $title
    $d.Filter = 'Programs and scripts (*.exe;*.bat;*.cmd;*.lnk)|*.exe;*.bat;*.cmd;*.lnk|All files (*.*)|*.*'
    if ($d.ShowDialog() -eq 'OK') { return $d.FileName }
    return $null
}
