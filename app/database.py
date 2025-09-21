# Arquivo: app/database.py

import mysql.connector
from mysql.connector import errorcode

# --- ATENÇÃO ---
# Altere estes dados para corresponder à configuração do seu servidor MySQL.
DB_CONFIG = {
    'user': 'root',
    'password': '@dmtiwgvd9', # Coloque a senha do seu MySQL
    'host': 'localhost',           # ou 'localhost'
    'database': 'DB_ConsultorioOdonto',
    'raise_on_warnings': True
}

def conectar_db():
    """Tenta conectar ao banco de dados e retorna o objeto de conexão."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        print("Conexão com o banco de dados bem-sucedida.")
        return conn
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Erro: Usuário ou senha do banco de dados inválido(s).")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print(f"Erro: O banco de dados '{DB_CONFIG['database']}' não existe.")
        else:
            print(f"Erro ao conectar ao MySQL: {err}")
        return None