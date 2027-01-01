# Start ComfortableUI (launcher v4): Claude first (minimized), then ComfyUI, then - once a ComfyUI
# Build answers - the ComfortableUI app on top. A small note above the taskbar says what it is waiting for.
$ErrorActionPreference = 'Continue'
. (Join-Path $PSScriptRoot 'common.ps1')
$cfg = Load-Cfg

Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -Namespace Cui -Name Win -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool ShowWindowAsync(System.IntPtr hWnd, int nCmdShow);
'@

function Test-ComfyQuick {
    try {
        $r = [System.Net.WebRequest]::Create('http://127.0.0.1:8188/system_stats'); $r.Timeout = 1500
        $x = $r.GetResponse(); $ok = ([int]$x.StatusCode -eq 200); $x.Close(); return $ok
    } catch { return $false }
}

# Minimize Claude's windows once they appear (they may take a few seconds)
function Minimize-Claude($seconds = 25) {
    $t = 0
    while ($t -lt $seconds) {
        $w = Get-Process -Name 'claude' -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 }
        if ($w) { Start-Sleep -Milliseconds 800; foreach ($p in $w) { [Cui.Win]::ShowWindowAsync($p.MainWindowHandle, 6) | Out-Null }; return }
        Start-Sleep -Milliseconds 500; $t += 0.5
    }
}

Say 'Starting ComfortableUI...' 'Cyan'

# 1. Claude, out of the way
if (-not (Test-ClaudeRunning)) {
    if (Start-StartApp (Find-Claude)) { Say '  Starting Claude (minimized)'; Minimize-Claude }
    else { Say '  The Claude desktop app was not found.' 'Yellow' }
} else { Say '  Claude is running.' 'Green' }

# 2. ComfyUI
$needWait = -not (Test-ComfyQuick)
if ($needWait) {
    $found = Find-Comfy $cfg
    if (Test-ComfyRunning) { Say '  ComfyUI is open - in its window, open a Build ("Desktop" or your Cloud build).' 'Yellow' }
    elseif (Start-Comfy $found) { Say '  Starting ComfyUI - in its window, open a Build ("Desktop" or your Cloud build).' 'Yellow' }
    else { Say '  ComfyUI was not found - start it yourself (or run Install.bat again).' 'Yellow' }
} else { Say '  ComfyUI is running.' 'Green' }

# 3. Wait for a Build, with a small note just above the taskbar
$open = $true
if ($needWait) {
    $f = New-Object System.Windows.Forms.Form
    $f.FormBorderStyle = 'None'; $f.ShowInTaskbar = $false; $f.TopMost = $true; $f.Opacity = 0.92
    $f.BackColor = [System.Drawing.Color]::FromArgb(32, 33, 38); $f.Width = 520; $f.Height = 92; $f.StartPosition = 'Manual'
    $wa = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea
    $f.Left = $wa.Left + [int](($wa.Width - $f.Width) / 2); $f.Top = $wa.Bottom - $f.Height - 14
    $t1 = New-Object System.Windows.Forms.Label
    $t1.Text = 'ComfortableUI will open once ComfyUI is fully loaded'; $t1.ForeColor = [System.Drawing.Color]::White
    $t1.Font = New-Object System.Drawing.Font('Segoe UI', 11, [System.Drawing.FontStyle]::Bold); $t1.AutoSize = $true; $t1.Left = 16; $t1.Top = 12
    $t2 = New-Object System.Windows.Forms.Label
    $t2.Text = 'In the ComfyUI window, open a Build (click "Desktop" or your Cloud build).'; $t2.ForeColor = [System.Drawing.Color]::FromArgb(190, 192, 200)
    $t2.Font = New-Object System.Drawing.Font('Segoe UI', 9); $t2.AutoSize = $true; $t2.Left = 16; $t2.Top = 40
    $t3 = New-Object System.Windows.Forms.Label
    $t3.Text = 'Waiting...'; $t3.ForeColor = [System.Drawing.Color]::FromArgb(150, 152, 160)
    $t3.Font = New-Object System.Drawing.Font('Segoe UI', 8.5); $t3.AutoSize = $true; $t3.Left = 16; $t3.Top = 64
    $bOpen = New-Object System.Windows.Forms.Button; $bOpen.Text = 'Open now'; $bOpen.Width = 80; $bOpen.Height = 26; $bOpen.Left = $f.Width - 182; $bOpen.Top = 58
    $bOpen.FlatStyle = 'Flat'; $bOpen.ForeColor = [System.Drawing.Color]::White
    $bX = New-Object System.Windows.Forms.Button; $bX.Text = 'Cancel'; $bX.Width = 80; $bX.Height = 26; $bX.Left = $f.Width - 96; $bX.Top = 58
    $bX.FlatStyle = 'Flat'; $bX.ForeColor = [System.Drawing.Color]::White
    $f.Controls.AddRange(@($t1, $t2, $t3, $bOpen, $bX))
    # lay out by measured sizes, so larger Windows text scaling never overlaps
    $t2.Top = $t1.Bottom + 6
    $row = $t2.Bottom + 10
    $bOpen.AutoSize = $true; $bX.AutoSize = $true
    $bOpen.Height = [math]::Max($bOpen.PreferredSize.Height, $t3.PreferredHeight + 10); $bX.Height = $bOpen.Height
    $f.Width = [math]::Max([math]::Max($t1.Right, $t2.Right) + 20, $t3.PreferredWidth + $bOpen.Width + $bX.Width + 60)
    $bX.Left = $f.Width - $bX.Width - 14; $bOpen.Left = $bX.Left - $bOpen.Width - 8
    $bOpen.Top = $row; $bX.Top = $row; $t3.Top = $row + [int](($bOpen.Height - $t3.PreferredHeight) / 2)
    $f.Height = $bOpen.Bottom + 14
    $f.Left = $wa.Left + [int](($wa.Width - $f.Width) / 2); $f.Top = $wa.Bottom - $f.Height - 14
    $script:secs = 0; $script:result = 'wait'
    $timer = New-Object System.Windows.Forms.Timer; $timer.Interval = 2000
    $timer.Add_Tick({
        $script:secs += 2
        if (Test-ComfyQuick) { $script:result = 'ready'; $timer.Stop(); $f.Close(); return }
        $m = [int][math]::Floor($script:secs / 60); $s = $script:secs % 60
        $t3.Text = ('Waiting... {0}:{1:00}' -f $m, $s)
        if ($script:secs -ge 900) { $script:result = 'timeout'; $timer.Stop(); $f.Close() }
    })
    $bOpen.Add_Click({ $script:result = 'now'; $timer.Stop(); $f.Close() })
    $bX.Add_Click({ $script:result = 'cancel'; $timer.Stop(); $f.Close() })
    $timer.Start()
    [void]$f.ShowDialog()
    if ($script:result -eq 'cancel') { $open = $false; Say '  Cancelled.' 'Yellow' }
    elseif ($script:result -eq 'timeout') { Say '  ComfyUI did not answer in 15 minutes - opening ComfortableUI anyway.' 'Yellow' }
    elseif ($script:result -eq 'ready') { Say '  ComfyUI is ready.' 'Green' }
}

# 4. ComfortableUI on top
if ($open) {
    $app = Find-CuiApp
    if (Start-StartApp $app) { Say '  Opening ComfortableUI' 'Green'; Start-Sleep -Seconds 2 }
    else {
        Say '  The ComfortableUI app was not found. Open it from Claude (your artifacts), or run Install.bat again.' 'Yellow'
        Read-Host 'Press Enter to close' | Out-Null
    }
}
