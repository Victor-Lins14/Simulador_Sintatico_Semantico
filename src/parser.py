"""Especificação da Gramática Livre de Contexto e analisador sintático via PLY (yacc)."""

import os
import sys
from typing import Optional
import ply.yacc as yacc

from src.ast_nodes import (
    Atribuicao,
    Bloco,
    Condicional,
    Declaracao,
    Identificador,
    Literal,
    OpBinaria,
    OpUnaria,
    Programa,
    Repeticao,
)
from src.lexer import calcular_coluna, criar_lexer, tokens

# Precedência dos operadores (da menor para a maior)
precedence = (
    ("left", "OU"),
    ("left", "E"),
    ("left", "IGUAL", "DIFERENTE"),
    ("left", "MENOR", "MENOR_IGUAL", "MAIOR", "MAIOR_IGUAL"),
    ("left", "MAIS", "MENOS"),
    ("left", "VEZES", "DIVIDE"),
    ("right", "NAO", "UMINUS"),
)

_texto_atual: str = ""
_erros_sintaticos: list[dict] = []
_parser_cache = None


def _col(lexpos: int) -> int:
    return calcular_coluna(_texto_atual, lexpos)


def p_programa(p):
    """programa : lista_comandos"""
    p[0] = Programa(p[1])


def p_lista_comandos_rec(p):
    """lista_comandos : lista_comandos comando"""
    p[0] = p[1] + [p[2]]


def p_lista_comandos_vazio(p):
    """lista_comandos : """
    p[0] = []


def p_comando(p):
    """comando : declaracao
               | atribuicao
               | condicional
               | repeticao
               | bloco"""
    p[0] = p[1]


def p_bloco(p):
    """bloco : ABRE_CHAVE lista_comandos FECHA_CHAVE"""
    p[0] = Bloco(p[2], p.lineno(1), _col(p.lexpos(1)))


def p_tipo(p):
    """tipo : INT
            | FLOAT
            | BOOL"""
    p[0] = (p[1], p.lineno(1), _col(p.lexpos(1)))


def p_declaracao_simples(p):
    """declaracao : tipo IDENT PONTO_VIRGULA"""
    nome_tipo, linha, coluna = p[1]
    p[0] = Declaracao(nome_tipo, p[2], None, linha, coluna)


def p_declaracao_init(p):
    """declaracao : tipo IDENT ATRIB expressao PONTO_VIRGULA"""
    nome_tipo, linha, coluna = p[1]
    p[0] = Declaracao(nome_tipo, p[2], p[4], linha, coluna)


def p_atribuicao(p):
    """atribuicao : IDENT ATRIB expressao PONTO_VIRGULA"""
    p[0] = Atribuicao(p[1], p[3], p.lineno(1), _col(p.lexpos(1)))


def p_condicional_if(p):
    """condicional : IF ABRE_PAR expressao FECHA_PAR bloco"""
    p[0] = Condicional(p[3], p[5], None, p.lineno(1), _col(p.lexpos(1)))


def p_condicional_if_else(p):
    """condicional : IF ABRE_PAR expressao FECHA_PAR bloco ELSE bloco"""
    p[0] = Condicional(p[3], p[5], p[7], p.lineno(1), _col(p.lexpos(1)))


def p_repeticao(p):
    """repeticao : WHILE ABRE_PAR expressao FECHA_PAR bloco"""
    p[0] = Repeticao(p[3], p[5], p.lineno(1), _col(p.lexpos(1)))


def p_expressao_binaria(p):
    """expressao : expressao MAIS expressao
                 | expressao MENOS expressao
                 | expressao VEZES expressao
                 | expressao DIVIDE expressao
                 | expressao IGUAL expressao
                 | expressao DIFERENTE expressao
                 | expressao MENOR expressao
                 | expressao MENOR_IGUAL expressao
                 | expressao MAIOR expressao
                 | expressao MAIOR_IGUAL expressao
                 | expressao E expressao
                 | expressao OU expressao"""
    p[0] = OpBinaria(p[2], p[1], p[3], p.lineno(2), _col(p.lexpos(2)))


def p_expressao_unaria_nao(p):
    """expressao : NAO expressao"""
    p[0] = OpUnaria(p[1], p[2], p.lineno(1), _col(p.lexpos(1)))


def p_expressao_uminus(p):
    """expressao : MENOS expressao %prec UMINUS"""
    p[0] = OpUnaria(p[1], p[2], p.lineno(1), _col(p.lexpos(1)))


def p_expressao_grupo(p):
    """expressao : ABRE_PAR expressao FECHA_PAR"""
    p[0] = p[2]


def p_expressao_int(p):
    """expressao : NUM_INT"""
    p[0] = Literal("int", p[1], p.lineno(1), _col(p.lexpos(1)))


def p_expressao_float(p):
    """expressao : NUM_FLOAT"""
    p[0] = Literal("float", p[1], p.lineno(1), _col(p.lexpos(1)))


def p_expressao_bool(p):
    """expressao : TRUE
                 | FALSE"""
    p[0] = Literal("bool", p[1] == "true", p.lineno(1), _col(p.lexpos(1)))


def p_expressao_ident(p):
    """expressao : IDENT"""
    p[0] = Identificador(p[1], p.lineno(1), _col(p.lexpos(1)))


def p_error(p):
    if p is not None:
        _erros_sintaticos.append(
            {
                "fase": "SINTATICO",
                "linha": p.lineno,
                "coluna": _col(p.lexpos),
                "mensagem": f"Token inesperado '{p.value}' ({p.type})",
            }
        )
    else:
        linhas = _texto_atual.splitlines()
        ultima_linha = max(len(linhas), 1)
        ultima_coluna = (len(linhas[-1]) + 1) if linhas else 1
        _erros_sintaticos.append(
            {
                "fase": "SINTATICO",
                "linha": ultima_linha,
                "coluna": ultima_coluna,
                "mensagem": "Fim inesperado do arquivo (verifique se falta ';' ou '}')",
            }
        )


def _obter_parser():
    """Constrói e reutiliza a instância LALR(1) do parser gerando parsetab.py."""
    global _parser_cache
    if _parser_cache is None:
        diretorio_atual = os.path.dirname(os.path.abspath(__file__))
        _parser_cache = yacc.yacc(
            module=sys.modules[__name__],
            debug=False,
            write_tables=True,
            tabmodule="src.parsetab",
            outputdir=diretorio_atual,
        )
    return _parser_cache


def analisar_sintatico(codigo: str) -> tuple[Optional[Programa], list[dict]]:
    """Executa a análise sintática e retorna (AST, erros_sintaticos)."""
    global _texto_atual, _erros_sintaticos
    _texto_atual = codigo
    _erros_sintaticos = []

    parser_obj = _obter_parser()
    lexer = criar_lexer(codigo, coletar_erros=False)
    ast = parser_obj.parse(codigo, lexer=lexer)
    return ast, list(_erros_sintaticos)


# Gera/carrega a tabela LALR(1) ao importar para detectar eventuais conflitos de imediato.
_obter_parser()
