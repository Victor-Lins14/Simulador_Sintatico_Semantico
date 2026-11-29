# Relatório — Analisador Léxico, Sintático e Semântico com PLY

**Aluno:** Victor Lins — **Matrícula:** 2410448  
**Disciplina:** Aspectos Teóricos da Computação  
**Atividade:** Analisador sintático e semântico com geradores de código  
**Repositório GitHub:** https://github.com/Victor-Lins14/Simulador_Sintatico_Semantico  

---

## 1. Evolução da Etapa Anterior e Escolha Tecnológica

Na etapa anterior (`Simulador_Lexico`), utilizou-se o JFlex integrado a uma pilha simples para validar o balanceamento de parênteses e chaves em expressões matemáticas. Nesta etapa, a linguagem foi expandida para uma **mini-linguagem imperativa tipada**, adicionando:

- Declarações de variáveis com tipos primitivos (`int`, `float`, `bool`);
- Atribuições e expressões aritméticas, relacionais e lógicas com precedência formal;
- Estruturas de controle (`if` / `else` e `while`) e blocos aninhados (`{ ... }`);
- Construção de **Árvore Sintática Abstrata (AST)** e verificação **semântica** com **Tabela de Símbolos**.

Optou-se por **Python + PLY (Python Lex-Yacc 3.11)** por oferecer exatamente o modelo clássico de geradores **Lex/Yacc** (equivalente direto à dupla JFlex + JCup) com especificação declarativa limpa, geração automática das tabelas **LALR(1)** (`src/parsetab.py`) e fácil manutenção.

---

## 2. Especificação Léxica e Gramática Livre de Contexto (GLC)

### 2.1 Tokens e Expressões Regulares (`src/lexer.py`)

| Token | Padrão / Lexema | Categoria |
| :--- | :--- | :--- |
| `INT`, `FLOAT`, `BOOL` | `int`, `float`, `bool` | Tipos primitivos |
| `IF`, `ELSE`, `WHILE` | `if`, `else`, `while` | Controle de fluxo |
| `TRUE`, `FALSE` | `true`, `false` | Literais booleanos |
| `NUM_FLOAT` | `\d+\.\d+` | Literal ponto flutuante |
| `NUM_INT` | `\d+` | Literal inteiro |
| `IDENT` | `[A-Za-z_][A-Za-z0-9_]*` | Identificador |
| `MAIS`, `MENOS`, `VEZES`, `DIVIDE`, `ATRIB` | `+`, `-`, `*`, `/`, `=` | Aritméticos e atribuição |
| `IGUAL`, `DIFERENTE`, `MENOR`, `MENOR_IGUAL`, `MAIOR`, `MAIOR_IGUAL` | `==`, `!=`, `<`, `<=`, `>`, `>=` | Relacionais |
| `E`, `OU`, `NAO` | `&&`, `\|\|`, `!` | Lógicos |
| `ABRE_PAR`, `FECHA_PAR`, `ABRE_CHAVE`, `FECHA_CHAVE`, `PONTO_VIRGULA` | `(`, `)`, `{`, `}`, `;` | Delimitadores |
| Comentário / Espaços | `//[^\n]*`, `[ \t\r]+`, `\n+` | Ignorados (contando linha/coluna) |

### 2.2 Especificação Formal da GLC (`G = (V, T, P, S)`)

- **Símbolo inicial:** `S = programa`
- **Não-terminais (`V`):** `programa`, `lista_comandos`, `comando`, `bloco`, `declaracao`, `tipo`, `atribuicao`, `condicional`, `repeticao`, `expressao`
- **Terminais (`T`):** todos os tokens definidos na tabela da Seção 2.1
- **Regras de produção (`P`):**

