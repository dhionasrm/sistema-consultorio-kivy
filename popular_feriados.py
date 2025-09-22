# Arquivo: popular_feriados.py (versão final para automação)

import datetime
from app.database import conectar_db

def popular_calendario_anual():
    """
    Popula a tabela 'calendario_anual' com feriados e retorna True em caso de sucesso.
    """
    ano_atual = datetime.datetime.now().year
    
    feriados = [
        # Feriados Nacionais Fixos
        (f'{ano_atual}-01-01', 'Confraternização Universal'),
        (f'{ano_atual}-04-21', 'Tiradentes'),
        (f'{ano_atual}-05-01', 'Dia do Trabalhador'),
        (f'{ano_atual}-09-07', 'Independência do Brasil'),
        (f'{ano_atual}-10-12', 'Nossa Senhora Aparecida'),
        (f'{ano_atual}-11-02', 'Finados'),
        (f'{ano_atual}-11-15', 'Proclamação da República'),
        (f'{ano_atual}-11-20', 'Dia Nacional de Zumbi e da Consciência Negra'),
        (f'{ano_atual}-12-25', 'Natal'),
        
        # Feriados Móveis (ajustar anualmente ou usar uma biblioteca de cálculo)
        # Datas para 2025
        ('2025-03-04', 'Carnaval'),
        ('2025-04-18', 'Paixão de Cristo'),
        ('2025-06-19', 'Corpus Christi'),

        # Feriado Estadual (Rio Grande do Sul)
        (f'{ano_atual}-09-20', 'Revolução Farroupilha'),
    ]

    conn = conectar_db()
    if not conn:
        print("Rotina de feriados: Não foi possível conectar ao banco de dados.")
        return False

    cursor = conn.cursor()
    try:
        print(f"ROTINA ANUAL: Iniciando inserção de feriados para o ano de {ano_atual}...")
        cursor.execute("TRUNCATE TABLE calendario_anual")
        
        sql = "INSERT INTO calendario_anual (data_cal, descricao) VALUES (%s, %s)"
        for data, descricao in feriados:
            cursor.execute(sql, (data, descricao))
        
        conn.commit()
        print(f"ROTINA ANUAL: Sucesso! Feriados inseridos na tabela.")
        return True
    except Exception as e:
        conn.rollback()
        print(f"ROTINA ANUAL: Ocorreu um erro. Nenhuma alteração foi feita.")
        print(f"Detalhe do erro: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    # Mantemos isso para que você possa rodar o script manualmente se precisar
    popular_calendario_anual()