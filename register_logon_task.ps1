param(
    [string]$TaskName = "Skport_Signin Sign-In",
    [ValidateRange(0, 2147483647)][int]$DelaySeconds = 90,
    [string]$LaunchContext,
    [switch]$RunNow,
    [switch]$NoPause
)

$ErrorActionPreference = "Stop"

function Test-IsAdministrator {
    $currentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentIdentity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Get-ScheduledLaunchArguments {
    param(
        [string]$ScriptRoot
    )
    $escapedScriptRoot = $ScriptRoot.Replace("'", "''")
    $command = @"
Set-Location -LiteralPath '$escapedScriptRoot'
if (Test-Path '.\skport_signin.exe') {
    & '.\skport_signin.exe' run
    exit `$LASTEXITCODE
}
if (Test-Path '.\.venv\Scripts\python.exe') {
    & '.\.venv\Scripts\python.exe' -c "import sys" 2>`$null
    if (`$LASTEXITCODE -eq 0) {
        & '.\.venv\Scripts\python.exe' -m skport_signin run
        exit `$LASTEXITCODE
    }
}
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -m skport_signin run
    exit `$LASTEXITCODE
}
& python -m skport_signin run
exit `$LASTEXITCODE
"@

    if ($LaunchContext) {
        $command = @"
`$ErrorActionPreference = 'Stop'
`$launch = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('$LaunchContext')) | ConvertFrom-Json
Set-Location -LiteralPath `$launch.root
`$env:SKPORT_SIGNIN_BASE_DIR = `$launch.base
`$env:SKPORT_SIGNIN_CONFIG = `$launch.config
if (`$launch.packaged) {
    & `$launch.executable run
} else {
    & `$launch.executable -m skport_signin run
}
exit `$LASTEXITCODE
"@
    }
    $encodedCommand = [Convert]::ToBase64String([System.Text.Encoding]::Unicode.GetBytes($command))
    return "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -EncodedCommand $encodedCommand"
}

function New-SigninAction {
    param([string]$ScriptRoot)

    # A console host can flash before PowerShell processes -WindowStyle Hidden.
    if ($LaunchContext) {
        $launch = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($LaunchContext)) | ConvertFrom-Json
        $panel = Join-Path $launch.root 'Skport.exe'
        if ($launch.packaged -and (Test-Path -LiteralPath $panel -PathType Leaf)) {
            $arguments = '--base-dir "{0}" --config "{1}" run' -f $launch.base, $launch.config
            return New-ScheduledTaskAction -Execute $panel -WorkingDirectory $launch.root -Argument $arguments
        }
        $pythonw = Join-Path (Split-Path -Parent $launch.executable) 'pythonw.exe'
        if (-not $launch.packaged -and (Test-Path -LiteralPath $pythonw -PathType Leaf)) {
            $arguments = '-m skport_signin --base-dir "{0}" --config "{1}" run' -f $launch.base, $launch.config
            return New-ScheduledTaskAction -Execute $pythonw -WorkingDirectory $launch.root -Argument $arguments
        }
    } else {
        $panel = Join-Path $ScriptRoot 'Skport.exe'
        if (Test-Path -LiteralPath $panel -PathType Leaf) {
            return New-ScheduledTaskAction -Execute $panel -WorkingDirectory $ScriptRoot -Argument 'run'
        }
        $pythonw = Join-Path $ScriptRoot '.venv\Scripts\pythonw.exe'
        if ((Test-Path -LiteralPath $pythonw) -and -not (Test-Path -LiteralPath (Join-Path $ScriptRoot 'skport_signin.exe'))) {
            return New-ScheduledTaskAction -Execute $pythonw -WorkingDirectory $ScriptRoot -Argument '-m skport_signin run'
        }
    }
    $scheduledArguments = Get-ScheduledLaunchArguments -ScriptRoot $ScriptRoot
    return New-ScheduledTaskAction -Execute "powershell.exe" -Argument $scheduledArguments
}
if (-not (Test-IsAdministrator)) {
    $selfPath = $MyInvocation.MyCommand.Path
    $elevatedArguments = @(
        "-NoProfile"
        "-ExecutionPolicy"
        "Bypass"
        "-File"
        "`"$selfPath`""
        "-TaskName"
        "`"$TaskName`""
        "-DelaySeconds"
        $DelaySeconds
    )
    if ($LaunchContext) {
        $elevatedArguments += @("-LaunchContext", $LaunchContext)
    }
    if ($RunNow) { $elevatedArguments += "-RunNow" }
    if ($NoPause) {
        $elevatedArguments += "-NoPause"
    }

    try {
        Write-Host "Elevation requested. Approve the UAC prompt to register the scheduled task."
        $proc = Start-Process `
            -FilePath "powershell.exe" `
            -ArgumentList $elevatedArguments `
            -WindowStyle Hidden `
            -Verb RunAs `
            -PassThru `
            -Wait
        exit $proc.ExitCode
    }
    catch {
        throw "Administrator permission is required to register the scheduled task."
    }
}

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$action = New-SigninAction -ScriptRoot $scriptRoot
$delaySpan = [TimeSpan]::FromSeconds($DelaySeconds)
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$triggers = @(
    (New-ScheduledTaskTrigger -AtLogOn -User $user -RandomDelay $delaySpan)
    (New-ScheduledTaskTrigger -Daily -At ([DateTime]::Today.AddHours(12)) -RandomDelay $delaySpan)
    (New-ScheduledTaskTrigger -Daily -At ([DateTime]::Today.AddHours(20)) -RandomDelay $delaySpan)
)
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 3 `
    -RestartInterval ([TimeSpan]::FromMinutes(15)) `
    -ExecutionTimeLimit ([TimeSpan]::FromMinutes(10)) `
    -MultipleInstances IgnoreNew

Register-ScheduledTask `
    -TaskName $TaskName `
    -Principal $principal `
    -Action $action `
    -Trigger $triggers `
    -Settings $settings `
    -Description "Run Skport_Signin at logon and daily with a Task Scheduler delay and skip sites already completed today." `
    -Force

Write-Host "Registered task: $TaskName"
if ($RunNow) {
    Start-ScheduledTask -TaskName $TaskName
}
if (-not $NoPause) {
    PAUSE
}
