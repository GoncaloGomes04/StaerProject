from flask import Flask, render_template, jsonify
from database import get_db_connection
import time

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Mantemos os 30 segundos (janela de tempo)
    tempo_limite = time.time() - 30 
    
    # --- FILTRO DE QUALIDADE ---
    # Adicionámos condições extra no fim do SQL
    query = """
    SELECT * FROM flight_readings 
    WHERE id IN (
        SELECT MAX(id) 
        FROM flight_readings 
        GROUP BY icao_hex
    )
    AND timestamp > ?
    AND (
           (flight_number IS NOT NULL AND flight_number != '') -- Tem de ter nome...
        OR (altitude > 0)                                      -- ...OU ter altitude...
        OR (on_ground = 1)                                     -- ...OU estar no chão.
    )
    """
    
    cursor.execute(query, (tempo_limite,))
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        d = dict(row)
        if d['flight_number']:
            d['flight_number'] = d['flight_number'].strip()
        results.append(d)
    
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)