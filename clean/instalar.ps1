# Instala a tradução PT-BR do BioShock 2: Legacy Edition (pasta BioShock 2 Remastered): acha o jogo na Steam e copia a pasta escolhida.
# Faz só o que o LEIA-ME manda fazer à mão. Para desfazer: Steam > Verificar integridade dos arquivos.
param([string]$Jogo)
$ErrorActionPreference = 'Stop'
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path

function Achar-Jogo {
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    if (-not $steam) { return $null }
    $libs = @($steam)
    $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
    if (Test-Path $vdf) {
        $libs += Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' |
            ForEach-Object { $_.Matches[0].Groups[1].Value -replace '\\\\', '\' }
    }
    foreach ($lib in $libs) {
        $p = Join-Path $lib 'steamapps\common\BioShock 2 Remastered'
        if (Test-Path (Join-Path $p 'ContentBaked\pc\Localizedint.lbf')) { return $p }
    }
    return $null
}

if (-not $Jogo) { $Jogo = Achar-Jogo }
if (-not $Jogo) {
    Write-Host 'Não achei o BioShock 2: Legacy Edition na Steam (pasta BioShock 2 Remastered).'
    $Jogo = Read-Host 'Cole aqui o caminho da pasta do jogo (Steam > Gerenciar > Ver arquivos locais)'
}
if (-not (Test-Path (Join-Path $Jogo 'ContentBaked\pc\Localizedint.lbf'))) {
    throw "Essa pasta não parece ser a do BioShock 2: Legacy Edition: $Jogo"
}
if (Get-Process -Name 'Bioshock2HD' -ErrorAction SilentlyContinue) { throw 'Feche o jogo antes de instalar.' }

$opcoes = @(Get-ChildItem $aqui -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'ContentBaked') })
Write-Host "Jogo: $Jogo`n"
for ($i = 0; $i -lt $opcoes.Count; $i++) { Write-Host "  $($i + 1). $($opcoes[$i].Name)" }
$n = [int](Read-Host "`nQual opção? (número)") - 1
if ($n -lt 0 -or $n -ge $opcoes.Count) { throw 'Opção inválida.' }

Copy-Item -Path (Join-Path $opcoes[$n].FullName 'ContentBaked') -Destination $Jogo -Recurse -Force
Write-Host "`nPronto: $($opcoes[$n].Name) instalada. Pode abrir o jogo."
