# V4: three Nano Banana end-frame candidates per 15 s mark, built from the opening frame, the character reference,
# the gown sheet and the oximeter sheet, then centre-cropped to 1920x1080. No other processing.
param([int[]]$Ends = @(15..360 | Where-Object { $_ % 15 -eq 0 }))
# $R is the project root, laid out by skills/character-video-pipeline/scripts/new_project.py (this script sits in <root>\<video>\_build)
$R = (Resolve-Path "$PSScriptRoot\..\..").Path; $V = "$R\V4_nondelirium_woman"; $C = "$R\00_shared\characters\woman_v4"
$ff = "$env:LOCALAPPDATA\Flowframes\FlowframesData\pkgs\av\ffmpeg.exe"; $env:PYTHONUTF8 = '1'
foreach ($e in $Ends) {
    $tag = "end_$($e)s"; $run = "$V\02_frames\end\_takes\$tag"
    if (-not (Test-Path "$run\$($tag)_3.png")) {
        & "$R\_tools\hf_batch.ps1" -Model nano_banana_pro -PromptFile "$V\03_prompts\$($tag)_prompt.txt" `
            -Image "$V\02_frames\start\start_0s.png", "$C\woman_v4_ref.png", "$C\gown\sheet.png", "$R\00_shared\props\oximeter\sheet.png" `
            -Param aspect_ratio=16:9, resolution=2k -Count 3 -Out $run -Tag $tag -TimeoutMin 15 | Select-Object -Last 1
    }
    foreach ($i in 1..3) {
        if ((Test-Path "$run\$($tag)_$i.png") -and -not (Test-Path "$run\$($tag)_$($i)_169.png")) {
            & $ff -v error -y -i "$run\$($tag)_$i.png" -vf "crop='min(iw,ih*16/9)':'min(ih,iw*9/16)',scale=1920:1080:flags=lanczos" "$run\$($tag)_$($i)_169.png"
        }
    }
    "$tag done"
}
