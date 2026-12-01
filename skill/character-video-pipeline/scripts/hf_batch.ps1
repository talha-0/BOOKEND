<#
Run one Higgsfield job N times in parallel, download the results, and optionally tile them into a
contact sheet. Windows PowerShell twin of hf_batch.py: use it when Python can't see the CLI
(the Microsoft Store Python hides AppData\Roaming\npm, where npm installs the CLI).

  .\hf_batch.ps1 -Model soul_cinematic -PromptFile woman.txt -Param aspect_ratio=16:9,quality=2k `
      -Count 4 -Out characters\woman\_candidates\soul -Tag soul -Sheet
  .\hf_batch.ps1 -Model nano_banana_pro -PromptFile add_person.txt -Image scene.png,face.png `
      -Param aspect_ratio=16:9,resolution=2k -Count 4 -Out cand -Tag place -Sheet
  .\hf_batch.ps1 -Model wan3_0 -PromptFile wan45-75s_en.txt -StartImage start_45s.png -EndImage end_75s.png `
      -Param duration=30,resolution=1080p,aspect_ratio=16:9,generate_audio=false -Count 1 -Out V2\04_raw -Tag wan45-75s

Image order matters: the first -Image is "the first image" in a Nano Banana prompt.

The -Out folder becomes a self-contained run folder: <tag>_prompt.txt, copies of the input images
(input1_..., input2_..., input-start_..., input-end_...), the outputs, <tag>_jobs.json and <tag>_run.md
with the command to reproduce the run. Give every run its own folder.
#>
param(
    [Parameter(Mandatory)] [string]$Model,
    [Parameter(Mandatory)] [string]$PromptFile,
    [string[]]$Image = @(),
    [string]$StartImage,
    [string]$EndImage,
    [string[]]$Param = @(),
    [int]$Count = 4,
    [Parameter(Mandatory)] [string]$Out,
    [Parameter(Mandatory)] [string]$Tag,
    [switch]$Sheet,
    [int]$TimeoutMin = 20
)
$ErrorActionPreference = 'Stop'

if (-not (Get-Command higgsfield -ErrorAction SilentlyContinue)) {
    throw 'Higgsfield CLI not found. Install it and run "higgsfield auth login".'
}
$promptText = (Get-Content -LiteralPath $PromptFile -Raw).Trim()
New-Item -ItemType Directory -Force -Path $Out | Out-Null
$outDir = (Resolve-Path -LiteralPath $Out).Path

# The run folder is self-contained: the prompt, copies of the exact input images (numbered in the
# order they are passed), the outputs, the job log and a run file with the command to reproduce it.
function Copy-Input([string]$path, [string]$label) {
    $src = (Resolve-Path -LiteralPath $path).Path
    $leaf = Split-Path $src -Leaf
    # Generic names (sheet.png, ref.png...) get their folder name so the copy says what it is
    if ([IO.Path]::GetFileNameWithoutExtension($leaf) -in @('sheet', 'ref', 'face', 'scene', 'turnaround', 'image')) {
        $leaf = "{0}_{1}" -f (Split-Path (Split-Path $src -Parent) -Leaf), $leaf
    }
    $dst = Join-Path $outDir ("{0}_{1}" -f $label, $leaf)
    if ($src -ne $dst) { Copy-Item -LiteralPath $src -Destination $dst -Force }
    [pscustomobject]@{ label = $label; file = (Split-Path $dst -Leaf); path = $dst; source = $src }
}
$inputs = @(); $n = 0
foreach ($img in $Image) { $n++; $inputs += Copy-Input $img "input$n" }
if ($StartImage) { $inputs += Copy-Input $StartImage 'input-start' }
if ($EndImage) { $inputs += Copy-Input $EndImage 'input-end' }
Set-Content -LiteralPath (Join-Path $outDir "$($Tag)_prompt.txt") -Value $promptText -Encoding utf8

# The prompt goes on stdin: Windows PowerShell 5.1 mangles double quotes inside native arguments.
$cliArgs = @('generate', 'create', $Model)
foreach ($in in $inputs) {
    switch ($in.label) {
        'input-start' { $cliArgs += @('--start-image', $in.path) }
        'input-end' { $cliArgs += @('--end-image', $in.path) }
        default { $cliArgs += @('--image', $in.path) }
    }
}
foreach ($kv in $Param) {
    if ($kv -notmatch '^([^=]+)=(.*)$') { throw "-Param needs key=value, got '$kv'" }
    $cliArgs += @("--$($Matches[1])", $Matches[2])
}
$cliArgs += @('--wait', '--wait-timeout', "$($TimeoutMin)m", '--json')

$imgList = @($inputs | Where-Object { $_.label -like 'input[0-9]*' } | ForEach-Object { $_.file }) -join ','
$rerun = ".\hf_batch.ps1 -Model $Model -PromptFile $($Tag)_prompt.txt"
if ($imgList) { $rerun += " -Image $imgList" }
foreach ($in in $inputs) { if ($in.label -eq 'input-start') { $rerun += " -StartImage $($in.file)" } elseif ($in.label -eq 'input-end') { $rerun += " -EndImage $($in.file)" } }
if ($Param) { $rerun += " -Param " + ($Param -join ',') }
$rerun += " -Count $Count -Out . -Tag $($Tag)_rerun"
$run = @("# Run: $Tag", "", "- Date: $(Get-Date -Format 'yyyy-MM-dd HH:mm')", "- Model: $Model",
         "- Settings: $(if ($Param) { $Param -join ', ' } else { 'defaults' })", "- Count: $Count",
         "- Prompt: $($Tag)_prompt.txt", "- Inputs, in the order given:")
if ($inputs.Count -eq 0) { $run += "  - none (text only)" }
foreach ($in in $inputs) { $run += "  - $($in.label): $($in.file)  (copied from $($in.source))" }
$run += @("- Outputs: $($Tag)_1... and $($Tag)_jobs.json", "", "Re-run from this folder (hf_batch.ps1 is in the project's _tools):", "", '```', $rerun, '```')
Set-Content -LiteralPath (Join-Path $outDir "$($Tag)_run.md") -Value $run -Encoding utf8

Write-Output "Submitting $Count x $Model ..."
$running = 1..$Count | ForEach-Object {
    Start-Job -ArgumentList $promptText, $cliArgs -ScriptBlock {
        param($jobPrompt, $jobArgs)
        $OutputEncoding = New-Object System.Text.UTF8Encoding $false
        ($jobPrompt | & higgsfield @jobArgs 2>&1 | Out-String)
    }
}
$running | Wait-Job | Out-Null

$log = @(); $files = @(); $n = 0
foreach ($j in $running) {
    $n++
    $raw = Receive-Job $j
    Remove-Job $j
    $start = $raw.IndexOf('[')
    $parsed = $null
    if ($start -ge 0) { try { $parsed = $raw.Substring($start) | ConvertFrom-Json } catch { $parsed = $null } }
    if (-not $parsed) {
        Write-Output "  $($Tag)_$($n): FAILED - $($raw.Trim())"
        $log += [pscustomobject]@{ n = $n; error = $raw.Trim() }
        continue
    }
    $job = @($parsed)[0]
    if ($job.status -ne 'completed' -or -not $job.result_url -or $job.result_url -notmatch '^https://') {
        Write-Output "  $($Tag)_$($n): status $($job.status)"
        $log += [pscustomobject]@{ n = $n; id = $job.id; status = $job.status }
        continue
    }
    $ext = [IO.Path]::GetExtension(([Uri]$job.result_url).AbsolutePath)
    if (-not $ext) { $ext = '.bin' }
    $dest = Join-Path $outDir "$($Tag)_$n$ext"
    if (Test-Path -LiteralPath $dest) { $dest = Join-Path $outDir "$($Tag)_$($n)_$($job.id.Substring(0, 8))$ext" }
    Invoke-WebRequest -Uri $job.result_url -OutFile $dest -UseBasicParsing
    $size = ''
    if ($job.params.width) { $size = "$($job.params.width)x$($job.params.height)" }
    Write-Output ("  {0}  {1}" -f (Split-Path $dest -Leaf), $size)
    $files += $dest
    $log += [pscustomobject]@{ n = $n; id = $job.id; status = $job.status; url = $job.result_url
                               file = (Split-Path $dest -Leaf); width = $job.params.width; height = $job.params.height }
}

$inputLog = @($inputs | ForEach-Object { [pscustomobject]@{ label = $_.label; file = $_.file; source = $_.source } })
[pscustomobject]@{ model = $Model; settings = $Param; inputs = $inputLog; prompt = $promptText; jobs = $log } |
    ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $outDir "$($Tag)_jobs.json") -Encoding utf8

if ($Sheet -and $files.Count -gt 0) {
    $sheetScript = Join-Path $PSScriptRoot 'contact_sheet.py'
    $sheetOut = Join-Path $outDir "$($Tag)_sheet.jpg"
    $py = Get-Command python -ErrorAction SilentlyContinue
    if ($py -and (Test-Path -LiteralPath $sheetScript)) {
        $cols = 2
        if ($files.Count -eq 1) { $cols = 1 }
        & python $sheetScript @files --cols $cols -o $sheetOut | Out-Null
        Write-Output "Sheet: $sheetOut"
    } else {
        Write-Output 'Sheet skipped: python or contact_sheet.py not found.'
    }
}
Write-Output "$($files.Count) of $Count saved to $outDir"