```text
programa        -> lista_comandos
lista_comandos  -> lista_comandos comando | ε
comando         -> declaracao | atribuicao | condicional | repeticao | bloco
bloco           -> ABRE_CHAVE lista_comandos FECHA_CHAVE
declaracao      -> tipo IDENT PONTO_VIRGULA
                 | tipo IDENT ATRIB expressao PONTO_VIRGULA
tipo            -> INT | FLOAT | BOOL
atribuicao      -> IDENT ATRIB expressao PONTO_VIRGULA
condicional     -> IF ABRE_PAR expressao FECHA_PAR bloco
                 | IF ABRE_PAR expressao FECHA_PAR bloco ELSE bloco
repeticao       -> WHILE ABRE_PAR expressao FECHA_PAR bloco
expressao       -> expressao MAIS expressao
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
                 | expressao OU expressao
                 | NAO expressao
                 | MENOS expressao
                 | ABRE_PAR expressao FECHA_PAR
                 | NUM_INT | NUM_FLOAT | TRUE | FALSE | IDENT
```

### 2.3 Precedência e Eliminação de Ambiguidades

Para resolver ambiguidades em expressões mantendo a gramática compacta, definiu-se a seguinte precedência (da menor para a maior):

1. `||` (associatividade à esquerda)
2. `&&` (associatividade à esquerda)
3. `==`, `!=` (associatividade à esquerda)
4. `<`, `<=`, `>`, `>=` (associatividade à esquerda)
5. `+`, `-` (associatividade à esquerda)
6. `*`, `/` (associatividade à esquerda)
7. `!` e `-` unário (`UMINUS`) (associatividade à direita)

Além disso, exigir que `if`, `else` e `while` utilizem obrigatoriamente `bloco` (`{ ... }`) elimina o conflito clássico *dangling-else*, resultando em **0 conflitos shift/reduce e 0 conflitos reduce/reduce** na tabela LALR(1).

---

## 3. Tabela de Símbolos e Regras Semânticas

### 3.1 Estrutura da Tabela de Símbolos (`src/semantico.py`)

A `TabelaSimbolos` utiliza uma **pilha de escopos** (`pilha_escopos`), iniciando com o escopo `"global"`. A cada entrada em um `Bloco` (`{ ... }`), um novo escopo nomeado (`bloco_1`, `bloco_2`, ...) é empilhado; ao final do bloco, o escopo é desempilhado.

Cada símbolo armazenado (`Simbolo`) registra:
- `nome`: identificador da variável;
- `tipo`: `int`, `float` ou `bool`;
- `escopo`: escopo em que foi declarada (`global`, `bloco_1`, etc.);
- `linha` e `coluna`: posição exata da declaração;
- `inicializada`: indica se recebeu valor na declaração ou via atribuição posterior.

Todas as declarações são preservadas em `todos_simbolos` para exibição completa ao final da execução.

### 3.2 Regras Semânticas Implementadas

1. **Redeclaração no mesmo escopo:** proíbe declarar duas variáveis com o mesmo nome no mesmo escopo. Em escopos internos distintos, o *shadowing* (sombreamento) é permitido.
2. **Uso de variável não declarada:** toda leitura ou atribuição busca o identificador do topo da pilha até o escopo `global`. Variáveis usadas antes da declaração ou fora de seu bloco de origem geram erro.
3. **Compatibilidade de tipos em declarações e atribuições:** exige tipos iguais (`int <- int`, `float <- float`, `bool <- bool`), permitindo apenas promoção implícita segura de `int` para `float` (`float <- int`).
4. **Verificação de tipos em expressões:**
   - Operadores aritméticos (`+`, `-`, `*`, `/`) e `-` unário aceitam apenas `int` ou `float` (se houver `float`, o resultado é `float`; caso contrário, `int`).
   - Operadores relacionais (`<`, `<=`, `>`, `>=`) aceitam apenas operandos numéricos e produzem `bool`.
   - Operadores de igualdade (`==`, `!=`) exigem ambos numéricos ou ambos `bool` e produzem `bool`.
   - Operadores lógicos (`&&`, `||`, `!`) aceitam apenas `bool` e produzem `bool`.
5. **Condições booleanas obrigatórias:** as expressões condicionais de `if` e `while` devem resultar estritamente no tipo `bool`.
6. **Divisão por zero literal:** detecta divisões em que o divisor é o literal `0` ou `0.0`.

