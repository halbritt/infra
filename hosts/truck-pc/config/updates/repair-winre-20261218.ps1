#requires -RunAsAdministrator
# One-time replacement in the unallocated gap, never shrink or delete a partition.
$ErrorActionPreference = 'Stop'
$save = 'C:\ProgramData\Infra\Recovery-20261218'
$expected = '0602EBAD8B89B9CB1DB0A9D34B697C4FBCA03550F1729FC21AED8C57EEBCB557'
$type = 'de94bba4-06d1-4d40-a16a-bfd50179d6ac'
$offset = 997496717312
$disk = Get-Disk -Number 0
$parts = @(Get-Partition -DiskNumber 0)
$os = Get-Partition -DriveLetter C
$old = $parts | Where-Object Guid -eq '{c049862b-30b7-4eb6-b421-e2a21daf7022}'
if ($env:COMPUTERNAME -ne 'truck-pc' -or $disk.PartitionStyle -ne 'GPT' -or
    !$disk.IsBoot -or !$disk.IsSystem -or $disk.HealthStatus -ne 'Healthy' -or
    $parts.Count -ne 4 -or $os.DiskNumber -ne 0 -or $os.PartitionNumber -ne 3 -or
    ($os.Offset + $os.Size) -ne 899624768000 -or $old.Offset -ne 999644241920 -or
    $old.GptType -ne "{$type}" -or $offset -lt ($os.Offset + $os.Size) -or
    ($offset + 2GB) -gt $old.Offset -or (Get-PSDrive R -ErrorAction SilentlyContinue)) {
    throw 'Unexpected disk layout'
}
if (!(Test-Path "$save\BCD-before") -or !(Test-Path "$save\ReAgent-before.xml") -or
    !(Test-Path "$save\original\boot.sdi") -or (Get-FileHash "$save\original\winre.wim").Hash -ne $expected) {
    throw 'Missing recovery backups'
}
if (!(reagentc.exe /info | Select-String 'Windows RE status:\s+Disabled')) { throw 'Check WinRE state' }
if (!(Get-CimInstance -Namespace root\wmi -ClassName BatteryStatus).PowerOnline) { throw 'AC power required' }

$p = New-Partition -DiskNumber 0 -Offset $offset -Size 2GB -DriveLetter R
$target = Get-Partition -DriveLetter R
if (!$p.Guid -or $p.Guid -in $parts.Guid -or $p.Guid -ne $target.Guid -or
    $target.DiskNumber -ne 0 -or $target.Offset -ne $offset -or $target.Size -ne 2GB -or
    $target.IsSystem -or $target.IsBoot) { throw 'Unexpected new partition' }
$target | Format-Volume -FileSystem NTFS -NewFileSystemLabel 'Windows RE' -Confirm:$false | Out-Null
$dest = 'R:\Recovery\WindowsRE'
robocopy.exe "$save\original" $dest winre.wim boot.sdi /B /R:0 /W:0 /NP
if ($LASTEXITCODE -ge 8 -or (Get-FileHash "$dest\winre.wim").Hash -ne $expected) { throw 'Image copy failed' }
reagentc.exe /setreimage /path $dest
if ($LASTEXITCODE) { throw 'WinRE registration failed' }
$target | Remove-PartitionAccessPath -AccessPath 'R:\'
$check = Get-Partition -DiskNumber 0 -PartitionNumber $target.PartitionNumber
if ($check.Guid -ne $p.Guid -or $check.Offset -ne $offset) { throw 'New partition changed' }
@(
    'select disk 0'
    "select partition $($check.PartitionNumber)"
    "set id=$type override"
    'gpt attributes=0x8000000000000001'
    'detail partition'
) | Set-Content "$save\mark-recovery.txt" -Encoding ASCII
diskpart.exe /s "$save\mark-recovery.txt"
if ($LASTEXITCODE) { throw 'Check partition attributes' }
$re = Get-Partition -DiskNumber 0 | Where-Object Guid -eq $p.Guid
if ($re.GptType -ne "{$type}" -or !$re.NoDefaultDriveLetter) { throw 'Check recovery type' }
reagentc.exe /enable
if ($LASTEXITCODE) { throw 'Enable failed' }
reagentc.exe /info
[xml]$config = Get-Content "$env:windir\System32\Recovery\ReAgent.xml"
if ($config.WindowsRE.WinreLocation.offset -ne "$offset") { throw 'Wrong recovery location' }
