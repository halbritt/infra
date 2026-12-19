#requires -RunAsAdministrator
param([ValidateSet('Inventory','Desktop','Store')][string]$Mode='Inventory')
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
if ($env:COMPUTERNAME -ne 'truck-pc') { throw 'Truck-PC only' }
$root = 'C:\ProgramData\Infra'
$uninstall = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'
$x86 = 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'
$desktop = @('Dell SupportAssist','Dell SupportAssist OS Recovery Plugin for Dell Update',
             'Samsung Magician','Windows PC Health Check','Copilot')
$store = @(
    'Dell.SupportAssistforPCs','Microsoft.549981C3F5F10','Microsoft.Copilot',
    'Microsoft.BingWeather','Microsoft.Getstarted','Microsoft.GetHelp',
    'Microsoft.Microsoft3DViewer','Microsoft.MicrosoftSolitaireCollection',
    'Microsoft.MixedReality.Portal','Microsoft.OutlookForWindows','Microsoft.Wallet',
    'Microsoft.Windows.DevHome','Microsoft.WindowsFeedbackHub','Microsoft.WindowsMaps',
    'Microsoft.Xbox.TCUI','Microsoft.XboxApp','Microsoft.XboxGameOverlay',
    'Microsoft.XboxGamingOverlay','Microsoft.XboxIdentityProvider',
    'Microsoft.XboxSpeechToTextOverlay','Microsoft.YourPhone','MicrosoftWindows.CrossDevice'
)
function Get-Extras {
    [pscustomobject]@{
        Desktop = @(Get-ItemProperty "$uninstall\*","$x86\*" -ErrorAction SilentlyContinue |
            Where-Object DisplayName -in $desktop | Select-Object DisplayName,DisplayVersion,PSChildName)
        Installed = @(Get-AppxPackage -AllUsers | Where-Object Name -in $store |
            Select-Object Name,PackageFullName)
        Provisioned = @(Get-AppxProvisionedPackage -Online | Where-Object DisplayName -in $store |
            Select-Object DisplayName,PackageName)
    }
}
function Invoke-Uninstaller($name, $file, $arguments, $signer) {
    if ($signer) {
        $signature = Get-AuthenticodeSignature -LiteralPath $file
        if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch $signer) {
            throw "Check the uninstaller for $name"
        }
    }
    $process = Start-Process $file -ArgumentList $arguments -Wait -PassThru
    Write-Output "$name exit $($process.ExitCode)"
    if ($name -eq 'Copilot' -and $process.ExitCode -eq 19 -and
        !(Test-Path "$x86\Microsoft Copilot") -and !(Test-Path $file)) { return }
    if ($process.ExitCode -notin 0,3010) { throw "$name uninstall failed" }
}
$before = Get-Extras
if ($Mode -eq 'Inventory') { $before | ConvertTo-Json -Depth 4; exit 0 }
if (Get-ScheduledTask -TaskName 'InfraWindowsUpdates-*','InfraApplicationUpdates-*' -ErrorAction SilentlyContinue |
    Where-Object State -eq 'Running') { throw 'Wait for installers to finish' }
$backup = "$root\extras-before-20261218.json"
if (!(Test-Path $backup)) { $before | ConvertTo-Json -Depth 4 | Set-Content $backup -Encoding UTF8 }
if ($Mode -eq 'Desktop') {
    $bundle = '{f6a4df94-48f2-459a-8d40-16b1fbed13c5}'
    if (Test-Path "$x86\$bundle") {
        Invoke-Uninstaller 'Dell recovery plugin' "C:\ProgramData\Package Cache\$bundle\DellUpdateSupportAssistPlugin.exe" '/uninstall /quiet /norestart' 'CN=Dell Inc'
    }
    $msi = [ordered]@{
        '{39BF0E71-7A16-4A80-BBCE-FBDD2D1CC2D5}'='Dell SupportAssist OS Recovery Plugin for Dell Update'
        '{65043213-393F-49BF-B658-5B06C5F713FF}'='Dell SupportAssist'
        '{B008D72C-0326-421E-BB2F-98BA5F9DDE9C}'='Windows PC Health Check'
    }
    foreach ($id in $msi.Keys) {
        if (!(Test-Path "$uninstall\$id")) { continue }
        if ((Get-ItemPropertyValue "$uninstall\$id" DisplayName) -ne $msi[$id]) { throw "Check MSI $id" }
        Invoke-Uninstaller $msi[$id] "$env:windir\System32\msiexec.exe" "/x $id /qn /norestart /L*v $root\remove-$id.log" $null
    }
    if (Test-Path "$x86\{29AE3F9F-7158-4ca7-B1ED-28A73ECDB215}_is1") {
        if (Get-Process SamsungMagician,MigrationService -ErrorAction SilentlyContinue) { throw 'Check for SSD work in progress' }
        Invoke-Uninstaller 'Samsung Magician' 'C:\Program Files (x86)\Samsung\Samsung Magician\unins000.exe' '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' 'Samsung Electronics'
    }
    if (Test-Path "$x86\Microsoft Copilot") {
        $version = [version](Get-ItemPropertyValue "$x86\Microsoft Copilot" DisplayVersion)
        Invoke-Uninstaller 'Copilot' "C:\Program Files (x86)\Microsoft\Copilot\Application\$version\Installer\copilot_setup.exe" '--uninstall --mscopilot --channel=stable --system-level --verbose-logging --force-uninstall' 'CN=Microsoft Corporation'
    }
    $orphan = Get-ScheduledTask -TaskPath '\' -TaskName 'Dell SupportAssistAgent AutoUpdate' -ErrorAction SilentlyContinue
    $installer = 'C:\Program Files\Dell\SupportAssistAgent\bin\FrameworkAgents\SupportAssistInstaller.exe'
    if ($orphan -and $orphan.State -eq 'Disabled' -and $orphan.Actions.Execute -eq $installer -and
        !(Test-Path $installer) -and !(Get-Service SupportAssistAgent -ErrorAction SilentlyContinue)) {
        $orphan | Export-ScheduledTask | Set-Content "$root\dell-autoupdate-20261218.xml" -Encoding Unicode
        $orphan | Unregister-ScheduledTask -Confirm:$false
    }
} else {
    foreach ($item in $before.Provisioned) {
        Write-Output "Deprovision $($item.DisplayName)"
        Remove-AppxProvisionedPackage -Online -PackageName $item.PackageName | Out-Null
    }
    foreach ($name in $store) {
        $packages = Get-AppxPackage -AllUsers -Name $name -PackageTypeFilter Bundle,Main |
            Where-Object { $_.Name -eq $name -and !$_.NonRemovable -and !$_.IsFramework } |
            Sort-Object IsBundle -Descending
        foreach ($package in $packages) {
            if (!(Get-AppxPackage -AllUsers -Name $name -PackageTypeFilter Bundle,Main |
                Where-Object PackageFullName -eq $package.PackageFullName)) { continue }
            Write-Output "Remove $($package.PackageFullName)"
            Remove-AppxPackage -AllUsers -Package $package.PackageFullName
        }
    }
}
$after = Get-Extras
if ($Mode -eq 'Desktop' -and $after.Desktop.Count) { throw 'Desktop extras remain. Check inventory.' }
if ($Mode -eq 'Store' -and ($after.Installed.Count -or $after.Provisioned.Count)) { throw 'Store extras remain. Check inventory.' }
