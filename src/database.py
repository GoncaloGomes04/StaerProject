import sqlite3
import os

# Define o caminho para a base de dados dentro da pasta 'data'
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'voos.db')

def get_db_connection():
    """Cria a conexão com a base de dados."""
    # Garante que a pasta 'data' existe
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Cria a tabela se ela não existir."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Criação da tabela baseada no teu JSON e requisitos
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS flight_readings (
                                                                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                                                                  timestamp REAL,
                                                                  icao_hex TEXT,
                                                                  flight_number TEXT,
                                                                  lat REAL,
                                                                  lon REAL,
                                                                  altitude INTEGER,
                                                                  speed INTEGER,
                                                                  track INTEGER,
                                                                  rssi REAL,
                                                                  on_ground BOOLEAN
                   )
                   ''')

    conn.commit()
    conn.close()
    print(f"Base de dados iniciada em: {DB_PATH}")

def insert_flight(data):
    """Insere um registo de voo na BD."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   INSERT INTO flight_readings
                   (timestamp, icao_hex, flight_number, lat, lon, altitude, speed, track, rssi, on_ground)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ''', data)

    conn.commit()
    conn.close()