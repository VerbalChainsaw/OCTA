# Pinned build inputs; local build venv is outside the released source.
param([string]$Python = "python")
$ErrorActionPreference = "Stop"
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
Push-Location $root
try {
    $build = Join-Path $root "outputs\builds"
    $release = Join-Path $build "release"
    $venv = Join-Path $build "octa-packager"
    New-Item -ItemType Directory -Force $build,$release | Out-Null
    if (-not (Test-Path "$venv\Scripts\python.exe")) {
        & $Python -m venv $venv
        if ($LASTEXITCODE -ne 0) { throw "Build environment creation failed" }
    }
    $py = "$venv\Scripts\python.exe"
    & $py -m pip install --disable-pip-version-check -r "$root\scripts\requirements-build-win.txt"
    if ($LASTEXITCODE -ne 0) { throw "Pinned build dependencies failed" }
    & $py "$root\scripts\quadra.py" verify
    if ($LASTEXITCODE -ne 0) { throw "Distribution manifest failed verification" }

    # Carry the actual Python and bootloader copyright notices with the binary.
    $base = (& $py -c "import sys; print(sys.base_prefix)").Trim()
    $pythonLicense = Join-Path $base "LICENSE.txt"
    $bootloaderLicense = Join-Path $venv "Lib\site-packages\pyinstaller-6.16.0.dist-info\licenses\COPYING.txt"
    if (-not (Test-Path $pythonLicense) -or -not (Test-Path $bootloaderLicense)) {
        throw "Missing upstream license notice"
    }
    $notices = Join-Path $build "notices"
    New-Item -ItemType Directory -Force $notices | Out-Null
    Copy-Item -LiteralPath $pythonLicense -Destination (Join-Path $notices "CPython-LICENSE.txt")
    Copy-Item -LiteralPath $bootloaderLicense -Destination (Join-Path $notices "PyInstaller-COPYING.txt")
    $noticesFile = Join-Path $release "Windows-THIRD-PARTY-NOTICES.txt"
    $text = @("CPython license", (Get-Content -LiteralPath $pythonLicense -Raw), "PyInstaller license and exception", (Get-Content -LiteralPath $bootloaderLicense -Raw))
    [IO.File]::WriteAllText($noticesFile, ($text -join [Environment]::NewLine), [Text.UTF8Encoding]::new($false))

    # Absolute data sources are essential: PyInstaller resolves them relative
    # to the generated spec, not to the source checkout.
    $buildArgs = @("-m","PyInstaller","--noconfirm","--clean","--onefile","--console","--name","OCTA-Setup-win-x64","--distpath",$release,"--workpath",(Join-Path $build "pyinstaller"),"--specpath",$build,"--add-data","$($root)\manifest.json:.","--add-data","$($root)\skills:skills","--add-data","$($root)\variants:variants","--add-data","$($root)\runtime:runtime","--add-data","$($root)\docs\LICENSING.md:docs","--add-data","$($notices):notices","$root\scripts\setup_octa.py")
    & $py @buildArgs
    if ($LASTEXITCODE -ne 0) { throw "Standalone build failed" }
    Get-Item -LiteralPath (Join-Path $release "OCTA-Setup-win-x64.exe")
} finally {
    Pop-Location
}
