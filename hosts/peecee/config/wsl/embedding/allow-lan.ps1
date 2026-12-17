# Run elevated on peecee. Scope both firewall layers to the mirrored LAN address.
$ErrorActionPreference = 'Stop'
$name = 'WSL-Qwen3-Embedding-18086'
$wslVm = '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}'
$local = '192.168.1.118'
$lan = '192.168.1.0/24'
if (-not (Get-NetFirewallRule -Name $name -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -Name $name -DisplayName $name -Direction Inbound -Action Allow `
        -Protocol TCP -LocalAddress $local -LocalPort 18086 -RemoteAddress $lan | Out-Null
}
if (-not (Get-NetFirewallHyperVRule -Name $name -ErrorAction SilentlyContinue)) {
    New-NetFirewallHyperVRule -Name $name -DisplayName $name -VMCreatorId $wslVm `
        -Direction Inbound -Action Allow -Protocol TCP -LocalAddresses $local `
        -LocalPorts 18086 -RemoteAddresses $lan | Out-Null
}
