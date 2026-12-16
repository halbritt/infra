# Restore only the 2026-12-15 diagnostic UDP setting. Leave Cloud saves alone.
[CmdletBinding(SupportsShouldProcess)]
param()
$ErrorActionPreference = 'Stop'
$backup = Join-Path $PSScriptRoot 'original\config.json'
$docs = [Environment]::GetFolderPath('MyDocuments')
$config = @(Get-Item "$docs\My Games\Wreckfest 2\*\savegame\telemetry\config.json")
if ($config.Count -ne 1) { throw 'Expected one Wreckfest 2 profile' }
$path = $config[0].FullName
$off = 'BC68D65B006EB1770752E4FAE78036C7CE26BAEF3197AE9FA2DF413B999A30A0'
$on = 'FB24479A3CFE8D8A6685D70096DE90EEF1C51AC5CF41B2F65896E09C279678A0'
if ((Get-FileHash $backup).Hash -ne $off) { throw 'Backup has changed' }
$hash = (Get-FileHash $path).Hash
if ($hash -eq $off) { return }
if ($hash -ne $on) { throw 'Telemetry config changed during capture. Preserve it for review.' }
if ($PSCmdlet.ShouldProcess($path, 'Restore original telemetry config')) {
    Copy-Item -LiteralPath $backup -Destination $path -ErrorAction Stop
    if ((Get-FileHash $path).Hash -ne $off) { throw 'Restore verification failed' }
}
