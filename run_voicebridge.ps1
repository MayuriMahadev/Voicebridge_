param(
    [switch]$ui
)

# Run VoiceBridge meeting transcription from the project root.
# Usage: .\run_voicebridge.ps1
# To start the web UI and open Chrome: .\run_voicebridge.ps1 -ui

$venvPath = ".venv312"
$venvPython = Join-Path $venvPath "Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    $python312 = $null
    try {
        $python312 = (py -3.12 -c "import sys; print(sys.executable)").Trim()
    } catch {
        $python312 = $null
    }

    if (-not $python312) {
        Write-Error "Python 3.12 was not found. Install it with: winget install --id Python.Python.3.12 -e"
        exit 1
    }

    Write-Host "Creating compatible Python 3.12 environment..."
    & py -3.12 -m venv $venvPath
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed to create .venv312"
        exit $LASTEXITCODE
    }
}

Write-Host "Activating virtual environment..."
& (Join-Path $venvPath "Scripts\Activate.ps1")

$requirementsInstalled = $false
if (-not (Test-Path ".venv312\Lib\site-packages\fastapi")) {
    Write-Host "Installing dependencies..."
    python -m pip install --disable-pip-version-check --no-input -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Dependency installation failed. Run `python -m pip install --disable-pip-version-check --no-input -r requirements.txt` manually and try again."
        exit $LASTEXITCODE
    }
    $requirementsInstalled = $true
} else {
    Write-Host "Dependencies already installed. Skipping reinstall."
}

if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example. Please add your Hugging Face token in .env and rerun."
    exit 0
}

$audioFile = Join-Path $PSScriptRoot "audio\meeting.mp3"
if (-not (Test-Path $audioFile)) {
    Write-Error "Audio file not found: audio\meeting.mp3"
    Write-Host "Add your meeting recording to the audio folder and rerun."
    exit 1
}

if ((Get-Item $audioFile).Length -eq 0) {
    Write-Error "Audio file audio\meeting.mp3 is empty. Replace it with a valid MP3 file."
    exit 1
}

$ffmpegPath = Join-Path $PSScriptRoot "tools\ffmpeg-temp\ffmpeg-master-latest-win64-gpl\bin"
if (Test-Path $ffmpegPath) {
    $env:PATH = "$ffmpegPath;$env:PATH"
    Write-Host "Added FFmpeg to PATH: $ffmpegPath"
    $ffmpegExe = Join-Path $ffmpegPath "ffmpeg.exe"
    if (-not (Test-Path $ffmpegExe)) {
        Write-Warning "FFmpeg executable not found at $ffmpegExe. Audio decoding may fail."
    } else {
        try {
            & $ffmpegExe -hide_banner -loglevel error -i "audio\meeting.mp3" -f null - 2>$null | Out-Null
            if ($LASTEXITCODE -ne 0) {
                Write-Error "Audio file audio\meeting.mp3 appears invalid or unreadable. Replace it with a valid audio file."
                exit 1
            }
        } catch {
            Write-Error "Failed to validate audio file with FFmpeg. $_"
            exit 1
        }
    }
} else {
    Write-Warning "FFmpeg directory not found at $ffmpegPath. Audio decoding may fail."
}

$hugToken = $null
if (Test-Path ".env") {
    $tokenLine = Get-Content .env | Where-Object { $_ -match '^\s*HUGGINGFACE_TOKEN\s*=' } | Select-Object -First 1
    if ($tokenLine) {
        $value = $tokenLine -replace '^\s*HUGGINGFACE_TOKEN\s*=\s*', ''
        $value = $value.Trim()
        if ($value -and $value -ne 'your_huggingface_token_here') {
            $hugToken = $value
        }
    }
}

if ($ui) {
    Write-Host "Starting VoiceBridge web UI..."
    $url = 'http://127.0.0.1:8000/'
    $serverCommand = 'python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000'
    Start-Process -FilePath $env:ComSpec -ArgumentList '/k', $serverCommand
    Start-Sleep -Seconds 3
    Write-Host "Opening browser at $url"
    Start-Process 'chrome.exe' $url
    return
}

if ($hugToken) {
    Write-Host "Running VoiceBridge with speaker diarization..."
    python app.py --audio audio/meeting.mp3 --speaker-diarization --huggingface-token "$hugToken"
} else {
    Write-Host "HUGGINGFACE_TOKEN not set or not valid. Running transcription only."
    python app.py --audio audio/meeting.mp3
}
