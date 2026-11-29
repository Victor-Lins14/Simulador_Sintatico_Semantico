#!/usr/bin/env bash

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ" || exit 1

for teste in \
    testes/teste1_valido.txt \
    testes/teste2_escopo_valido.txt \
    testes/teste3_erro_lexico.txt \
    testes/teste4_erro_sintatico.txt \
    testes/teste5_erro_semantico.txt
do
    echo ""
    echo "############################################################"
    echo "EXECUTANDO: $teste"
    echo "############################################################"
    python3 main.py "$teste" || true
done
