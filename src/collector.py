import time
import requests # Biblioteca para ir à internet
from database import init_db, insert_flight

# O URL direto para os dados em tempo real
DATA_URL = "https://ads-b.jcboliveira.xyz/dump1090/data/aircraft.json"

def process_aircraft_data():
    try:
        # 1. Fazer pedido ao site (timeout de 5s para não bloquear)
        print(f"A descarregar dados de: {DATA_URL} ...")
        response = requests.get(DATA_URL, timeout=5)
        response.raise_for_status() # Garante que não houve erro 404/500
        
        data = response.json()
        
    except Exception as e:
        print(f"Erro de conexão ou JSON inválido: {e}")
        return

    # IMPORTANTE: Usamos a hora do TEU computador (time.time()) 
    # para garantir que o filtro de 15s do mapa funciona bem sincronizado.
    timestamp = time.time() 
    
    aircraft_list = data.get('aircraft', [])
    
    print(f"Sucesso! Encontradas {len(aircraft_list)} aeronaves.")

    for plane in aircraft_list:
        # Tratamento de dados (Cleaning)
        icao = plane.get('hex')
        
        flight = plane.get('flight')
        if flight:
            flight = flight.strip()
            
        raw_alt = plane.get('altitude')
        on_ground = False
        altitude = 0
        
        # Lógica para tratar aviões no solo ("ground")
        if raw_alt == 'ground':
            on_ground = True
            altitude = 0
        elif isinstance(raw_alt, (int, float)):
            altitude = int(raw_alt)
            
        flight_data = (
            timestamp,
            icao,
            flight,
            plane.get('lat'),
            plane.get('lon'),
            altitude,
            plane.get('speed'),
            plane.get('track'),
            plane.get('rssi'),
            on_ground
        )
        
        insert_flight(flight_data)

if __name__ == "__main__":
    init_db()
    
    print("--- MONITOR DE RADAR (ONLINE) ---")
    print("Pressione CTRL+C para parar.")
    
    try:
        while True:
            process_aircraft_data()
            
            # Espera 5 segundos antes de pedir outra vez
            print("A aguardar 5 segundos...")
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\nMonitor parado.")