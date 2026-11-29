$ErrorActionPreference = "Continue"

$raiz = Split-Path -Parent $PSScriptRoot
Push-Location $raiz

try {
    $testes = @(
        "testes/teste1_valido.txt",
        "testes/teste2_escopo_valido.txt",
        "testes/teste3_erro_lexico.txt",
        "testes/teste4_erro_sintatico.txt",
        "testes/teste5_erro_semantico.txt"
    )

    foreach ($teste in $testes) {
        Write-Host ""
        Write-Host "############################################################"
        Write-Host "EXECUTANDO: $teste"
        Write-Host "############################################################"
        python main.py $teste
    }
} finally {
    Pop-Location
}
