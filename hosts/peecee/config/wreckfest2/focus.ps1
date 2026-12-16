$ErrorActionPreference='Stop'
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class WF2Focus {
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
}
'@
$end=(Get-Date).AddMinutes(80)
$previous=0
$wasGame=$true
while ((Get-Date) -lt $end -and !(Test-Path stop-race)) {
    [uint32]$proc=0
    [void][WF2Focus]::GetWindowThreadProcessId([WF2Focus]::GetForegroundWindow(),[ref]$proc)
    if ($proc -ne $previous -and $proc) {
        $name=(Get-Process -Id $proc -ErrorAction SilentlyContinue).Name
        if ($name -eq 'Wreckfest2' -or ($wasGame -and (Get-Process Wreckfest2 -ErrorAction SilentlyContinue))) {
            Add-Content focus.log "$([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()) $proc $name"
        }
        $wasGame=$name -eq 'Wreckfest2'
        $previous=$proc
    }
    Start-Sleep -Milliseconds 100
}
