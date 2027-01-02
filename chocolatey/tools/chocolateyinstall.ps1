$ErrorActionPreference = 'Stop'

$packageArgs = @{
  packageName    = 'printsplitter'
  fileType       = 'msi'
  url64bit       = 'https://github.com/zsqo/printsplitter-mcp/releases/download/v1.8.0/PrintSplitter-1.8.0-win-x64.msi'
  softwareName   = 'PrintSplitter*'
  checksum64     = 'A9E08DB645F403D209ABDC4D22B93C68B003BDD29C83B6DCE86DDA69A9DEE7CF'
  checksumType64 = 'sha256'
  silentArgs     = '/qn /norestart MSIRESTARTMANAGERCONTROL=Disable REBOOT=ReallySuppress'
  validExitCodes = @(0, 3010)
}

Install-ChocolateyPackage @packageArgs
