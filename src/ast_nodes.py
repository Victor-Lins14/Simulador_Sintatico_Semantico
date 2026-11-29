"""Nós da Árvore Sintática Abstrata (AST) e utilitário de formatação em ASCII."""

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class Programa:
    """Nó raiz representando o programa inteiro."""

    comandos: list[Any]


@dataclass
class Bloco:
    """Bloco de comandos delimitado por chaves { ... }."""

    comandos: list[Any]
    linha: int
    coluna: int


@dataclass
class Declaracao:
    """Declaração de variável com ou sem inicialização."""

    tipo: str
    nome: str
    expressao: Optional[Any]
    linha: int
    coluna: int


@dataclass
class Atribuicao:
    """Atribuição de valor a uma variável existente."""

    nome: str
    expressao: Any
    linha: int
    coluna: int


@dataclass
class Condicional:
    """Estrutura condicional if (cond) { ... } [else { ... }]."""

    condicao: Any
    bloco_entao: Bloco
    bloco_senao: Optional[Bloco]
    linha: int
    coluna: int


@dataclass
class Repeticao:
    """Estrutura de repetição while (cond) { ... }."""

    condicao: Any
    bloco: Bloco
    linha: int
    coluna: int


@dataclass
class OpBinaria:
    """Expressão binária (aritmética, relacional ou lógica)."""

    operador: str
    esquerda: Any
    direita: Any
    linha: int
    coluna: int


@dataclass
class OpUnaria:
    """Expressão unária (! ou -)."""

    operador: str
    operando: Any
    linha: int
    coluna: int


@dataclass
class Literal:
    """Valor literal (int, float ou bool)."""

    tipo: str
    valor: Any
    linha: int
    coluna: int


@dataclass
class Identificador:
    """Referência a uma variável em expressão."""

    nome: str
    linha: int
    coluna: int


def _descrever_no(no: Any) -> tuple[str, list[tuple[str, Any]]]:
    """Retorna o rótulo do nó e seus filhos nomeados para impressão."""
    if isinstance(no, Programa):
        return "Programa", [(f"cmd[{i}]", cmd) for i, cmd in enumerate(no.comandos)]

    if isinstance(no, Bloco):
        filhos = [(f"cmd[{i}]", cmd) for i, cmd in enumerate(no.comandos)]
        return f"Bloco [L{no.linha}:C{no.coluna}]", filhos

    if isinstance(no, Declaracao):
        filhos = [("valor", no.expressao)] if no.expressao is not None else []
        return f"Declaracao({no.tipo} {no.nome}) [L{no.linha}:C{no.coluna}]", filhos

    if isinstance(no, Atribuicao):
        return (
            f"Atribuicao({no.nome} =) [L{no.linha}:C{no.coluna}]",
            [("valor", no.expressao)],
        )

    if isinstance(no, Condicional):
        filhos = [("condicao", no.condicao), ("entao", no.bloco_entao)]
        if no.bloco_senao is not None:
            filhos.append(("senao", no.bloco_senao))
        return f"Condicional(if) [L{no.linha}:C{no.coluna}]", filhos

    if isinstance(no, Repeticao):
        return (
            f"Repeticao(while) [L{no.linha}:C{no.coluna}]",
            [("condicao", no.condicao), ("corpo", no.bloco)],
        )

    if isinstance(no, OpBinaria):
        return (
            f"OpBinaria('{no.operador}') [L{no.linha}:C{no.coluna}]",
            [("esq", no.esquerda), ("dir", no.direita)],
        )

    if isinstance(no, OpUnaria):
        return (
            f"OpUnaria('{no.operador}') [L{no.linha}:C{no.coluna}]",
            [("operando", no.operando)],
        )

    if isinstance(no, Literal):
        valor_fmt = str(no.valor).lower() if no.tipo == "bool" else repr(no.valor)
        return f"Literal({no.tipo}: {valor_fmt}) [L{no.linha}:C{no.coluna}]", []

    if isinstance(no, Identificador):
        return f"Identificador({no.nome}) [L{no.linha}:C{no.coluna}]", []

    return repr(no), []


def formatar_arvore(no: Any) -> str:
    """Formata a AST em representação textual hierárquica usando ASCII puro."""
    linhas: list[str] = []

    def _visitar(atual: Any, prefixo: str, rotulo_ramo: str, ultimo: bool, raiz: bool) -> None:
        descricao, filhos = _descrever_no(atual)
        if raiz:
            linhas.append(descricao)
            novo_prefixo = ""
        else:
            conector = "`-- " if ultimo else "|-- "
            tag = f"{rotulo_ramo}: " if rotulo_ramo else ""
            linhas.append(f"{prefixo}{conector}{tag}{descricao}")
            novo_prefixo = prefixo + ("    " if ultimo else "|   ")

        total = len(filhos)
        for indice, (nome_filho, filho) in enumerate(filhos):
            eh_ultimo = indice == total - 1
            _visitar(filho, novo_prefixo, nome_filho, eh_ultimo, False)

    _visitar(no, "", "", True, True)
    return "\n".join(linhas)
