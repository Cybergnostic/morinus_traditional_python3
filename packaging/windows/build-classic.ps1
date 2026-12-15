# Builds Morinus Classic, the 2014 program as it was (branch clean-port, checked
# out in -Source), into dist\MorinusClassic and its installer
# dist\MorinusClassic-<version>-setup.exe. Run from the repository root (main)
# in a Python environment with wxPython, Pillow, setuptools and pyinstaller.
param([Parameter(Mandatory)][string]$Source, [string]$Version = "6.2")
$ErrorActionPreference = "Stop"
$root = Resolve-Path "$PSScriptRoot\..\.."
Set-Location $root
$src = Resolve-Path $Source
New-Item -ItemType Directory -Force build, dist | Out-Null

Push-Location "$src\SWEP\src"
python setup.py -q build_ext --build-lib "$src" --build-temp "$root\build\swe-classic"
if ($LASTEXITCODE) { throw "building sweastrology failed" }
Pop-Location

python -c "import sys; from PIL import Image; Image.open(sys.argv[1]).save('build/morinus.ico', sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])" "$src\Res\morinus-icon.png"
if ($LASTEXITCODE) { throw "making the icon failed" }

pyinstaller --noconfirm --clean --windowed --name MorinusClassic --icon "$root\build\morinus.ico" `
    --contents-directory lib --paths "$src" `
    --distpath dist --workpath build\pyinstaller-classic --specpath build "$src\morinus.py"
if ($LASTEXITCODE) { throw "pyinstaller failed" }

$app = "dist\MorinusClassic"
New-Item -ItemType Directory -Force "$app\Res", "$app\SWEP\Ephem", "$app\Hors", "$app\Opts" | Out-Null
Copy-Item "$src\Res\*" "$app\Res" -Recurse -Exclude placedb.dat
Copy-Item "$src\SWEP\Ephem\*" "$app\SWEP\Ephem"
Copy-Item "$src\Hors\Morinus.hor" "$app\Hors"
Copy-Item "$src\LICENSE", "$src\README.md" $app

$iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (Test-Path $iscc) {
    & $iscc /DClassic "/DAppVersion=$Version" "/DSourceDir=$root\$app" packaging\windows\morinus.iss
    if ($LASTEXITCODE) { throw "Inno Setup failed" }
} else {
    Write-Host "Inno Setup not found: skipped the installer"
}