---

## 4. Arquitetura e Arquivos do Analisador Integrado

- `src/lexer.py`: especificação léxica em PLY (`ply.lex`), equivalente ao arquivo `.flex`, com cálculo preciso de linha e coluna e coleta de caracteres inválidos.
- `src/parser.py`: especificação da GLC e precedência em PLY (`ply.yacc`), equivalente ao arquivo `.cup`, gerando automaticamente o arquivo `src/parsetab.py` com as tabelas LALR(1) e construindo os nós da AST.
- `src/ast_nodes.py`: definição dos nós da AST (`Programa`, `Bloco`, `Declaracao`, `Atribuicao`, `Condicional`, `Repeticao`, `OpBinaria`, `OpUnaria`, `Literal`, `Identificador`) e função `formatar_arvore` em ASCII.
- `src/semantico.py`: implementação da `TabelaSimbolos` com pilha de escopos e da classe `AnalisadorSemantico`.
- `main.py`: interface de linha de comando na raiz que integra as 3 fases em sequência e exibe tokens, AST, Tabela de Símbolos e relatório de erros.
- `scripts/`: scripts `run.ps1` e `run.sh` para executar toda a suíte de testes.
- `docs/` e `testes/`: relatórios técnicos e arquivos de entrada para validação.

---

## 5. Exemplos de Execução e Testes

### 5.1 Teste 1 — Programa Válido Completo (`testes/teste1_valido.txt`)

**Entrada:**
```text
// Teste 1: Programa completo valido com declaracoes, expressoes, if/else e while
int contador = 0;
int limite = 5;
float media = 0.0;
bool ativo = true;

while (contador < limite && ativo) {
    contador = contador + 1;
    media = (media + contador) / 2.0;

    if (media >= 2.5 || !ativo) {
        int bonus = 10;
        contador = contador + bonus;
    } else {
        contador = contador + 0;
    }
}
```

**Saída (AST, Tabela de Símbolos e Resumo):**
```text
============================================================
2. ANALISE SINTATICA (ARVORE DE DERIVACAO / AST)
============================================================
Programa
|-- cmd[0]: Declaracao(int contador) [L2:C1]
|   `-- valor: Literal(int: 0) [L2:C16]
|-- cmd[1]: Declaracao(int limite) [L3:C1]
|   `-- valor: Literal(int: 5) [L3:C14]
|-- cmd[2]: Declaracao(float media) [L4:C1]
|   `-- valor: Literal(float: 0.0) [L4:C15]
|-- cmd[3]: Declaracao(bool ativo) [L5:C1]
|   `-- valor: Literal(bool: true) [L5:C14]
`-- cmd[4]: Repeticao(while) [L7:C1]
    |-- condicao: OpBinaria('&&') [L7:C26]
    |   |-- esq: OpBinaria('<') [L7:C17]
    |   |   |-- esq: Identificador(contador) [L7:C8]
    |   |   `-- dir: Identificador(limite) [L7:C19]
    |   `-- dir: Identificador(ativo) [L7:C29]
    `-- corpo: Bloco [L7:C36]
        |-- cmd[0]: Atribuicao(contador =) [L8:C5]
        |   `-- valor: OpBinaria('+') [L8:C25]
        |       |-- esq: Identificador(contador) [L8:C16]
        |       `-- dir: Literal(int: 1) [L8:C27]
        |-- cmd[1]: Atribuicao(media =) [L9:C5]
        |   `-- valor: OpBinaria('/') [L9:C32]
        |       |-- esq: OpBinaria('+') [L9:C20]
        |       |   |-- esq: Identificador(media) [L9:C14]
        |       |   `-- dir: Identificador(contador) [L9:C22]
        |       `-- dir: Literal(float: 2.0) [L9:C34]
        `-- cmd[2]: Condicional(if) [L11:C5]
            |-- condicao: OpBinaria('||') [L11:C22]
            |   |-- esq: OpBinaria('>=') [L11:C15]
            |   |   |-- esq: Identificador(media) [L11:C9]
            |   |   `-- dir: Literal(float: 2.5) [L11:C18]
            |   `-- dir: OpUnaria('!') [L11:C25]
            |       `-- operando: Identificador(ativo) [L11:C26]
            |-- entao: Bloco [L11:C33]
            |   |-- cmd[0]: Declaracao(int bonus) [L12:C9]
            |   |   `-- valor: Literal(int: 10) [L12:C21]
            |   `-- cmd[1]: Atribuicao(contador =) [L13:C9]
            |       `-- valor: OpBinaria('+') [L13:C29]
            |           |-- esq: Identificador(contador) [L13:C20]
            |           `-- dir: Identificador(bonus) [L13:C31]
            `-- senao: Bloco [L14:C12]
                `-- cmd[0]: Atribuicao(contador =) [L15:C9]
                    `-- valor: OpBinaria('+') [L15:C29]
                        |-- esq: Identificador(contador) [L15:C20]
                        `-- dir: Literal(int: 0) [L15:C31]

