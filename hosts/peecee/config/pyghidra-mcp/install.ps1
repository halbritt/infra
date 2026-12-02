# Run in a Windows PowerShell session as the intended user on peecee.
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'Programs\PyGhidra-MCP'
New-Item -ItemType Directory -Path $root -Force | Out-Null

function Install-Archive($url, $sha256, $directory, $marker) {
    $destination = Join-Path $root $directory
    if (Test-Path (Join-Path $destination $marker)) { return $destination }
    if (Test-Path $destination) { throw "Incomplete installation at $destination" }
    $stage = Join-Path $root ([guid]::NewGuid().ToString())
    New-Item -ItemType Directory -Path $stage | Out-Null
    try {
        $zip = Join-Path $stage 'download.zip'
        & curl.exe --fail --silent --show-error --location --retry 2 --output $zip $url
        if ($LASTEXITCODE -ne 0) { throw "Download failed for $directory" }
        if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne $sha256) {
            throw "Checksum mismatch for $directory"
        }
        & tar.exe -xf $zip -C $stage
        if ($LASTEXITCODE -ne 0) { throw "Extraction failed for $directory" }
        $folder = @(Get-ChildItem -Directory $stage)
        if ($folder.Count -ne 1 -or !(Test-Path (Join-Path $folder[0].FullName $marker))) {
            throw "Unexpected archive contents for $directory"
        }
        Move-Item -LiteralPath $folder[0].FullName -Destination $destination
        return $destination
    } finally {
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
}

$ghidra = Install-Archive 'https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.2_build/ghidra_12.2_PUBLIC_20261016.zip' '2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67' 'ghidra_12.2_PUBLIC' 'Ghidra\application.properties'
$jdk = Install-Archive 'https://github.com/adoptium/temurin25-binaries/releases/download/jdk-25.0.5.1%2B2/OpenJDK25U-jdk_x64_windows_hotspot_25.0.5.1_2.zip' '849d380ab0a64d9098e7d3a2de28beb73841c3b255c8284f019ccd8748c5eb5b' 'temurin-25.0.5.1+2' 'bin\javac.exe'
& uv tool install --python 3.13 --with 'JPype1==1.5.2' 'pyghidra-mcp==0.3.0'
if ($LASTEXITCODE -ne 0) { throw 'uv tool installation failed' }
[Environment]::SetEnvironmentVariable('GHIDRA_INSTALL_DIR', $ghidra, 'User')
[Environment]::SetEnvironmentVariable('JAVA_HOME', $jdk, 'User')
$env:GHIDRA_INSTALL_DIR = $ghidra
$env:JAVA_HOME = $jdk
