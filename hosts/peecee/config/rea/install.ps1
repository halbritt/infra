# Per-user installation on native Windows, using the existing .local\bin PATH entry.
$ErrorActionPreference = 'Stop'
$version = '24.23.0'
$root = Join-Path $env:LOCALAPPDATA 'Programs\REA'
$node = Join-Path $root "node-v$version-win-x64"
$bin = Join-Path $env:USERPROFILE '.local\bin'
$launcher = Join-Path $bin 'rea.cmd'
$command = "@echo off`r`n`"$node\node.exe`" `"$node\node_modules\rea-agents\scripts\rea.mjs`" %*"
if ((Test-Path $launcher) -and ((Get-Content $launcher -Raw).TrimEnd() -ne $command)) {
    throw "Existing launcher differs: $launcher"
}

New-Item -ItemType Directory -Force $root, $bin | Out-Null
if (!(Test-Path "$node\node.exe")) {
    $stage = New-Item -ItemType Directory (Join-Path $root ([guid]::NewGuid().ToString()))
    try {
        $zip = Join-Path $stage.FullName 'node.zip'
        & curl.exe -fsSL --retry 2 -o $zip "https://nodejs.org/dist/v$version/node-v$version-win-x64.zip"
        if ($LASTEXITCODE -ne 0) { throw 'Node.js download failed' }
        if ((Get-FileHash $zip).Hash -ne '7f8cb5585b380e593928948c25f94dedea987f5f5a8d51fbbf3b2a1511cc8772') {
            throw 'Node.js checksum mismatch'
        }
        & tar.exe -xf $zip -C $stage.FullName
        if ($LASTEXITCODE -ne 0) { throw 'Node.js extraction failed' }
        Move-Item (Join-Path $stage.FullName "node-v$version-win-x64") $node
    } finally {
        Remove-Item $stage.FullName -Force -Recurse
    }
}

& "$node\npm.cmd" install --global --prefix $node --ignore-scripts --no-fund --no-audit 'rea-agents@7.0.0'
if ($LASTEXITCODE -ne 0) { throw 'REA package installation failed' }
Set-Content -LiteralPath $launcher -Value $command -Encoding Ascii
& $launcher --version
if ($LASTEXITCODE -ne 0) { throw 'REA launcher check failed' }
