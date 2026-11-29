# Analisador Léxico, Sintático e Semântico (Python + PLY)

Projeto desenvolvido para a disciplina de **Aspectos Teóricos da Computação**, evoluindo o analisador da etapa anterior (`Simulador_Lexico`) para um front-end completo de compilador utilizando **Python** e **PLY (Python Lex-Yacc)**.

- **Aluno:** Victor Lins (Matrícula: 2410448)
- **Repositório:** https://github.com/Victor-Lins14/Simulador_Sintatico_Semantico

O sistema processa arquivos de código-fonte de uma mini-linguagem imperativa com blocos de escopo (`{ ... }`), declarações tipadas (`int`, `float`, `bool`), expressões aritméticas, relacionais e lógicas, condicionais (`if`/`else`) e laços de repetição (`while`), exibindo:

1. **Tokens reconhecidos** com linha e coluna;
2. **Árvore Sintática Abstrata (AST)** gerada pelo parser LALR(1);
3. **Tabela de Símbolos** preenchida com controle de escopo;
4. **Relatório de erros** léxicos, sintáticos e semânticos com linha e coluna exatas.

## Estrutura de Pastas e Arquivos

```text
Simulador_Sintatico_Semantico/
├── .gitignore
├── README.md                     # Instruções de instalação e execução
├── requirements.txt              # Dependência do projeto (ply==3.11)
├── main.py                       # Executável CLI integrando as 3 fases de análise
├── src/
│   ├── __init__.py               # Pacote do analisador
│   ├── ast_nodes.py              # Nós da AST e formatação visual em árvore ASCII
│   ├── lexer.py                  # Especificação léxica em PLY (equivalente ao .flex)
│   ├── parser.py                 # Gramática Livre de Contexto em PLY (equivalente ao .cup)
│   ├── parsetab.py               # Tabelas LALR(1) geradas automaticamente pelo PLY
│   └── semantico.py              # Tabela de Símbolos (pilha de escopos) e regras semânticas
├── docs/
│   ├── RELATORIO.md              # Relatório técnico completo
│   └── relatorio.tex             # Versão em LaTeX do relatório técnico
├── scripts/
│   ├── run.ps1                   # Script de execução dos testes no Windows PowerShell
│   └── run.sh                    # Script de execução dos testes em Linux/macOS/Git Bash
└── testes/
    ├── teste1_valido.txt         # Programa válido completo (if/else, while, expressões)
    ├── teste2_escopo_valido.txt  # Programa válido testando escopos e shadowing
    ├── teste3_erro_lexico.txt    # Código com caracteres inválidos (@, #)
    ├── teste4_erro_sintatico.txt # Código com erro sintático (falta de ';')
    └── teste5_erro_semantico.txt # Código com múltiplos erros semânticos
```

## Pré-requisitos

- **Python 3** instalado (`python` disponível no terminal).
- Dependência **PLY** instalada:

```powershell
pip install -r requirements.txt
```

## Como Executar

### Executar um arquivo específico (a partir da raiz do repositório)

```powershell
python main.py testes/teste1_valido.txt
```

### Executar todos os testes no Windows (PowerShell)

```powershell
.\scripts\run.ps1
```

### Executar todos os testes no Linux, macOS ou Git Bash

```bash
chmod +x scripts/run.sh
./scripts/run.sh
```
