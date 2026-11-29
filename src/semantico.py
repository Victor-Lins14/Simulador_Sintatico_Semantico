"""Tabela de Símbolos com pilha de escopos e Analisador Semântico."""

from dataclasses import dataclass
from typing import Any, Optional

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

TIPOS_NUMERICOS = {"int", "float"}
OPS_ARITMETICOS = {"+", "-", "*", "/"}
OPS_ORDEM = {"<", "<=", ">", ">="}
OPS_IGUALDADE = {"==", "!="}
OPS_LOGICOS = {"&&", "||"}


@dataclass
class Simbolo:
    """Representa uma entrada na Tabela de Símbolos."""

    nome: str
    tipo: str
    escopo: str
    linha: int
    coluna: int
    inicializada: bool = False


class TabelaSimbolos:
    """Gerencia escopos aninhados usando pilha e mantém histórico de símbolos."""

    def __init__(self) -> None:
        self.pilha_escopos: list[tuple[str, dict[str, Simbolo]]] = [("global", {})]
        self.contador_blocos: int = 0
        self.todos_simbolos: list[Simbolo] = []

    def escopo_atual(self) -> str:
        return self.pilha_escopos[-1][0]

    def entrar_escopo(self) -> str:
        self.contador_blocos += 1
        nome_escopo = f"bloco_{self.contador_blocos}"
        self.pilha_escopos.append((nome_escopo, {}))
        return nome_escopo

    def sair_escopo(self) -> None:
        if len(self.pilha_escopos) > 1:
            self.pilha_escopos.pop()

    def declarar(self, simbolo: Simbolo) -> Optional[Simbolo]:
        """Insere símbolo no escopo atual; retorna o existente em caso de conflito."""
        _, tabela_topo = self.pilha_escopos[-1]
        if simbolo.nome in tabela_topo:
            return tabela_topo[simbolo.nome]
        tabela_topo[simbolo.nome] = simbolo
        self.todos_simbolos.append(simbolo)
        return None

    def buscar(self, nome: str) -> Optional[Simbolo]:
        """Busca uma variável do escopo mais interno até o escopo global."""
        for _, tabela in reversed(self.pilha_escopos):
            if nome in tabela:
                return tabela[nome]
        return None

    def formatar_tabela(self) -> str:
        """Retorna a tabela de símbolos formatada em texto ASCII alinhado."""
        if not self.todos_simbolos:
            return "(Tabela de simbolos vazia)"

        cabecalho = ("Nome", "Tipo", "Escopo", "Linha", "Coluna", "Inicializada")
        linhas_dados = [
            (
                s.nome,
                s.tipo,
                s.escopo,
                str(s.linha),
                str(s.coluna),
                "Sim" if s.inicializada else "Nao",
            )
            for s in self.todos_simbolos
        ]

        larguras = [
            max(len(cabecalho[col]), *(len(linha[col]) for linha in linhas_dados))
            for col in range(len(cabecalho))
        ]

        def _linha_borda() -> str:
            return "+" + "+".join("-" * (w + 2) for w in larguras) + "+"

        def _linha_valores(valores: tuple[str, ...]) -> str:
            celulas = [f" {valores[i].ljust(larguras[i])} " for i in range(len(valores))]
            return "|" + "|".join(celulas) + "|"

        partes = [_linha_borda(), _linha_valores(cabecalho), _linha_borda()]
        for linha in linhas_dados:
            partes.append(_linha_valores(linha))
        partes.append(_linha_borda())
        return "\n".join(partes)