============================================================
3. ANALISE SEMANTICA (TABELA DE SIMBOLOS)
============================================================
+----------+-------+---------+-------+--------+--------------+
| Nome     | Tipo  | Escopo  | Linha | Coluna | Inicializada |
+----------+-------+---------+-------+--------+--------------+
| contador | int   | global  | 2     | 1      | Sim          |
| limite   | int   | global  | 3     | 1      | Sim          |
| media    | float | global  | 4     | 1      | Sim          |
| ativo    | bool  | global  | 5     | 1      | Sim          |
| bonus    | int   | bloco_2 | 12    | 9      | Sim          |
+----------+-------+---------+-------+--------+--------------+

============================================================
4. RESUMO DA EXECUCAO
============================================================
Nenhum erro encontrado nas fases lexica, sintatica e semantica.
RESULTADO: CODIGO ACEITO
```

### 5.2 Teste 2 — Controle de Escopo e *Shadowing* (`testes/teste2_escopo_valido.txt`)

**Entrada:**
```text
// Teste 2: Controle de escopo aninhado e shadowing valido
int x = 10;
float taxa = 1.5;

{
    // Novo escopo: x booleano sombreia o x inteiro global
    bool x = true;
    if (x) {
        int y = 20;
        taxa = taxa + y;
    }
}

// De volta ao escopo global: x volta a ser int
x = x + 5;
```

**Tabela de Símbolos e Resumo:**
```text
============================================================
3. ANALISE SEMANTICA (TABELA DE SIMBOLOS)
============================================================
+------+-------+---------+-------+--------+--------------+
| Nome | Tipo  | Escopo  | Linha | Coluna | Inicializada |
+------+-------+---------+-------+--------+--------------+
| x    | int   | global  | 2     | 1      | Sim          |
| taxa | float | global  | 3     | 1      | Sim          |
| x    | bool  | bloco_1 | 7     | 5      | Sim          |
| y    | int   | bloco_2 | 9     | 9      | Sim          |
+------+-------+---------+-------+--------+--------------+

============================================================
4. RESUMO DA EXECUCAO
============================================================
Nenhum erro encontrado nas fases lexica, sintatica e semantica.
RESULTADO: CODIGO ACEITO
```

### 5.3 Teste 3 — Erro Léxico (`testes/teste3_erro_lexico.txt`)

**Entrada:**
```text
// Teste 3: Codigo com erros lexicos (caracteres invalidos)
int a = 10;
int b = 20 @;
#
a = a + 5;
```

**Resumo da Saída:**
```text
Erros lexicos encontrados:
  - [LEXICO] Linha 3, Coluna 12: Caractere inválido '@'
  - [LEXICO] Linha 4, Coluna 1: Caractere inválido '#'

============================================================
4. RESUMO DA EXECUCAO
============================================================
Total de erros encontrados: 2
  - [LEXICO] [Linha 3, Coluna 12] Caractere inválido '@'
  - [LEXICO] [Linha 4, Coluna 1] Caractere inválido '#'
