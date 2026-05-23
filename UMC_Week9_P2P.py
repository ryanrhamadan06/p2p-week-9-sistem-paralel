import socket
import threading
import sys

# PENGGUNAAN: python UMC_week9_P2P.py <IP_SAYA> <PORT_SAYA>
if len(sys.argv) < 3:
    print("Format salah! Gunakan: python UMC_week9_P2P.py <IP_SAYA> <PORT_SAYA>")
    sys.exit()

MY_IP = sys.argv[1]
MY_PORT = int(sys.argv[2])

# WAJIB SAMA DI SEMUA NOTEBOOK
# Ganti IP di bawah ini dengan IP asli ke-3 notebook kelompok Anda saat praktikum
KNOWN_PEERS = [
    ('194.5.128.180', 5001), 
    ('194.5.135.148', 5001),
    ('194.5.130.254', 5001)
]

# --- FITUR WAJIB: DATA & SYNCHRONIZATION ---
# 1. Variabel penampung daftar file lokal (Simulasi awal register_file)
LOCAL_FILES = ["Tugas 9.pdf", "materi 9.pdf"] 

# 2. Counter untuk menghitung beban traffic jaringan (Untuk Percobaan 3)
TOTAL_SEARCH_RECEIVED = 0


def register_file(filename):
    """Menambahkan file baru ke dalam daftar sharing lokal"""
    if filename.lower() not in [f.lower() for f in LOCAL_FILES]:
        LOCAL_FILES.append(filename)
        print(f"[SUCCESS] File '{filename}' berhasil didaftarkan ke jaringan lokal.")
    else:
        print(f"[INFO] File '{filename}' sudah terdaftar sebelumnya.")


def handle_client(conn, addr):
    """Fungsi Server-Side untuk melayani request pencarian dari peer lain"""
    global TOTAL_SEARCH_RECEIVED
    try:
        data = conn.recv(1024).decode()
        if data.startswith("SEARCH"):
            # Increment counter setiap kali menerima pesan SEARCH (Percobaan 3)
            TOTAL_SEARCH_RECEIVED += 1 
            
            filename = data.split(":")[1]
            print(f"\n[REQUEST] Peer {addr} mencari file: {filename}")
            print(f"[TRAFFIC COUNT] Total request SEARCH yang diterima node ini: {TOTAL_SEARCH_RECEIVED}")
            
            # Pengecekan apakah file ada di daftar lokal (Case-Insensitive)
            if filename.lower() in [f.lower() for f in LOCAL_FILES]:
                response_msg = f"FOUND: File '{filename}' ditemukan di {MY_IP}:{MY_PORT}"
            else:
                response_msg = f"NOT_FOUND: File '{filename}' tidak ada di {MY_IP}"
                
            conn.send(response_msg.encode())
    except Exception as e:
        pass
    finally:
        conn.close()


def server_mode():
    """Menjalankan server di background agar node selalu stand-by menerima request"""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Reuse address agar port tidak 'address already in use' saat restart cepat
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((MY_IP, MY_PORT))
    s.listen(5)
    print(f"[*] Node P2P Aktif Berjalan di {MY_IP}:{MY_PORT}")
    print(f"[*] File lokal Anda saat ini: {LOCAL_FILES}")
    
    while True:
        conn, addr = s.accept()
        # Threading krusial agar proses listen server tidak memblokir UI menu utama
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


def search_file(filename):
    """Mengirim request pencarian ke semua peer di KNOWN_PEERS"""
    print(f"\n[START SEARCH] Mencari file '{filename}' ke seluruh jaringan...")
    
    for p_ip, p_port in KNOWN_PEERS:
        # Jangan mengirim query ke diri sendiri
        if p_ip == MY_IP and p_port == MY_PORT:
            continue
            
        try:
            c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            c.settimeout(2) # Timeout 2 detik agar tidak hang jika peer mati (Percobaan 2)
            c.connect((p_ip, p_port))
            c.send(f"SEARCH:{filename}".encode())
            
            response = c.recv(1024).decode()
            print(f"[RESPONSE] Dari {p_ip}:{p_port} -> {response}")
            c.close()
        except socket.timeout:
            print(f"[ERROR] Peer {p_ip}:{p_port} Waktu habis (Timeout 2 detik).")
        except Exception as e:
            print(f"[ERROR] Peer {p_ip}:{p_port} tidak dapat dijangkau/mati.")


# 1. Jalankan fungsi server di background (Daemon Thread)
threading.Thread(target=server_mode, daemon=True).start()

# 2. Main Loop UI Terminal
while True:
    print("\n" + "="*25)
    print("      UMC P2P MENU       ")
    print("="*25)
    print("1. Search File (Cari di Jaringan)")
    print("2. Register File (Tambah File Lokal)")
    print("3. Lihat Daftar File Lokal")
    print("4. Lihat Total Traffic Search")
    print("5. Exit")
    
    cmd = input("Pilihan: ")
    
    if cmd == '1':
        fname = input("Masukkan nama file yang dicari: ")
        search_file(fname)
    elif cmd == '2':
        fname = input("Masukkan nama file baru yang ingin di-share: ")
        register_file(fname)
    elif cmd == '3':
        print(f"\nDaftar File Lokal Anda: {LOCAL_FILES}")
    elif cmd == '4':
        print(f"\nTotal request SEARCH yang telah diproses node ini: {TOTAL_SEARCH_RECEIVED}")
    elif cmd == '5':
        print("Keluar dari aplikasi P2P. Sampai jumpa!")
        break
    else:
        print("[!] Pilihan tidak valid.")