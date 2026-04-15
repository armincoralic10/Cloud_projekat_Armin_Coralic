from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
import os

app = Flask(__name__)
CORS(app)

def get_db_connection():
    return psycopg2.connect(
        host=os.environ['DB_HOST'],
        database=os.environ['DB_NAME'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASSWORD']
    )

# Prikaz svih proizvoda (za grid na stranici)
@app.route('/api/proizvodi', methods=['GET'])
def get_proizvodi():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT id, naziv, kategorija, cijena FROM racunari;')
    proizvodi = [{"id": p[0], "naziv": p[1], "kategorija": p[2], "cijena": p[3]} for p in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(proizvodi)

# Upravljanje korpom (Čitanje i Dodavanje)
@app.route('/api/korpa', methods=['GET', 'POST'])
def upravljanje_korpom():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == 'POST':
        podaci = request.get_json()
        proizvod_id = podaci['proizvod_id']
        
        # Provjeri je li proizvod već u korpi
        cur.execute('SELECT id, kolicina FROM korpa WHERE proizvod_id = %s', (proizvod_id,))
        postojeci = cur.fetchone()
        
        if postojeci:
            # Ako jeste, samo povećaj količinu
            cur.execute('UPDATE korpa SET kolicina = kolicina + 1 WHERE id = %s', (postojeci[0],))
        else:
            # Ako nije, dodaj ga kao novog u korpu
            cur.execute('INSERT INTO korpa (proizvod_id, kolicina) VALUES (%s, 1)', (proizvod_id,))
        
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"poruka": "Dodano u korpu!"}), 201

    else: # GET metoda - prikazuje šta je u korpi
        cur.execute('''
            SELECT k.id, r.naziv, r.cijena, k.kolicina 
            FROM korpa k 
            JOIN racunari r ON k.proizvod_id = r.id;
        ''')
        stavke = [{"id": s[0], "naziv": s[1], "cijena": s[2], "kolicina": s[3]} for s in cur.fetchall()]
        cur.close()
        conn.close()
        return jsonify(stavke)

# Brisanje stavke iz korpe (SADA JE NA PRAVOM MJESTU)
@app.route('/api/korpa/<int:stavka_id>', methods=['DELETE'])
def obrisi_iz_korpe(stavka_id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Brišemo stavku sa tačnim ID-jem iz korpe
    cur.execute('DELETE FROM korpa WHERE id = %s', (stavka_id,))
    
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"poruka": "Stavka obrisana!"}), 200

# Pokretanje servera mora biti skroz na kraju fajla!
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)