param([string]$Output = "$PSScriptRoot\dist")
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    py -3 -m pip install "pyinstaller==6.22.3"
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller kurulamadı." }
    $options = @(
        '--noconfirm', '--clean', '--onefile', '--windowed',
        '--name', 'KingKongTurkceKurulum', '--distpath', $Output,
        '--workpath', "$env:TEMP\KingKongTurkceBuild",
        '--specpath', "$env:TEMP\KingKongTurkceBuild",
        '--add-data', "$PSScriptRoot\patches\kkmaps.delta.z;patches",
        '--add-data', "$PSScriptRoot\patches\turkish-ui.tsv;patches",
        '--add-data', "$PSScriptRoot\patches\king_kong_v215.bsdiff;patches",
        '.\KolayKurulum.py'
    )
    py -3 -m PyInstaller @options
    if ($LASTEXITCODE -ne 0) { throw "Kurucu derlenemedi." }
} finally {
    Pop-Location
}
