# ComfortableUI setup: checks for ComfyUI and Claude, starts them, and walks you through installing the app.
$ErrorActionPreference = 'Continue'
. (Join-Path $PSScriptRoot 'common.ps1')
$AppDir = Split-Path -Parent $PSScriptRoot
$Html   = Join-Path $AppDir 'index.html'
$Prompt = 'Publish this file as an artifact exactly as it is (don''t change it), titled "ComfortableUI". Give it the desktop capability and the sample capability with images allowed, then tell me how to install it as an app.'
$cfg = Load-Cfg
$done = New-Object System.Collections.Generic.List[string]

Clear-Host
Say '============================================================' 'DarkCyan'
Say '   ComfortableUI setup' 'White'
Say '============================================================' 'DarkCyan'
Say 'This checks that ComfyUI and the Claude desktop app are installed,'
Say 'starts them, and helps you install ComfortableUI inside Claude.'
Say 'Nothing is changed on your computer without asking.'

# ---------------------------------------------------------------- 1. ComfyUI
Step 1 'ComfyUI'
$comfy = $null
while ($true) {
    if (Test-ComfyUp) { Say '    ComfyUI is already running.' 'Green'; $done.Add('ComfyUI: running'); break }
    if (Test-ComfyRunning) { Say '    ComfyUI is open. In its window, choose a Build ("Desktop" or your Cloud build).' 'Green'; $done.Add('ComfyUI: open'); break }
    $comfy = Find-Comfy $cfg
    if ($comfy) {
        if ($comfy.kind -eq 'app') { Say ('    Found: ' + $comfy.app.Name) 'Green'; $done.Add('ComfyUI: ' + $comfy.app.Name) } else { Say ('    Found: ' + $comfy.path) 'Green'; $done.Add('ComfyUI: ' + $comfy.path) }
        break
    }
    Say '    ComfyUI was not found on this computer.' 'Yellow'
    Say '      [D] Download Comfy Desktop (opens comfy.org in your browser)'
    Say '      [P] I already have ComfyUI (Comfy Desktop in another folder, portable, ROCm, ZLUDA...) - let me pick its start file'
    Say '      [S] Skip - I will start ComfyUI myself'
    $a = (Read-Host '    Choose D, P or S').Trim().ToUpper()
    if ($a -eq 'D') {
        Start-Process 'https://www.comfy.org/download'
        Say '    Install Comfy Desktop, open it once and finish its first-run setup.'
        Read-Host '    Press Enter when that is done' | Out-Null
    } elseif ($a -eq 'P') {
        $f = Pick-File 'Choose the file you use to start ComfyUI (for example Comfy Desktop.exe, ComfyUI.exe or run_amd_gpu.bat)'
        if ($f) { $cfg.comfyStart = $f; Save-Cfg $cfg; Say ('    Saved: ' + $f) 'Green' }
    } elseif ($a -eq 'S') { break }
}

# ---------------------------------------------------------------- 2. Claude
Step 2 'Claude desktop app'
while (-not (Find-Claude)) {
    Say '    The Claude desktop app was not found.' 'Yellow'
    Say '      [D] Download it (opens claude.ai/download)   [S] Skip'
    $a = (Read-Host '    Choose D or S').Trim().ToUpper()
    if ($a -eq 'D') {
        Start-Process 'https://claude.ai/download'
        Say '    Install Claude, open it and sign in.'
        Read-Host '    Press Enter when that is done' | Out-Null
    } else { break }
}
if (Find-Claude) { Say '    Claude is installed.' 'Green' }

# ---------------------------------------------------------------- 3. Start both
Step 3 'Starting ComfyUI and Claude'
if (-not (Test-ComfyUp)) {
    if (Test-ComfyRunning) { Say '    ComfyUI is open (not starting a second copy).' 'Green' }
    if (Start-Comfy (Find-Comfy $cfg)) {
        if (Wait-Comfy) { Say '    ComfyUI is ready.' 'Green' }
        else { Say '    ComfyUI has not answered yet. It may still be setting up - that is OK, ComfortableUI keeps checking.' 'Yellow' }
    } else { Say '    Please start ComfyUI yourself now.' 'Yellow' }
} else { Say '    ComfyUI is ready.' 'Green' }
if (-not (Test-ClaudeRunning)) { if (Start-StartApp (Find-Claude)) { Say '    Opening Claude...' 'Green'; Start-Sleep -Seconds 5 } }
else { Say '    Claude is running.' 'Green' }

