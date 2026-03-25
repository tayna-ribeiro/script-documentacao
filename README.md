# Script de Documentação do Banco de Dados (v2)

Este projeto contém scripts em Python projetados para automatizar a extração e a geração de documentação de metadados e diagramas (PlantUML) de estruturas de banco de dados PostgreSQL. Ele funciona lendo definições de tabelas de arquivos JSON e cruzando essas informações com os metadados extraídos diretamente do banco.

## 🚀 Funcionalidades

- **Geração de Documentação (HTML):** Cria um relatório visual em HTML bem formatado detalhando colunas, tipos de dados, chaves primárias, chaves estrangeiras e índices.
- **Geração de Diagramas (PlantUML):** Produz código de diagramas de classes (`.puml`) mapeando as tabelas e seus relacionamentos.
- **Processamento Dinâmico em Lote:** Executa a leitura e criação de arquivos de saída para cada `package_*.json` localizado na pasta de entrada.

## 📂 Estrutura do Projeto

- `db_utils.py`: Módulo utilitário contendo as rotinas de infraestrutura (carregamento de `.env`, conexão com PostgreSQL via `psycopg2`, parser de tabelas em JSONs e consultas SQL em `information_schema` e `pg_catalog`).
- `gerar_documentacao_banco.py`: Script de execução que consome os dados do banco e os escreve em um relatório HTML contendo todas as descrições tabulares.
- `gerar_diagrama_banco.py`: Script de execução que traduz a estrutura de chaves e relacionamentos para a sintaxe do framework diagramático do PlantUML.

## 📋 Pré-requisitos

Para rodar os scripts, é necessário o **Python 3** e as bibliotecas listadas abaixo:
- `psycopg2` (ou `psycopg2-binary`)
- `pandas`
- `python-dotenv`

Você pode instalar as dependências com:
```bash
pip install psycopg2-binary pandas python-dotenv
```

## ⚙️ Configuração (Variáveis de Ambiente)

1. Altere o arquivo `.env.example` na raiz da pasta informando suas credenciais do banco PostgreSQL. Use as variáveis abaixo:

*(Nota: `PACKS_PATH` é o diretório onde o script buscará os arquivos JSON. O padrão `.` indica a mesma pasta do script).*

## 📦 Como estruturar a Entrada (JSON)

Os scripts escaneiam a pasta informada à procura de arquivos começando pelo prefixo `package_` (ex: `package_modulo_rh.json`).
Por dentro, eles devem possuir uma lista associada às chaves `"dataObjects"` ou `"businessObjects"`. Cada objeto precisa ter pelo menos um atributo `"name"` contendo o **nome exato da tabela no banco**.

## 🏃 Como Usar

### 1. Gerar relatórios de especificação (HTML)
Execute o script no terminal. Ele perguntará para cada arquivo/pacote se você deseja confirmar ou alterar o título que estampará a página HTML:
```bash
python gerar_documentacao_banco.py
```
**Resultado:** Serão gerados arquivos com o formato `documentacao_{nome}.html`.

### 2. Gerar Modelos Diagramáticos (PlantUML)
Se o seu objetivo é exportar o formato ER / Classe para colocar em uma ferramenta de diagramas (plantuml.com, extensões VSCode, etc):
```bash
python gerar_diagrama_banco.py
```
**Resultado:** Serão gerados arquivos com o formato `diagrama_classe_{nome}.puml`.

---
📊 *Processo desenvolvido para facilitar o mapeamento de entidades durante integrações e criação de dicionários de dados visuais.*