RESULTADO: CODIGO REJEITADO (2 erro(s))
```

### 5.4 Teste 4 — Erro Sintático (`testes/teste4_erro_sintatico.txt`)

**Entrada:**
```text
// Teste 4: Codigo com erro sintatico (falta de ';' na declaracao)
int x = 10
int y = 20;
x = x + y;
```

**Resumo da Saída:**
```text
Erros sintaticos encontrados:
  - [SINTATICO] Linha 3, Coluna 1: Token inesperado 'int' (INT)

============================================================
3. ANALISE SEMANTICA (TABELA DE SIMBOLOS)
============================================================
(Analise semantica ignorada devido a erros sintaticos)

============================================================
4. RESUMO DA EXECUCAO
============================================================
Total de erros encontrados: 1
  - [SINTATICO] [Linha 3, Coluna 1] Token inesperado 'int' (INT)
RESULTADO: CODIGO REJEITADO (1 erro(s))
```

### 5.5 Teste 5 — Erros Semânticos (`testes/teste5_erro_semantico.txt`)

**Entrada:**
```text
// Teste 5: Codigo sintaticamente valido com diversos erros semanticos
int a = 10;
int a = 20;             // Erro 1: redeclaracao no mesmo escopo
int b = true;           // Erro 2: tipo incompativel na inicializacao
float c = 5.0 / 0;      // Erro 3: divisao por zero literal

{
    int interna = 3;
}
a = interna + 1;        // Erro 4: variavel fora do escopo (nao declarada aqui)

if (a + 1) {            // Erro 5: condicao do if nao booleana
    bool flag = false;
    a = flag + 2;       // Erro 6: operacao aritmetica com bool e atribuicao incompativel
}
```

**Tabela de Símbolos e Erros Semânticos Reportados:**
```text
============================================================
3. ANALISE SEMANTICA (TABELA DE SIMBOLOS)
============================================================
+---------+-------+---------+-------+--------+--------------+
| Nome    | Tipo  | Escopo  | Linha | Coluna | Inicializada |
+---------+-------+---------+-------+--------+--------------+
| a       | int   | global  | 2     | 1      | Sim          |
| b       | int   | global  | 4     | 1      | Sim          |
| c       | float | global  | 5     | 1      | Sim          |
| interna | int   | bloco_1 | 8     | 5      | Sim          |
| flag    | bool  | bloco_2 | 13    | 5      | Sim          |
+---------+-------+---------+-------+--------+--------------+

Erros semanticos encontrados:
  - [SEMANTICO] Linha 3, Coluna 1: Variável 'a' já declarada neste escopo (global, linha 2)
  - [SEMANTICO] Linha 4, Coluna 1: Tipo incompatível na inicialização de 'b': esperado 'int', encontrado 'bool'
  - [SEMANTICO] Linha 5, Coluna 15: Divisão por zero literal detectada
  - [SEMANTICO] Linha 10, Coluna 5: Variável 'interna' não declarada
  - [SEMANTICO] Linha 12, Coluna 1: Condição do 'if' deve ser do tipo 'bool', encontrado 'int'
  - [SEMANTICO] Linha 14, Coluna 14: Operador aritmético '+' inválido para tipos 'bool' e 'int'

============================================================
4. RESUMO DA EXECUCAO
============================================================
Total de erros encontrados: 6
  - [SEMANTICO] [Linha 3, Coluna 1] Variável 'a' já declarada neste escopo (global, linha 2)
  - [SEMANTICO] [Linha 4, Coluna 1] Tipo incompatível na inicialização de 'b': esperado 'int', encontrado 'bool'
  - [SEMANTICO] [Linha 5, Coluna 15] Divisão por zero literal detectada
  - [SEMANTICO] [Linha 10, Coluna 5] Variável 'interna' não declarada
  - [SEMANTICO] [Linha 12, Coluna 1] Condição do 'if' deve ser do tipo 'bool', encontrado 'int'
  - [SEMANTICO] [Linha 14, Coluna 14] Operador aritmético '+' inválido para tipos 'bool' e 'int'
RESULTADO: CODIGO REJEITADO (6 erro(s))
```
