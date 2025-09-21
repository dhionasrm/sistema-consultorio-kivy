# Sistema de Gestão de Consultório Odontológico

Este é um software desktop desenvolvido em Python com a biblioteca Kivy para a gestão de consultórios. Ele permite o cadastro de pacientes, convênios, dentistas e o agendamento de consultas, utilizando um banco de dados MySQL para armazenar os dados.

## Funcionalidades

-   ✅ **Menu Principal:** Navegação simples entre as diferentes seções do sistema.
-   ✅ **Cadastro Genérico:** Uma única tela inteligente para cadastrar:
    -   Pacientes
    -   Convênios
    -   Dentistas
-   ✅ **Agendamento de Consultas:** Tela dedicada para agendar consultas, conectando pacientes, dentistas e procedimentos.
-   ✅ **Interface Dinâmica:** Os formulários são gerados dinamicamente a partir da estrutura do banco de dados, facilitando a manutenção e a adaptação do software.

## Tecnologias Utilizadas

-   **Linguagem:** Python 3
-   **Interface Gráfica:** Kivy Framework
-   **Banco de Dados:** MySQL

## Pré-requisitos

Antes de começar, garanta que você tenha os seguintes softwares instalados em sua máquina:

-   [Python 3.10+](https://www.python.org/downloads/)
-   [MySQL Server](https://dev.mysql.com/downloads/mysql/) (ou um equivalente como MariaDB)
-   [Git](https://git-scm.com/downloads/)

## Instalação e Configuração

Siga os passos abaixo para configurar o ambiente de desenvolvimento e executar o projeto.

### 1. Clonar o Repositório

Abra o seu terminal e clone este repositório para a sua máquina local:

```bash
git clone [URL_DO_SEU_REPOSITORIO_NO_GITHUB]
cd nome-do-repositorio
```

### 2. Configurar o Banco de Dados

O sistema precisa de um banco de dados MySQL chamado `DB_ConsultorioOdonto`.

**a) Crie o Banco de Dados:**
Abra o seu cliente MySQL e execute o comando:
```sql
CREATE DATABASE DB_ConsultorioOdonto;
```

**b) Importe a Estrutura das Tabelas:**
Use o arquivo `BaseDadosOdonto.sql` para criar todas as tabelas necessárias. Pelo terminal, navegue até a pasta do projeto e execute:
```bash
mysql -u SEU_USUARIO -p DB_ConsultorioOdonto < database_scripts/BaseDadosOdonto.sql
```
> **Nota:** Substitua `SEU_USUARIO` pelo seu nome de usuário do MySQL. A senha será solicitada em seguida.

**c) Limpe as Tabelas para um Início Novo (Opcional, mas recomendado):**
Para garantir que os IDs comecem em 1, execute os seguintes comandos SQL no seu banco `DB_ConsultorioOdonto`:
```sql
TRUNCATE TABLE consultas;
TRUNCATE TABLE pacientes;
TRUNCATE TABLE medicos;
TRUNCATE TABLE convenios;
TRUNCATE TABLE procedimentos;
```

### 3. Configurar o Ambiente Virtual Python

**a) Crie o Ambiente Virtual:**
```bash
python -m venv .venv
```

**b) Ative o Ambiente Virtual:**
-   **No Windows (PowerShell/CMD):**
    ```bash
    .\.venv\Scripts\activate
    ```
-   **No Linux ou macOS:**
    ```bash
    source .venv/bin/activate
    ```

**c) Instale as Dependências:**
Com o ambiente ativo, instale todas as bibliotecas necessárias com um único comando:
```bash
pip install -r requirements.txt
```

### 4. Configurar a Conexão

Abra o arquivo `app/database.py` e altere os dados de conexão com o seu banco de dados:

```python
DB_CONFIG = {
    'user': 'SEU_USUARIO_MYSQL',
    'password': 'SUA_SENHA_MYSQL',
    'host': '127.0.0.1',
    'database': 'DB_ConsultorioOdonto',
    'raise_on_warnings': True
}
```

## Executando a Aplicação

Com o ambiente virtual ativo e o banco de dados configurado, execute o seguinte comando na raiz do projeto para iniciar o programa:

```bash
python -m app.main
```

## Estrutura do Projeto

```
seu_projeto_consultorio/
├── app/                  # Código fonte da aplicação (Python e KV)
├── assets/               # Recursos como imagens e fontes
├── database_scripts/     # Scripts SQL para o banco de dados
├── .gitignore            # Arquivos e pastas a serem ignorados pelo Git
└── requirements.txt      # Lista de dependências Python
└── README.md             # Este arquivo
```