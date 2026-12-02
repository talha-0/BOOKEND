# V4: 15 s clips chained from -From to -To seconds (same method as the V2 redo).
# Start frame of each clip = the previous clip's raw last frame, corrected per region by anchor_frame.py
# (room restored from the opening frame, face detail turned down to the reference, gown colour and pattern matched).
# The first clip starts on the opening frame itself. End frame = 02_frames\end\end_<e>s.png (Nano Banana, only cropped).
# The static mask is rebuilt from all clips made so far and limited to V2's mask of the same room, so it only shrinks.
# Stops if an end frame is missing or a clip fails.
param([int]$From = 0, [int]$To = 360)
# $R is the project root, laid out by skills/character-video-pipeline/scripts/new_project.py (this script sits in <root>\<video>\_build)
$R = (Resolve-Path "$PSScriptRoot\..\..").Path; $V = "$R\V4_nondelirium_woman"; $C = "$R\00_shared\characters\woman_v4"
$SK = "$env:USERPROFILE\.claude\skills\character-video-pipeline\scripts"; $env:PYTHONUTF8 = '1'
$ff = "$env:LOCALAPPDATA\Flowframes\FlowframesData\pkgs\av\ffmpeg.exe"; $ST = "$V\02_frames\start"; $mask = "$V\06_qc\static_mask.png"
for ($s = $From; $s -lt $To; $s += 15) {
    $e = $s + 15; $name = "wan$s-$($e)s"; $run = "$V\04_raw\_runs\$name"
    if (-not (Test-Path "$ST\start_$($s)s.png")) { "STOP: no start frame for $name"; exit 1 }
    if (-not (Test-Path "$V\02_frames\end\end_$($e)s.png")) { "STOP: no end frame for $name"; exit 1 }
    if (-not (Test-Path "$V\04_raw\$name.mp4")) {
        & "$R\_tools\hf_batch.ps1" -Model wan3_0 -PromptFile "$V\03_prompts\$($name)_en.txt" -StartImage "$ST\start_$($s)s.png" -EndImage "$V\02_frames\end\end_$($e)s.png" `
            -Param duration=15, resolution=1080p, aspect_ratio=16:9, generate_audio=true -Count 1 -Out $run -Tag $name -TimeoutMin 40 | Select-Object -Last 1
        if (-not (Test-Path "$run\$($name)_1.mp4")) { "FAILED $name"; exit 1 }
        Copy-Item "$run\$($name)_1.mp4" "$V\04_raw\$name.mp4"
    }
    python "$R\_tools\extract_frame.py" "$V\04_raw\$name.mp4" -o "$ST\start_$($e)s_raw.png" | Out-Null
    $clips = Get-ChildItem "$V\04_raw\wan*.mp4" | ForEach-Object { $_.FullName }
    python "$SK\anchor_frame.py" --make-mask "$V\06_qc\static_mask_own.png" --opening "$ST\start_0s.png" --ffmpeg $ff @clips | Out-Null
    python -c "import sys; from PIL import Image, ImageChops; a = Image.open(sys.argv[1]).convert('L'); b = Image.open(sys.argv[2]).convert('L').resize(a.size); ImageChops.darker(a, b).save(sys.argv[3])" "$V\06_qc\static_mask_own.png" "$R\V2_delirium_woman\_redo\static_mask.png" $mask
    $m = python "$SK\anchor_frame.py" "$ST\start_$($e)s_raw.png" "$ST\start_$($e)s.png" --opening "$ST\start_0s.png" --mask $mask --face 745,55,410,500 --face-ref "$C\woman_v4_ref.png" --garment-patch 790,610,360,100 --torso 330,470,1250,570 --garment-ref "$C\woman_v4_ref.png"
    "$name done | last frame: $m"
    Add-Content "$ST\correction_log.txt" "start_$($e)s: $m"
}
