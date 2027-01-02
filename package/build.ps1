# Builds the add-on with the package tool of the MSFS 2020 SDK, checks what came out, and puts it in the Community folder.
# -Sdk: where the SDK is. -Community: where the add-ons go. -Tool: the package tool itself. All of them are found alone when they are in the usual places.
# -Zip: also makes the file that people download, next to this one.
param([string]$Sdk = $env:MSFS_SDK, [string]$Community, [string]$Tool, [switch]$Zip)
$ErrorActionPreference = 'Stop'
$pt = (Get-UICulture).Name -like 'pt*'
function Words($en, $inPt) { if ($pt) { $inPt } else { $en } }
# Windows PowerShell reads this file in the old code page, so the Portuguese here has no accents.
try {
  Set-Location $PSScriptRoot

  if (!$Tool) {
    $Tool = @($Sdk) + @('C', 'D', 'E', 'F' | ForEach-Object { "${_}:\MSFS SDK" }) | Where-Object { $_ } |
      ForEach-Object { "$_\Tools\bin\fspackagetool.exe" } | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (!$Tool) { throw (Words 'The MSFS 2020 SDK was not found. Say where it is: build.cmd -Sdk "D:\MSFS SDK"' 'Nao achei o SDK do MSFS 2020. Diga onde ele esta: build.cmd -Sdk "D:\MSFS SDK"') }
    if (Get-Process FlightSimulator -ErrorAction SilentlyContinue) { throw (Words 'Close the simulator first: the package tool starts it by itself.' 'Feche o simulador antes: a ferramenta do SDK abre ele sozinha.') }
  }

  Write-Host (Words 'Building. It can take some minutes, and the simulator may open a window of its own.' 'Montando. Pode levar alguns minutos, e o simulador pode abrir uma janela sozinho.')
  $built = 'Packages/open-notam'
  if (Test-Path $built) { Remove-Item $built -Recurse -Force }
  & $Tool 'open-notam.xml' -nopause | Out-Host

  # The tool does not always say when something failed, so look at what it made.
  $missing = @(foreach ($part in 'manifest.json', 'layout.json', 'modules/OpenNOTAM.wasm', 'html_ui/InGamePanels/OpenNOTAM/OpenNOTAM.html') { if (!(Test-Path "$built/$part")) { $part } })
  if (!(Get-ChildItem "$built/InGamePanels" -Filter *.spb -ErrorAction SilentlyContinue)) { $missing += 'InGamePanels/*.spb' }
  $objects = @(Get-ChildItem 'PackageSources/SimObjects/Misc' -Directory -ErrorAction SilentlyContinue)
  foreach ($object in $objects) {
    $there = "$built/SimObjects/Misc/$($object.Name)"
    # One folder for each thing it does: model, model.off, model.haul and so on
    $versions = @(Get-ChildItem $object.FullName -Recurse -Filter *.gltf).Count
    if (!(Test-Path "$there/sim.cfg") -or @(Get-ChildItem $there -Recurse -Filter *.gltf -ErrorAction SilentlyContinue).Count -ne $versions) { $missing += "SimObjects/Misc/$($object.Name)" }
  }
  if ($missing) { throw ((Words 'The package tool did not make: ' 'A ferramenta do SDK nao gerou: ') + ($missing -join ', ') + (Words '. The first error above says why.' '. O primeiro erro acima diz o motivo.')) }
  $size = [math]::Round((Get-ChildItem $built -Recurse -File | Measure-Object Length -Sum).Sum / 1MB)
  Write-Host (Words "Built: $($objects.Count) objects, $size MB." "Montado: $($objects.Count) objetos, $size MB.")

  if ($Zip) {
    # The folder for Community, and next to it how to install it and the licences.
    Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
    Write-Host (Words 'Making the file to download. It can take some minutes.' 'Fazendo o arquivo para baixar. Pode levar alguns minutos.')
    $file = Join-Path $PSScriptRoot "open-notam-$((Get-Content 'VERSION' -Raw).Trim()).zip"
    if (Test-Path $file) { Remove-Item $file }
    $wanted = 0
    $archive = [IO.Compression.ZipFile]::Open($file, 'Create')
    try {
      foreach ($part in @{ From = 'zip'; To = '' }, @{ From = $built; To = 'open-notam/' }) {
        $root = (Resolve-Path $part.From).ProviderPath
        foreach ($one in Get-ChildItem $root -Recurse -File) {
          [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive, $one.FullName, $part.To + $one.FullName.Substring($root.Length + 1).Replace('\', '/'))
          $wanted += $one.Length
        }
      }
    } finally { $archive.Dispose() }
    $archive = [IO.Compression.ZipFile]::OpenRead($file)
    try { $inside = ($archive.Entries | Measure-Object Length -Sum).Sum } finally { $archive.Dispose() }
    if ($inside -ne $wanted) { throw (Words "$file is not complete. Is the disk full?" "$file nao esta completo. O disco esta cheio?") }
    $size = (Get-Item $file).Length
    if ($size -ge 2GB) { throw (Words "$file has $([math]::Round($size / 1MB)) MB, and GitHub takes less than 2048." "$file tem $([math]::Round($size / 1MB)) MB, e o GitHub aceita menos de 2048.") }
    Write-Host (Words "To download: $file, $([math]::Round($size / 1MB)) MB." "Para baixar: $file, $([math]::Round($size / 1MB)) MB.")
  }

  if (!$Community) {
    # The simulator writes down where it keeps its packages. One place for Steam, one for the Microsoft Store.
    $settings = @("$env:APPDATA\Microsoft Flight Simulator\UserCfg.opt", "$env:LOCALAPPDATA\Packages\Microsoft.FlightSimulator_8wekyb3d8bbwe\LocalCache\UserCfg.opt") | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($settings -and (Get-Content $settings -Raw) -match 'InstalledPackagesPath\s+"([^"]+)"') { $Community = Join-Path $Matches[1] 'Community' }
  }
  if (!$Community -or !(Test-Path $Community)) { throw (Words "It is ready in Packages\open-notam, but the Community folder was not found. Copy it there, or say where it is: build.cmd -Community `"D:\...\Community`"" "Esta pronto em Packages\open-notam, mas nao achei a pasta Community. Copie para la, ou diga onde ela esta: build.cmd -Community `"D:\...\Community`"") }
  $target = Join-Path $Community 'open-notam'
  if (Test-Path $target) { Remove-Item $target -Recurse -Force }
  Copy-Item $built $target -Recurse
  Write-Host (Words "Installed in $target. Start the simulator and look for the X in the toolbar." "Instalado em $target. Abra o simulador e procure o X na barra de ferramentas.")
} catch { Write-Host "$_" -ForegroundColor Red; exit 1 }
