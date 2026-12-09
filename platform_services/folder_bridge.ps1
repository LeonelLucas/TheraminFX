$Pasta = Join-Path $PSScriptRoot "..\gravacoes"
$Pasta = [System.IO.Path]::GetFullPath($Pasta)
$Sinal = Join-Path $Pasta ".open_folder"

Write-Host "Folder Bridge iniciado"
Write-Host "Monitorando: $Pasta"

while ($true) {
    if (Test-Path -LiteralPath $Sinal) {
        Remove-Item -LiteralPath $Sinal -Force
        Start-Process explorer.exe -ArgumentList "`"$Pasta`""
    }

    Start-Sleep -Milliseconds 200
}
