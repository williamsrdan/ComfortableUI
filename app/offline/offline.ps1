# ComfortableUI Offline: start ComfyUI (if needed) and open ComfortableUI without Claude.
$ErrorActionPreference = 'Continue'
foreach ($c in @((Join-Path $PSScriptRoot '..\common.ps1'), (Join-Path $PSScriptRoot '..\scripts\common.ps1'))) { if (Test-Path $c) { . $c; break } }
Add-Type -AssemblyName System.Windows.Forms
function Tell($msg) { [System.Windows.Forms.MessageBox]::Show($msg, 'ComfortableUI Offline') | Out-Null }

# 1. ComfyUI (the app keeps checking, so there's no need to wait for it here)
if (Get-Command Test-ComfyUp -ErrorAction SilentlyContinue) {
    if (-not (Test-ComfyUp)) { $cfg = Load-Cfg; [void](Start-Comfy (Find-Comfy $cfg)) }
}

# 2. A Python to run the helper: the one ComfortableUI noted (ComfyUI's own), then the usual places
$py = $null
$ptr = Join-Path $HOME '.comfortableui\config.json'
if (Test-Path $ptr) { try { $p = (Get-Content $ptr -Raw | ConvertFrom-Json).python; if ($p) { $p = $p -replace '/', '\'; $w = Join-Path (Split-Path $p) 'pythonw.exe'; if (Test-Path $w) { $py = $w } elseif (Test-Path $p) { $py = $p } } } catch {} }
if (-not $py) {
    foreach ($c in @("$HOME\Documents\ComfyUI\.venv\Scripts\pythonw.exe", "$HOME\ComfyUI\.venv\Scripts\pythonw.exe", "$env:LOCALAPPDATA\Programs\@comfyorgcomfyui-electron\resources\ComfyUI\.venv\Scripts\pythonw.exe")) { if (Test-Path $c) { $py = $c; break } }
}
if (-not $py) { foreach ($n in @('pythonw.exe', 'pyw.exe', 'python.exe', 'py.exe')) { $g = Get-Command $n -ErrorAction SilentlyContinue; if ($g) { $py = $g.Source; break } } }
if (-not $py) {
    Tell "ComfortableUI Offline needs Python, and couldn't find ComfyUI's.`n`nOpen ComfortableUI once in the Claude app (it notes where ComfyUI's Python is), or install Python from python.org."
    exit 1
}

# 3. The helper opens the ComfortableUI window itself
$helper = Join-Path $PSScriptRoot 'cui_offline.py'
$argv = @('"' + $helper + '"')
if ((Split-Path $py -Leaf) -eq 'py.exe' -or (Split-Path $py -Leaf) -eq 'pyw.exe') { $argv = @('-3') + $argv }
Start-Process -FilePath $py -ArgumentList $argv -WorkingDirectory $PSScriptRoot -WindowStyle Hidden
