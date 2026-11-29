"""Especificação do analisador léxico da mini-linguagem utilizando PLY (lex)."""

import sys
import ply.lex as lex

reserved = {
    "int": "INT",
    "float": "FLOAT",
    "bool": "BOOL",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "true": "TRUE",
    "false": "FALSE",
}

tokens = [
    "IDENT",
    "NUM_INT",
    "NUM_FLOAT",
    # Operadores aritméticos e atribuição
    "MAIS",
    "MENOS",
    "VEZES",
    "DIVIDE",
    "ATRIB",
    # Operadores relacionais
    "IGUAL",
    "DIFERENTE",
    "MENOR_IGUAL",
    "MAIOR_IGUAL",
    "MENOR",
    "MAIOR",
    # Operadores lógicos
    "E",
    "OU",
    "NAO",
    # Delimitadores
    "ABRE_PAR",
    "FECHA_PAR",
    "ABRE_CHAVE",
    "FECHA_CHAVE",
    "PONTO_VIRGULA",
] + list(reserved.values())

# Tokens simples (ordenados de forma segura para operadores compostos)
t_IGUAL = r"=="
t_DIFERENTE = r"!="
t_MENOR_IGUAL = r"<="
t_MAIOR_IGUAL = r">="
t_E = r"&&"
t_OU = r"\|\|"

t_MAIS = r"\+"
t_MENOS = r"-"
t_VEZES = r"\*"
t_DIVIDE = r"/"
t_ATRIB = r"="
t_MENOR = r"<"
t_MAIOR = r">"
t_NAO = r"!"

t_ABRE_PAR = r"\("
t_FECHA_PAR = r"\)"
t_ABRE_CHAVE = r"\{"
t_FECHA_CHAVE = r"\}"
t_PONTO_VIRGULA = r";"

t_ignore = " \t\r"


def calcular_coluna(texto_fonte: str, lexpos: int) -> int:
    """Calcula o número da coluna (1-indexed) a partir do deslocamento no texto."""
    ultima_quebra = texto_fonte.rfind("\n", 0, lexpos)
    return lexpos - ultima_quebra


def t_COMENTARIO(t):
    r"//[^\n]*"
    pass


def t_NUM_FLOAT(t):
    r"\d+\.\d+"
    t.value = float(t.value)
    return t


def t_NUM_INT(t):
    r"\d+"
    t.value = int(t.value)
    return t


def t_IDENT(t):
    r"[A-Za-z_][A-Za-z0-9_]*"
    t.type = reserved.get(t.value, "IDENT")
    return t


def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)


def t_error(t):
    if getattr(t.lexer, "coletar_erros", True):
        t.lexer.erros.append(
            {
                "fase": "LEXICO",
                "linha": t.lexer.lineno,
                "coluna": calcular_coluna(t.lexer.texto_fonte, t.lexpos),
                "mensagem": f"Caractere inválido '{t.value[0]}'",
            }
        )
    t.lexer.skip(1)


def criar_lexer(texto_fonte: str, coletar_erros: bool = True):
    """Cria uma instância configurada do lexer para o código-fonte informado."""
    lexer = lex.lex(module=sys.modules[__name__])
    lexer.texto_fonte = texto_fonte
    lexer.erros = []
    lexer.coletar_erros = coletar_erros
    lexer.lineno = 1
    return lexer


def analisar_lexico(codigo: str) -> tuple[list[dict], list[dict]]:
    """Executa a análise léxica e retorna (tokens_reconhecidos, erros_lexicos)."""
    lexer = criar_lexer(codigo, coletar_erros=True)
    lexer.input(codigo)

    tokens_lidos: list[dict] = []
    for tok in lexer:
        tokens_lidos.append(
            {
                "tipo": tok.type,
                "valor": tok.value,
                "linha": tok.lineno,
                "coluna": calcular_coluna(codigo, tok.lexpos),
            }
        )

    return tokens_lidos, lexer.erros
