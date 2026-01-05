from database import get_db_connection
import time

def monitorizar_base_dados():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("--- MONITOR DE BASE DE DADOS ---")
    print("A verificar o crescimento da tabela...")
    
    try:
        while True:
            # Conta quantas linhas existem na tabela
            cursor.execute('SELECT COUNT(*) FROM flight_readings')
            total = cursor.fetchone()[0]
            
            # Mostra o último registo gravado (data/hora)
            cursor.execute('SELECT datetime(timestamp, "unixepoch"), flight_number FROM flight_readings ORDER BY id DESC LIMIT 1')
            ultimo = cursor.fetchone()
            
            msg_ultimo = f"Último: {ultimo[1]} às {ultimo[0]}" if ultimo else "Tabela vazia"
            
            print(f"Total de registos guardados: {total} | {msg_ultimo}")
            
            # Espera 5 segundos antes de verificar de novo
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\nMonitor parado.")
    finally:
        conn.close()

if __name__ == "__main__":
    monitorizar_base_dados()