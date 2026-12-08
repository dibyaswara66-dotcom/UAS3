from flask import Flask, request, jsonify
from database import get_db_connection
from datetime import datetime

app = Flask(__name__)

# ==========================================
# 1. ENDPOINT DATA MASTER (BANDARA & MASKAPAI)
# ==========================================

@app.route('/api/bandara', methods=['GET'])
def get_bandara():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM bandara")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "data": data})

@app.route('/api/bandara', methods=['POST'])
def add_bandara():
    body = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "INSERT INTO bandara (nama_bandara, kode_bandara, kota) VALUES (%s, %s, %s)"
    cursor.execute(query, (body['nama_bandara'], body['kode_bandara'], body['kota']))
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "message": "Bandara ditambahkan", "id_bandara": new_id}), 201

@app.route('/api/maskapai', methods=['GET'])
def get_maskapai():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM maskapai")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "data": data})

# ==========================================
# 2. ENDPOINT PENUMPANG (GET, POST, PUT, DELETE)
# ==========================================

@app.route('/api/penumpang', methods=['GET'])
def get_penumpang():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM penumpang")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "data": data})

@app.route('/api/penumpang', methods=['POST'])
def add_penumpang():
    body = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
        INSERT INTO penumpang (nama_penumpang, identitas_penumpang, no_telepon, email) 
        VALUES (%s, %s, %s, %s)
    """
    values = (
        body['nama_penumpang'], 
        body['identitas_penumpang'], 
        body['no_telepon'], 
        body['email']
    )
    cursor.execute(query, values)
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "message": "Penumpang berhasil didaftarkan", "id_penumpang": new_id}), 201

@app.route('/api/penumpang/<int:id_penumpang>', methods=['PUT'])
def update_penumpang(id_penumpang):
    body = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
        UPDATE penumpang 
        SET nama_penumpang=%s, identitas_penumpang=%s, no_telepon=%s, email=%s 
        WHERE id_penumpang=%s
    """
    values = (
        body['nama_penumpang'], 
        body['identitas_penumpang'], 
        body['no_telepon'], 
        body['email'],
        id_penumpang
    )
    cursor.execute(query, values)
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "message": "Data penumpang diperbarui"})

@app.route('/api/penumpang/<int:id_penumpang>', methods=['DELETE'])
def delete_penumpang(id_penumpang):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM penumpang WHERE id_penumpang = %s", (id_penumpang,))
        conn.commit()
        return jsonify({"status": "success", "message": "Data penumpang dihapus"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Gagal menghapus (data terhubung ke booking): {str(e)}"}), 400
    finally:
        cursor.close()
        conn.close()

# ==========================================
# 3. ENDPOINT JADWAL PENERBANGAN (JOIN LENGKAP)
# ==========================================

@app.route('/api/jadwal', methods=['GET'])
def get_jadwal_penerbangan():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT 
            jp.id_jadwal,
            jp.tanggal_berangkat,
            TIME_FORMAT(jp.waktu_berangkat, '%H:%i') AS waktu_berangkat,
            TIME_FORMAT(jp.waktu_tiba, '%H:%i') AS waktu_tiba,
            m.nama_maskapai,
            m.kode_iata,
            p.model_pesawat,
            ba.nama_bandara AS bandara_asal,
            ba.kode_bandara AS kode_asal,
            ba.kota AS kota_asal,
            bt.nama_bandara AS bandara_tujuan,
            bt.kode_bandara AS kode_tujuan,
            bt.kota AS kota_tujuan,
            rp.jarak_penerbangan
        FROM jadwal_penerbangan jp
        JOIN pesawat p ON jp.id_pesawat = p.id_pesawat
        JOIN maskapai m ON p.id_maskapai = m.id_maskapai
        JOIN rute_penerbangan rp ON jp.id_rute = rp.id_rute
        JOIN bandara ba ON rp.id_bandara_asal = ba.id_bandara
        JOIN bandara bt ON rp.id_bandara_tujuan = bt.id_bandara
    """
    cursor.execute(query)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "data": data})

# ==========================================
# 4. ENDPOINT TRANSAKSI BOOKING & PEMBAYARAN
# ==========================================

@app.route('/api/booking', methods=['GET'])
def get_booking():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT 
            b.id_booking,
            b.kode_booking,
            b.tanggal_booking,
            p.nama_penumpang,
            p.identitas_penumpang,
            p.email,
            pb.metode_pembayaran,
            pb.total_bayar,
            pb.tanggal_pembayaran
        FROM booking b
        JOIN penumpang p ON b.id_penumpang = p.id_penumpang
        LEFT JOIN pembayaran pb ON b.id_booking = pb.id_booking
    """
    cursor.execute(query)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({"status": "success", "data": data})

@app.route('/api/booking', methods=['POST'])
def create_booking():
    body = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    waktu_sekarang = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    query = "INSERT INTO booking (id_penumpang, kode_booking, tanggal_booking) VALUES (%s, %s, %s)"
    cursor.execute(query, (body['id_penumpang'], body['kode_booking'], waktu_sekarang))
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    
    return jsonify({
        "status": "success", 
        "message": "Booking berhasil dibuat", 
        "id_booking": new_id
    }), 201

@app.route('/api/pembayaran', methods=['POST'])
def create_pembayaran():
    body = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    waktu_sekarang = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    query = """
        INSERT INTO pembayaran (id_booking, tanggal_pembayaran, metode_pembayaran, total_bayar) 
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(query, (
        body['id_booking'], 
        waktu_sekarang, 
        body['metode_pembayaran'], 
        body['total_bayar']
    ))
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    
    return jsonify({
        "status": "success", 
        "message": "Pembayaran berhasil dicatat", 
        "id_pembayaran": new_id
    }), 201

@app.route('/api/tiket', methods=['POST'])
def cetak_tiket():
    body = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    waktu_sekarang = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    query = """
        INSERT INTO tiket (id_jadwal, nomor_tiket, nomor_kursi, tanggal_tiket) 
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(query, (
        body['id_jadwal'], 
        body['nomor_tiket'], 
        body['nomor_kursi'], 
        waktu_sekarang
    ))
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    
    return jsonify({
        "status": "success", 
        "message": "Tiket berhasil diterbitkan", 
        "id_tiket": new_id
    }), 201

if __name__ == '__main__':
    app.run(debug=True, port=5000)