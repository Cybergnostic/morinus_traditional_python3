# Builds the Windows program into dist\Morinus (Morinus.exe with the data
# folders next to it, as Morinus expects) and, if Inno Setup is installed,
# the installer dist\MorinusTraditional-<version>-setup.exe.
# dist\files.json lists the checksums of the program's files. With the files.json
# of earlier releases in build\previous\<version>.json, it also makes the small
# update installers dist\MorinusTraditional-<version>-update-from-<earlier>.exe.
# Run from the repository root in a Python environment with
# wxPython, Pillow, setuptools, timezonefinder, tzdata and pyinstaller:
#
#   powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1 -Version 1.0.0
param([string]$Version = "dev")
$ErrorActionPreference = "Stop"
$root = Resolve-Path "$PSScriptRoot\..\.."
Set-Location $root

# the Swiss Ephemeris module, next to morinus.py
Push-Location SWEP\src
python setup.py -q build_ext --build-lib ..\.. --build-temp ..\..\build\swe
if ($LASTEXITCODE) { throw "building sweastrology failed" }
Remove-Item -Recurse -Force sweastrology.egg-info -ErrorAction SilentlyContinue
Pop-Location

python -c "from PIL import Image; Image.open('Res/morinus-icon.png').save('build/morinus.ico', sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])"
if ($LASTEXITCODE) { throw "making the icon failed" }

pyinstaller --noconfirm --clean --windowed --name Morinus --icon "$root\build\morinus.ico" `
    --contents-directory lib --collect-all timezonefinder --collect-data tzdata `
    --distpath dist --workpath build\pyinstaller --specpath build morinus.py
if ($LASTEXITCODE) { throw "pyinstaller failed" }

# the offline atlas, downloaded from GeoNames
python tools\build_atlas.py
if ($LASTEXITCODE) { throw "building the atlas failed" }

# Morinus reads and writes these relative to the folder of Morinus.exe
$app = "dist\Morinus"
New-Item -ItemType Directory -Force "$app\Res", "$app\SWEP\Ephem", "$app\Hors", "$app\Opts" | Out-Null
Copy-Item Res\* "$app\Res" -Recurse -Exclude placedb.dat, atlas.db.tmp
Copy-Item SWEP\Ephem\* "$app\SWEP\Ephem"
Copy-Item Hors\Morinus.hor "$app\Hors"
Copy-Item LICENSE, README.md $app
# an update made for one version checks here that it is the one installed
[IO.File]::WriteAllText("$root\$app\version.txt", $Version)
python tools\release_files.py manifest $app dist\files.json
if ($LASTEXITCODE) { throw "listing the files failed" }

$iscc = Get-Command iscc -ErrorAction SilentlyContinue
if (-not $iscc -and (Test-Path "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe")) {
    $iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
}
if ($iscc) {
    & $iscc "/DAppVersion=$Version" packaging\windows\morinus.iss
    if ($LASTEXITCODE) { throw "Inno Setup failed" }
    $full = (Get-Item "dist\MorinusTraditional-$Version-setup.exe").Length
    foreach ($old in Get-ChildItem build\previous\*.json -ErrorAction SilentlyContinue) {
        $from = $old.BaseName
        python tools\release_files.py patch $app $old.FullName dist\files.json build\patch
        if ($LASTEXITCODE) { throw "comparing with $from failed" }
        & $iscc "/DAppVersion=$Version" "/DPatchFrom=$from" "/DSourceDir=$root\build\patch\files" packaging\windows\morinus.iss
        if ($LASTEXITCODE) { throw "Inno Setup failed for the update from $from" }
        # no use for an update about as large as the program
        $update = Get-Item "dist\MorinusTraditional-$Version-update-from-$from.exe"
        Write-Host ("update from {0}: {1:N1} MB of {2:N1} MB" -f $from, ($update.Length / 1MB), ($full / 1MB))
        if ($update.Length -gt 0.7 * $full) { Remove-Item $update }
    }
} else {
    Write-Host "Inno Setup not found: skipped the installer"
}
