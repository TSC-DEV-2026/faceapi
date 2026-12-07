$ErrorActionPreference = "Stop"

$port = 5436
$listeners = [System.Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
if ($listeners | Where-Object { $_.Port -eq $port }) {
    Write-Host "O banco já está acessível na porta $port."
    exit 0
}

$ssh = Get-Command ssh -ErrorAction SilentlyContinue
if (-not $ssh) {
    throw "Não encontrei o ssh para acessar o banco."
}

$key = Join-Path $env:USERPROFILE ".ssh\id_ed25519"
if (-not (Test-Path $key)) {
    throw "Não encontrei a chave SSH em $key."
}

Write-Host "Banco da Face API em 127.0.0.1:$port. Feche esta janela para encerrar."
& $ssh.Source @(
    "-N",
    "-i", $key,
    "-o", "ExitOnForwardFailure=yes",
    "-o", "ServerAliveInterval=30",
    "-L", "${port}:127.0.0.1:${port}",
    "root@2.24.107.120"
)
