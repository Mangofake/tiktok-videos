# Animalario render queue (runs every 5 min from Windows Task Scheduler, hidden).
# Renders every queue\*.job.json  ->  ..\renders\<output>, then renames the job to .done or .failed (+ .log).
$engine = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $engine
New-Item -ItemType Directory -Force -Path "queue", "..\renders" | Out-Null
$lock = Join-Path $engine "queue\.lock"
if ((Test-Path $lock) -and ((Get-Item $lock).LastWriteTime -gt (Get-Date).AddHours(-3))) { exit }
$jobs = @(Get-ChildItem -Path "queue" -Filter "*.job.json")
if ($jobs.Count -eq 0) { exit }
Set-Content -Path $lock -Value (Get-Date).ToString("s")
try {
  if (-not (Test-Path "node_modules")) { & npm.cmd ci *> "queue\npm-install.log" }
  foreach ($j in $jobs) {
    $cfg = Get-Content $j.FullName -Raw | ConvertFrom-Json
    $base = $j.FullName.Substring(0, $j.FullName.Length - ".job.json".Length)
    $out = Join-Path $engine ("..\renders\" + $cfg.output)
    Set-Content -Path ($base + ".running") -Value (Get-Date).ToString("s")
    & npx.cmd remotion render src/index.ts $cfg.composition $out --codec h264 --crf 16 --gl=angle *> ($base + ".log")
    $ok = ($LASTEXITCODE -eq 0) -and (Test-Path $out)
    Remove-Item ($base + ".running") -Force -ErrorAction SilentlyContinue
    $dest = $base + $(if ($ok) { ".done" } else { ".failed" })
    Remove-Item $dest -Force -ErrorAction SilentlyContinue
    Move-Item $j.FullName $dest -Force
  }
} finally { Remove-Item $lock -Force -ErrorAction SilentlyContinue }