# ---------------------------------------------------------------- 4. Install ComfortableUI in Claude
Step 4 'Install ComfortableUI in Claude'
Say '    ComfortableUI is installed once per Claude account - a new account, or another person'
Say '    using this PC with their own Claude, needs this step even if ComfortableUI is already here.'
Say '      [I] Install it in my Claude now'
Say '      [S] Skip - it is already installed in the Claude account I use'
$a = (Read-Host '    Choose I or S (Enter = I)').Trim().ToUpper()
if ($a -eq 'S') {
    Say '    Skipped. (To update it later, ask Claude to publish the new index.html over your ComfortableUI artifact.)'
    $done.Add('Install in Claude: skipped')
} else {
    Set-Clipboard -Value $Prompt
    Start-Process explorer.exe -ArgumentList ('/select,"' + $Html + '"')
    Say '    The message for Claude is now copied, and a window shows index.html.' 'Green'
    Say ''
    Say '    In the Claude window:' 'White'
    Say '      1. Start a NEW chat.'
    Say '      2. Drag index.html from the folder window into the chat box.'
    Say '      3. Press Ctrl+V to paste the message, then send it.'
    Say '      4. When Claude has published it, open the artifact and choose "Install as app".'
    Say '      5. In ComfortableUI, press "Connect to this PC" and allow access.'
    Say ''
    Say '    The message, in case you need it again:' 'DarkGray'
    Say ('    ' + $Prompt) 'DarkGray'
    Read-Host '    Press Enter once ComfortableUI is installed (or just press Enter to finish later)' | Out-Null
    $done.Add('Install in Claude: message copied')
}

# ---------------------------------------------------------------- 5. One-click launcher
Step 5 'Desktop shortcut'
New-Item -ItemType Directory -Force -Path $CuiHome | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'common.ps1') $CuiHome -Force
Copy-Item (Join-Path $PSScriptRoot 'launch.ps1') $CuiHome -Force
$bat = Join-Path $CuiHome 'Start ComfortableUI.bat'
Set-Content -Path $bat -Encoding ASCII -Value "@echo off`r`ntitle Starting ComfortableUI`r`npowershell -NoProfile -ExecutionPolicy Bypass -File ""%~dp0launch.ps1""`r`n"
$a = (Read-Host '    Add a "Start ComfortableUI" shortcut to your desktop? It starts Claude (minimized) and ComfyUI, then opens ComfortableUI once ComfyUI is ready. [Y/n]').Trim().ToUpper()
if ($a -ne 'N') {
    $ws = New-Object -ComObject WScript.Shell
    $lnk = $ws.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Start ComfortableUI.lnk'))
    $lnk.TargetPath = $bat
    $lnk.WorkingDirectory = $CuiHome
    $lnk.WindowStyle = 7
    $lnk.Description = 'Start Claude and ComfyUI, then ComfortableUI'
    $comfy = Find-Comfy $cfg
    if ($comfy -and $comfy.kind -eq 'file' -and $comfy.path -like '*.exe') { $lnk.IconLocation = $comfy.path + ',0' } else { $lnk.IconLocation = "$env:SystemRoot\System32\imageres.dll,186" }
    $lnk.Save()
    Say '    Shortcut added to your desktop: "Start ComfortableUI" (replaces any older one).' 'Green'
    $done.Add('Desktop shortcut: Start ComfortableUI')
}

# Offline launcher: ComfortableUI without Claude or internet (see app\offline\OFFLINE.md)
$off = Join-Path $CuiHome 'offline'
New-Item -ItemType Directory -Force -Path $off | Out-Null
Copy-Item -Recurse -Force (Join-Path $PSScriptRoot '..\offline\*') $off
Copy-Item -Force (Join-Path $PSScriptRoot '..\index.html') $off
$a = (Read-Host '    Also add a "ComfortableUI Offline" shortcut? It opens ComfortableUI without Claude, for when there is no internet. [Y/n]').Trim().ToUpper()
if ($a -ne 'N') {
    $ws = New-Object -ComObject WScript.Shell
    $lnk = $ws.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'ComfortableUI Offline.lnk'))
    $lnk.TargetPath = Join-Path $off 'ComfortableUI Offline.bat'
    $lnk.WorkingDirectory = $off
    $lnk.WindowStyle = 7
    $lnk.Description = 'ComfortableUI without Claude - no internet needed'
    $lnk.IconLocation = "$env:SystemRoot\System32\imageres.dll,186"
    $lnk.Save()
    Say '    Shortcut added to your desktop: "ComfortableUI Offline" (replaces any older one).' 'Green'
    $done.Add('Desktop shortcut: ComfortableUI Offline')
}

Say ''
Say '============================================================' 'DarkCyan'
Say '   Setup finished' 'White'
Say '============================================================' 'DarkCyan'
foreach ($d in $done) { Say ('   - ' + $d) 'Gray' }
Say ''
if (Find-CuiApp) { Say '   Next: use "Start ComfortableUI" on your desktop.' 'Green' }
else { Say '   Next: finish installing ComfortableUI in Claude (step 4), then use "Start ComfortableUI".' 'Yellow' }
Say ''
Read-Host '   Press Enter to close this window' | Out-Null
