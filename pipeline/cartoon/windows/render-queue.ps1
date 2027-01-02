# Animalario render queue (runs every 5 min from Windows Task Scheduler, hidden).
# Renders every queue\*.job.json, then renames the job to .done or .failed (+ .log).
#   Remotion job: {"composition": "Ep32Short", "output": "ep32.mp4"}                     -> ..\renders\ep32.mp4
#   Blender job:  {"type": "blender", "folder": "blender\ep33", "script": "episode.py", "output": "ep33.mp4"}
#                 runs Blender (EEVEE, GPU) on <engine>\blender\ep33\episode.py; frames go to blender\ep33\frames
#                 (resumable: finished frames are skipped), the silent mp4 to ..\renders\ep33.mp4. ~4 h for 2:30.
$engine = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $engine
New-Item -ItemType Directory -Force -Path "queue", "..\renders" | Out-Null
$lock = Join-Path $engine "queue\.lock"
if ((Test-Path $lock) -and ((Get-Item $lock).LastWriteTime -gt (Get-Date).AddHours(-10))) { exit }
$jobs = @(Get-ChildItem -Path "queue" -Filter "*.job.json")
if ($jobs.Count -eq 0) { exit }
Set-Content -Path $lock -Value (Get-Date).ToString("s")

function Find-Blender {
  $c = @()
  foreach ($root in @("$env:ProgramFiles\Blender Foundation", "${env:ProgramFiles(x86)}\Blender Foundation")) {
    if (Test-Path $root) { $c += Get-ChildItem $root -Directory | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName "blender.exe" } }
  }
  # Microsoft Store Blender: the exe in WindowsApps can't be started directly; use its execution alias
  try { $p = Get-AppxPackage -Name "*Blender*" | Sort-Object Version -Descending | Select-Object -First 1
        if ($p) { $m = Get-AppxPackageManifest $p
          foreach ($a in @($m.Package.Applications.Application.Extensions.Extension | Where-Object { $_.Category -eq "windows.appExecutionAlias" } |
                   ForEach-Object { $_.AppExecutionAlias.ExecutionAlias.Alias })) { if ($a) { $c = @("$env:LOCALAPPDATA\Microsoft\WindowsApps\$a") + $c } } } } catch {}
  $c += "$env:LOCALAPPDATA\Microsoft\WindowsApps\blender.exe"
  foreach ($s in @("${env:ProgramFiles(x86)}\Steam", "$env:ProgramFiles\Steam", "C:\SteamLibrary", "D:\SteamLibrary")) { $c += "$s\steamapps\common\Blender\blender.exe" }
  $g = Get-Command blender.exe -ErrorAction SilentlyContinue; if ($g) { $c += $g.Source }
  return ($c | Where-Object { $_ -and (Test-Path $_) -and ($_ -notlike "*\Program Files\WindowsApps\*") } | Select-Object -First 1)
}

try {
  foreach ($j in $jobs) {
    $cfg = Get-Content $j.FullName -Raw | ConvertFrom-Json
    $base = $j.FullName.Substring(0, $j.FullName.Length - ".job.json".Length)
    $out = [System.IO.Path]::GetFullPath((Join-Path $engine ("..\renders\" + $cfg.output)))
    Set-Content -Path ($base + ".running") -Value (Get-Date).ToString("s")
    if ($cfg.type -eq "blender") {
      $bl = Find-Blender
      $dir = Join-Path $engine $cfg.folder
      if (-not $bl) { Set-Content -Path ($base + ".log") -Value "Blender not found" ; $ok = $false }
      else {
        Remove-Item $out -Force -ErrorAction SilentlyContinue
        & $bl -b -P (Join-Path $dir $cfg.script) -- (Join-Path $dir "frames") eevee mp4 $out *> ($base + ".log")
        $ok = ($LASTEXITCODE -eq 0) -and (Test-Path $out)
      }
    } else {
      if (-not (Test-Path "node_modules")) { & npm.cmd ci *> "queue\npm-install.log" }
      & npx.cmd remotion render src/index.ts $cfg.composition $out --codec h264 --crf 16 --gl=angle *> ($base + ".log")
      $ok = ($LASTEXITCODE -eq 0) -and (Test-Path $out)
    }
    Remove-Item ($base + ".running") -Force -ErrorAction SilentlyContinue
    $dest = $base + $(if ($ok) { ".done" } else { ".failed" })
    Remove-Item $dest -Force -ErrorAction SilentlyContinue
    Move-Item $j.FullName $dest -Force
    Set-Content -Path $lock -Value (Get-Date).ToString("s")
  }
} finally { Remove-Item $lock -Force -ErrorAction SilentlyContinue }
