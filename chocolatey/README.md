# PrintSplitter Chocolatey Package (`community.chocolatey.org`)

Official Chocolatey Community Repository (CCR) package definition for **PrintSplitter** (`printsplitter` `v1.8.0`, Windows x64 MSI).

## Package Layout

- `printsplitter.nuspec` — CCR-compliant NuSpec metadata (UTF-8 without BOM)
- `tools/chocolateyinstall.ps1` — Silent per-machine MSI install enforcing `MSIRESTARTMANAGERCONTROL=Disable REBOOT=ReallySuppress`
- `tools/chocolateyuninstall.ps1` — Clean silent MSI uninstall resolving the registered MSI `ProductCode`
- `tools/VERIFICATION.txt` — Moderator checksum and Certum Authenticode verification instructions

## Local Pack & Smoke Test

Run from an elevated PowerShell prompt in a temporary directory outside the working tree:

```powershell
$packOut = Join-Path $env:TEMP 'printsplitter-choco-test'
New-Item -ItemType Directory -Path $packOut -Force | Out-Null

choco pack .\installer\chocolatey\printsplitter.nuspec --outputdirectory $packOut
choco install printsplitter -dv -y --source $packOut
choco uninstall printsplitter -dv -y
```

## Publishing to Chocolatey Community Repository

1. Run the cross-manifest parity gate first:
   ```powershell
   python -m unittest tests/operations/test_package_manager_manifests.py -v
   ```
2. Pack and push with a CCR API key configured exclusively on the release workstation:
   ```powershell
   choco pack .\installer\chocolatey\printsplitter.nuspec --outputdirectory $env:TEMP
   choco push (Join-Path $env:TEMP 'printsplitter.1.8.0.nupkg') --source https://push.chocolatey.org/
   ```
