#requires -RunAsAdministrator
param([switch]$Restore)
$ErrorActionPreference = 'Stop'
if ($env:COMPUTERNAME -ne 'truck-pc') { throw 'Truck-PC only' }
$root = 'C:\ProgramData\Infra'
$backup = "$root\on-demand-before-20261218.json"
$shortcut = Join-Path ([Environment]::GetFolderPath('CommonStartup')) 'Tailscale.lnk'
$saved = "$root\Tailscale-startup-20261218.lnk"
$run = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run'
$policies = @(
    @{Path='HKLM:\SOFTWARE\Policies\Google\Chrome'; Name='BackgroundModeEnabled'}
    @{Path='HKLM:\SOFTWARE\Policies\Microsoft\Edge'; Name='BackgroundModeEnabled'}
    @{Path='HKLM:\SOFTWARE\Policies\Microsoft\Edge'; Name='StartupBoostEnabled'}
    @{Path='HKLM:\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds'; Name='EnableFeeds'}
)
$tasks = @(Get-ScheduledTask | Where-Object {
    ($_.TaskPath -eq '\GoogleUserPEH\' -and $_.TaskName -in @(
        'RunPlatformExperienceHelperOnUnlock','RunPlatformExperienceHelper_Daily',
        'RunPlatformExperienceHelper_Metrics')) -or
    ($_.TaskPath -eq '\Mozilla\' -and $_.TaskName -eq 'Firefox Default Browser Agent 3F5FD2D081C24B6D') -or
    ($_.TaskPath -eq '\Intel\' -and $_.TaskName -eq ('Intel' + [char]174 + ' Management and Security Status'))
})
$services = @(Get-Service -Name 'igccservice','Bonjour Service')
if (!(Test-Path $backup)) {
    if ($Restore) { throw 'No saved state' }
    $values = foreach ($item in $policies) {
        $value = $null
        if (Test-Path $item.Path) { $value = (Get-Item $item.Path).GetValue($item.Name) }
        [pscustomobject]@{Path=$item.Path; Name=$item.Name; Value=$value}
    }
    [pscustomobject]@{
        Policies=$values
        Services=@($services | Select-Object Name,@{n='Start';e={[string]$_.StartType}},@{n='Running';e={$_.Status -eq 'Running'}})
        Tasks=@($tasks | Select-Object TaskPath,TaskName,@{n='Enabled';e={$_.Settings.Enabled}})
        Realtek=(Get-Item $run).GetValue('RTHDVCPL')
        Tray=(Test-Path $shortcut)
    } | ConvertTo-Json -Depth 5 | Set-Content $backup -Encoding UTF8
}
$before = Get-Content $backup -Raw | ConvertFrom-Json
foreach ($item in $policies) {
    $prior = $before.Policies | Where-Object { $_.Path -eq $item.Path -and $_.Name -eq $item.Name }
    if (!$prior) { throw "Missing prior policy $($item.Name)" }
    if ($Restore -and $null -eq $prior.Value) {
        if ((Test-Path $item.Path) -and (Get-Item $item.Path).GetValueNames() -contains $item.Name) {
            Remove-ItemProperty -Path $item.Path -Name $item.Name
        }
    } else {
        if (!(Test-Path $item.Path)) { New-Item $item.Path -Force | Out-Null }
        $value = if ($Restore) { $prior.Value } else { 0 }
        New-ItemProperty -Path $item.Path -Name $item.Name -PropertyType DWord -Value $value -Force | Out-Null
    }
}
foreach ($task in $tasks) {
    $prior = $before.Tasks | Where-Object { $_.TaskName -eq $task.TaskName -and $_.TaskPath -eq $task.TaskPath }
    if (!$prior) { throw "Missing prior task $($task.TaskName)" }
    if ($Restore -and $prior.Enabled) { $task | Enable-ScheduledTask | Out-Null }
    else { $task | Disable-ScheduledTask | Out-Null }
}
foreach ($service in $services) {
    $prior = $before.Services | Where-Object Name -eq $service.Name
    if (!$prior) { throw "Missing prior service $($service.Name)" }
    if ($Restore) {
        Set-Service $service.Name -StartupType $prior.Start
        if ($prior.Running) { Start-Service $service.Name }
    } else {
        Set-Service $service.Name -StartupType Manual
        if ($service.Status -eq 'Running') { Stop-Service $service.Name }
    }
}
if ($Restore) {
    if ($before.Realtek) { Set-ItemProperty $run -Name RTHDVCPL -Value $before.Realtek }
    if ($before.Tray -and (Test-Path $saved) -and !(Test-Path $shortcut)) { Move-Item $saved $shortcut }
} else {
    if ((Get-Item $run).GetValue('RTHDVCPL') -eq '"C:\Program Files\Realtek\Audio\HDA\RtkNGUI64.exe" /s') {
        Remove-ItemProperty $run -Name RTHDVCPL
    }
    if (Test-Path $shortcut) {
        $link = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut)
        $ts = Get-Service Tailscale
        if ($link.TargetPath -ne 'C:\Program Files\Tailscale\tailscale-ipn.exe' -or
            $link.Arguments -notin @('', '--autostart') -or
            (Get-ItemPropertyValue 'HKLM:\SOFTWARE\Policies\Tailscale' UnattendedMode) -ne 'always' -or
            $ts.Status -ne 'Running' -or $ts.StartType -ne 'Automatic') { throw 'Verify unattended Tailscale first' }
        # The MSI recreates this shortcut during upgrades. Keep the current one for rollback.
        Move-Item $shortcut $saved -Force
    }
}
