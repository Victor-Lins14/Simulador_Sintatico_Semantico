"""Ponto de entrada CLI do Analisador Léxico, Sintático e Semântico."""

import os
import sys

from src.ast_nodes import formatar_arvore
from src.lexer import analisar_lexico
from src.parser import analisar_sintatico
from src.semantico import AnalisadorSemantico


def _configurar_saida_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def _imprimir_titulo(titulo: str) -> None:
    print("=" * 60)
    print(titulo)
    print("=" * 60)


def executar_analise(caminho_arquivo: str) -> int:
    """Executa as 3 fases de análise sobre o arquivo e retorna o código de saída."""
    if not os.path.isfile(caminho_arquivo):
        print(f"Erro: arquivo não encontrado: {caminho_arquivo}", file=sys.stderr)
        return 1

    with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
        codigo = arquivo.read()

    print(f"Arquivo analisado: {caminho_arquivo}\n")

    # 1. Análise Léxica
    _imprimir_titulo("1. ANALISE LEXICA (TOKENS)")
    tokens_lidos, erros_lexicos = analisar_lexico(codigo)
    if tokens_lidos:
        for tok in tokens_lidos:
            print(
                f"<{tok['tipo']}, {repr(tok['valor'])}> "
                f"[L{tok['linha']}:C{tok['coluna']}]"
            )
    else:
        print("(Nenhum token reconhecido)")

    if erros_lexicos:
        print("\nErros lexicos encontrados:")
        for erro in erros_lexicos:
            print(
                f"  - [{erro['fase']}] Linha {erro['linha']}, "
                f"Coluna {erro['coluna']}: {erro['mensagem']}"
            )
    print()

    # 2. Análise Sintática
    _imprimir_titulo("2. ANALISE SINTATICA (ARVORE DE DERIVACAO / AST)")
    ast, erros_sintaticos = analisar_sintatico(codigo)
    if ast is not None:
        print(formatar_arvore(ast))
    else:
        print("(Nao foi possivel construir a arvore sintatica)")

    if erros_sintaticos:
        print("\nErros sintaticos encontrados:")
        for erro in erros_sintaticos:
            print(
                f"  - [{erro['fase']}] Linha {erro['linha']}, "
                f"Coluna {erro['coluna']}: {erro['mensagem']}"
            )
    print()

    # 3. Análise Semântica
    _imprimir_titulo("3. ANALISE SEMANTICA (TABELA DE SIMBOLOS)")
    erros_semanticos: list[dict] = []
    if ast is not None and not erros_sintaticos:
        analisador = AnalisadorSemantico()
        tabela, erros_semanticos = analisador.analisar(ast)
        print(tabela.formatar_tabela())
    else:
        print("(Analise semantica ignorada devido a erros sintaticos)")

    if erros_semanticos:
        print("\nErros semanticos encontrados:")
        for erro in erros_semanticos:
            print(
                f"  - [{erro['fase']}] Linha {erro['linha']}, "
                f"Coluna {erro['coluna']}: {erro['mensagem']}"
            )
    print()

    # 4. Resumo Final
    todos_erros = erros_lexicos + erros_sintaticos + erros_semanticos
    _imprimir_titulo("4. RESUMO DA EXECUCAO")
    if not todos_erros:
        print("Nenhum erro encontrado nas fases lexica, sintatica e semantica.")
        print("RESULTADO: CODIGO ACEITO")
        return 0

    print(f"Total de erros encontrados: {len(todos_erros)}")
    for erro in todos_erros:
        print(
            f"  - [{erro['fase']}] [Linha {erro['linha']}, Coluna {erro['coluna']}] "
            f"{erro['mensagem']}"
        )
    print(f"RESULTADO: CODIGO REJEITADO ({len(todos_erros)} erro(s))")
    return 1


def main() -> None:
    _configurar_saida_utf8()
    if len(sys.argv) != 2:
        print("Uso: python main.py <caminho_do_arquivo>")
        print("Exemplo: python main.py testes/teste1_valido.txt")
        sys.exit(1)

    codigo_saida = executar_analise(sys.argv[1])
    sys.exit(codigo_saida)


if __name__ == "__main__":
    main()