class AnalisadorSemantico:
    """Percorre a AST validando escopo, declarações e compatibilidade de tipos."""

    def __init__(self) -> None:
        self.tabela = TabelaSimbolos()
        self.erros: list[dict] = []

    def _registrar_erro(self, linha: int, coluna: int, mensagem: str) -> None:
        self.erros.append(
            {
                "fase": "SEMANTICO",
                "linha": linha,
                "coluna": coluna,
                "mensagem": mensagem,
            }
        )

    @staticmethod
    def _tipos_compativeis(tipo_destino: str, tipo_origem: str) -> bool:
        if tipo_origem == "erro":
            return True
        if tipo_destino == tipo_origem:
            return True
        return tipo_destino == "float" and tipo_origem == "int"

    def analisar(self, programa: Programa) -> tuple[TabelaSimbolos, list[dict]]:
        """Executa a análise semântica sobre a AST completa."""
        self.tabela = TabelaSimbolos()
        self.erros = []
        for cmd in programa.comandos:
            self._visitar_comando(cmd)
        return self.tabela, self.erros

    def _visitar_comando(self, no: Any) -> None:
        if isinstance(no, Bloco):
            self.tabela.entrar_escopo()
            for cmd in no.comandos:
                self._visitar_comando(cmd)
            self.tabela.sair_escopo()
            return

        if isinstance(no, Declaracao):
            inicializada = False
            if no.expressao is not None:
                tipo_expr = self._avaliar_expressao(no.expressao)
                inicializada = True
                if not self._tipos_compativeis(no.tipo, tipo_expr):
                    self._registrar_erro(
                        no.linha,
                        no.coluna,
                        f"Tipo incompatível na inicialização de '{no.nome}': "
                        f"esperado '{no.tipo}', encontrado '{tipo_expr}'",
                    )

            simbolo = Simbolo(
                nome=no.nome,
                tipo=no.tipo,
                escopo=self.tabela.escopo_atual(),
                linha=no.linha,
                coluna=no.coluna,
                inicializada=inicializada,
            )
            conflito = self.tabela.declarar(simbolo)
            if conflito is not None:
                self._registrar_erro(
                    no.linha,
                    no.coluna,
                    f"Variável '{no.nome}' já declarada neste escopo "
                    f"({conflito.escopo}, linha {conflito.linha})",
                )
            return

        if isinstance(no, Atribuicao):
            tipo_expr = self._avaliar_expressao(no.expressao)
            simbolo = self.tabela.buscar(no.nome)
            if simbolo is None:
                self._registrar_erro(
                    no.linha,
                    no.coluna,
                    f"Variável '{no.nome}' não declarada antes da atribuição",
                )
                return

            simbolo.inicializada = True
            if not self._tipos_compativeis(simbolo.tipo, tipo_expr):
                self._registrar_erro(
                    no.linha,
                    no.coluna,
                    f"Tipo incompatível na atribuição para '{no.nome}': "
                    f"esperado '{simbolo.tipo}', encontrado '{tipo_expr}'",
                )
            return

        if isinstance(no, Condicional):
            tipo_cond = self._avaliar_expressao(no.condicao)
            if tipo_cond not in ("bool", "erro"):
                self._registrar_erro(
                    no.linha,
                    no.coluna,
                    f"Condição do 'if' deve ser do tipo 'bool', encontrado '{tipo_cond}'",
                )
            self._visitar_comando(no.bloco_entao)
            if no.bloco_senao is not None:
                self._visitar_comando(no.bloco_senao)
            return

        if isinstance(no, Repeticao):
            tipo_cond = self._avaliar_expressao(no.condicao)
            if tipo_cond not in ("bool", "erro"):
                self._registrar_erro(
                    no.linha,
                    no.coluna,
                    f"Condição do 'while' deve ser do tipo 'bool', encontrado '{tipo_cond}'",
                )
            self._visitar_comando(no.bloco)

    def _avaliar_expressao(self, no: Any) -> str:
        if isinstance(no, Literal):
            return no.tipo

        if isinstance(no, Identificador):
            simbolo = self.tabela.buscar(no.nome)
            if simbolo is None:
                self._registrar_erro(
                    no.linha,
                    no.coluna,
                    f"Variável '{no.nome}' não declarada",
                )
                return "erro"
            return simbolo.tipo

        if isinstance(no, OpUnaria):
            tipo_op = self._avaliar_expressao(no.operando)
            if tipo_op == "erro":
                return "erro"

            if no.operador == "!":
                if tipo_op != "bool":
                    self._registrar_erro(
                        no.linha,
                        no.coluna,
                        f"Operador '!' exige operando 'bool', encontrado '{tipo_op}'",
                    )
                    return "erro"
                return "bool"

            if no.operador == "-":
                if tipo_op not in TIPOS_NUMERICOS:
                    self._registrar_erro(
                        no.linha,
                        no.coluna,
                        f"Operador unário '-' exige operando numérico, encontrado '{tipo_op}'",
                    )
                    return "erro"
                return tipo_op

        if isinstance(no, OpBinaria):
            tipo_esq = self._avaliar_expressao(no.esquerda)
            tipo_dir = self._avaliar_expressao(no.direita)

            if (
                no.operador == "/"
                and isinstance(no.direita, Literal)
                and no.direita.tipo in TIPOS_NUMERICOS
                and no.direita.valor == 0
            ):
                self._registrar_erro(
                    no.linha,
                    no.coluna,
                    "Divisão por zero literal detectada",
                )

            if tipo_esq == "erro" or tipo_dir == "erro":
                return "erro"

            op = no.operador
            if op in OPS_ARITMETICOS:
                if tipo_esq not in TIPOS_NUMERICOS or tipo_dir not in TIPOS_NUMERICOS:
                    self._registrar_erro(
                        no.linha,
                        no.coluna,
                        f"Operador aritmético '{op}' inválido para tipos '{tipo_esq}' e '{tipo_dir}'",
                    )
                    return "erro"
                return "float" if "float" in (tipo_esq, tipo_dir) else "int"

            if op in OPS_ORDEM:
                if tipo_esq not in TIPOS_NUMERICOS or tipo_dir not in TIPOS_NUMERICOS:
                    self._registrar_erro(
                        no.linha,
                        no.coluna,
                        f"Operador relacional '{op}' exige operandos numéricos, "
                        f"encontrado '{tipo_esq}' e '{tipo_dir}'",
                    )
                    return "erro"
                return "bool"

            if op in OPS_IGUALDADE:
                ambos_numericos = tipo_esq in TIPOS_NUMERICOS and tipo_dir in TIPOS_NUMERICOS
                ambos_bool = tipo_esq == "bool" and tipo_dir == "bool"
                if not (ambos_numericos or ambos_bool):
                    self._registrar_erro(
                        no.linha,
                        no.coluna,
                        f"Operador '{op}' incompatível para tipos '{tipo_esq}' e '{tipo_dir}'",
                    )
                    return "erro"
                return "bool"

            if op in OPS_LOGICOS:
                if tipo_esq != "bool" or tipo_dir != "bool":
                    self._registrar_erro(
                        no.linha,
                        no.coluna,
                        f"Operador lógico '{op}' exige operandos 'bool', "
                        f"encontrado '{tipo_esq}' e '{tipo_dir}'",
                    )
                    return "erro"
                return "bool"

        return "erro"
