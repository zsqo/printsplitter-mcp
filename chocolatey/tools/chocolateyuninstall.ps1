$ErrorActionPreference = 'Stop'

# Pure-ASCII Unicode construction for localized DisplayName (U+591A..U+5668) so BOM-less PS 5.1 works identically on US/EN and ZH Windows VMs
$localizedSoftwareName = 'PrintSplitter ' + (-join ([char[]]@(0x591A, 0x6253, 0x5370, 0x673A, 0x8C03, 0x5EA6, 0x5668))) + '*'

$packageArgs = @{
  packageName    = 'printsplitter'
  softwareName   = $localizedSoftwareName
  fileType       = 'msi'
  silentArgs     = '/qn /norestart MSIRESTARTMANAGERCONTROL=Disable REBOOT=ReallySuppress'
  validExitCodes = @(0, 3010)
}

[array]$key = Get-UninstallRegistryKey -SoftwareName $localizedSoftwareName
if ($key.Count -eq 0) {
  [array]$key = Get-UninstallRegistryKey -SoftwareName 'PrintSplitter*'
}
if ($key.Count -gt 1) {
  $msiOnly = @($key | Where-Object { $_.WindowsInstaller -eq 1 -or $_.UninstallString -match '(?i)msiexec' })
  if ($msiOnly.Count -eq 1) {
    [array]$key = $msiOnly
  }
}

if ($key.Count -eq 1) {
  $key | ForEach-Object {
    $msiProductCode = $_.PSChildName
    if ($msiProductCode -notmatch '^\{[0-9A-Fa-f-]{36}\}$' -and $_.UninstallString -match '(\{[0-9A-Fa-f-]{36}\})') {
      $msiProductCode = $Matches[1]
    }
    $packageArgs['silentArgs'] = "$msiProductCode $($packageArgs['silentArgs'])"
    $packageArgs['file'] = ''
    Uninstall-ChocolateyPackage @packageArgs
  }
} elseif ($key.Count -eq 0) {
  Write-Warning "$($packageArgs.packageName) has already been uninstalled by other means."
} elseif ($key.Count -gt 1) {
  Write-Warning "$($key.Count) matches found!"
  Write-Warning 'To prevent accidental data loss, no programs will be uninstalled.'
  Write-Warning 'Please alert package maintainer the following keys were matched:'
  $key | ForEach-Object { Write-Warning "- $($_.DisplayName)" }
}
