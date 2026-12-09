$ErrorActionPreference = 'Stop'
$Projeto = $PSScriptRoot
$Python = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
$DockerDesktop = 'C:\Program Files\Docker\Docker\Docker Desktop.exe'
$SerialProcess = $null
$FolderProcess = $null
$ComposeIniciado = $false
$Mutex = [System.Threading.Mutex]::new($false, 'Local\ThereminGroovyLauncher')
$locked = $false
$failed = $false
try {
    try { $locked = $Mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $locked = $true }
    if (-not $locked) { Write-Host 'Theremin ja esta em execucao.'; return }
    Set-Location -LiteralPath $Projeto
    Write-Host 'THEREMIN - GROOVY EDITION' -ForegroundColor Magenta
    foreach ($file in @($Python, 'hardware\serial_bridge.py', 'platform_services\folder_bridge.ps1', 'docker-compose.yml')) {
        if (-not (Test-Path -LiteralPath $file)) { throw "Arquivo nao encontrado: $file" }
    }
    if (-not (Get-Process 'Docker Desktop' -ErrorAction SilentlyContinue)) { Start-Process -FilePath $DockerDesktop }
    Write-Host 'Aguardando Docker e WSLg...'
    $ready = $false
    for ($i=0; $i -lt 90; $i++) {
        & wsl.exe -d Ubuntu -- sh -c 'docker info >/dev/null 2>&1 && test -S /mnt/wslg/PulseServer && test -S /mnt/wslg/.X11-unix/X0'
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
        Start-Sleep -Seconds 2
    }
    if (-not $ready) { throw 'Docker ou WSLg indisponivel.' }
    $WslProjeto = (& wsl.exe -d Ubuntu -- pwd | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or -not $WslProjeto) { throw 'Falha ao localizar projeto.' }
    if (Get-NetTCPConnection -LocalPort 7000 -State Listen -ErrorAction SilentlyContinue) { throw 'Porta 7000 ocupada. Encerre a ponte serial anterior.' }
    Write-Host 'Iniciando Serial Bridge...'
    $SerialProcess = Start-Process -FilePath $Python -ArgumentList '-u hardware\serial_bridge.py' -WorkingDirectory $Projeto -WindowStyle Hidden -PassThru
    $ready = $false
    for ($i=0; $i -lt 30; $i++) {
        if ($SerialProcess.HasExited) { throw 'Serial Bridge encerrou inesperadamente.' }
        if (Get-NetTCPConnection -LocalPort 7000 -State Listen -OwningProcess $SerialProcess.Id -ErrorAction SilentlyContinue) { $ready = $true; break }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ready) { throw 'Serial Bridge indisponivel.' }
    Write-Host 'Iniciando Folder Bridge...'
    $FolderProcess = Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File "platform_services\folder_bridge.ps1"' -WorkingDirectory $Projeto -WindowStyle Hidden -PassThru
    Start-Sleep -Seconds 1
    if ($FolderProcess.HasExited) { throw 'Folder Bridge encerrou inesperadamente.' }
    Write-Host 'Iniciando Theremin...'
    $ComposeIniciado = $true
    & wsl.exe -d Ubuntu --cd "$WslProjeto" -- docker compose up --abort-on-container-exit --exit-code-from theremin
    if ($LASTEXITCODE -ne 0) { throw 'Theremin encerrou com erro.' }
} catch {
    $failed = $true
    Write-Host $_.Exception.Message -ForegroundColor Red
} finally {
    if ($ComposeIniciado) { try { & wsl.exe -d Ubuntu --cd "$WslProjeto" -- docker compose down } catch { Write-Warning $_ } }
    foreach ($p in @($SerialProcess, $FolderProcess)) {
        if ($p -and -not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
    }
    if ($locked) { $Mutex.ReleaseMutex() }
    $Mutex.Dispose()
}
if ($failed) { Read-Host 'Pressione ENTER para encerrar'; exit 1 }
