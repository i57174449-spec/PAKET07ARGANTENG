import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import traceback
import sys

# ==========================================
# KONFIGURASI DATABASE
# ==========================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '', # Sesuaikan jika MySQL Anda menggunakan password
    'database': 'db_nilai_siswaarga'
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# ==========================================
# FUNGSI ANTI-CRASH (MENCEGAH APLIKASI TERTUTUP)
# ==========================================
def tangkap_error_global(exc_type, exc_value, exc_traceback):
    traceback.print_exception(exc_type, exc_value, exc_traceback)
    try:
        # Munculkan dialog error agar aplikasi tidak langsung close
        messagebox.showerror("Fatal Error Sistem", f"Terjadi kesalahan:\n{exc_value}\n\nSilakan cek koneksi database Anda.")
    except:
        pass # Abaikan jika GUI belum siap

sys.excepthook = tangkap_error_global

# ==========================================
# FUNGSI LOGIKA NILAI
# ==========================================
def hitung_nilai_akhir(tugas, praktik, ujian):
    return (tugas * 0.3) + (praktik * 0.3) + (ujian * 0.4)

def tentukan_predikat(nilai):
    if nilai >= 85: return "A"
    elif nilai >= 75: return "B"
    elif nilai >= 65: return "C"
    elif nilai >= 50: return "D"
    else: return "E"

# ==========================================
# FUNGSI DATABASE (DROPDOWN & TABEL)
# ==========================================
def load_combobox_data():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id_siswa, nama_siswa FROM siswa")
        siswa_data = cursor.fetchall()
        combo_siswa['values'] = [f"{row[0]} - {row[1]}" for row in siswa_data]
        
        cursor.execute("SELECT id_mapel, nama_mapel FROM mapel")
        mapel_data = cursor.fetchall()
        combo_mapel['values'] = [f"{row[0]} - {row[1]}" for row in mapel_data]
        
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        messagebox.showerror("Koneksi Database Gagal", f"Gagal memuat Dropdown:\n{err}\n\nPastikan XAMPP menyala dan database 'db_nilai_siswaarga' sudah dibuat.")
    except Exception as e:
        messagebox.showerror("Error Sistem", f"Terjadi kesalahan:\n{e}")

def tampilkan_data():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = """
            SELECT s.nis, s.nama_siswa, k.nama_kelas, m.nama_mapel, 
                   n.nilai_tugas, n.nilai_praktik, n.nilai_ujian, n.nilai_akhir, n.predikat
            FROM nilai n
            JOIN siswa s ON n.id_siswa = s.id_siswa
            JOIN kelas k ON s.id_kelas = k.id_kelas
            JOIN mapel m ON n.id_mapel = m.id_mapel
            ORDER BY n.nilai_akhir DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # Hapus data lama di tabel
        for row in tree.get_children():
            tree.delete(row)
            
        # Masukkan data baru
        for i, row in enumerate(rows):
            tree.insert("", "end", values=(i+1, row[0], row[1], row[2], row[3], f"{row[7]:.2f}", row[8]))
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Peringatan Tabel: {e}") # Print ke console saja agar tidak spam popup

def simpan_nilai():
    try:
        siswa_terpilih = combo_siswa.get()
        mapel_terpilih = combo_mapel.get()
        
        if not siswa_terpilih or not mapel_terpilih:
            messagebox.showwarning("Peringatan", "Pilih Siswa dan Mata Pelajaran terlebih dahulu!")
            return

        # Mengambil angka ID dari teks "1 - Budi Santoso"
        id_siswa = siswa_terpilih.split(" - ")[0]
        id_mapel = mapel_terpilih.split(" - ")[0]
        
        tugas = float(entry_tugas.get())
        praktik = float(entry_praktik.get())
        ujian = float(entry_ujian.get())
        
        akhir = hitung_nilai_akhir(tugas, praktik, ujian)
        predikat = tentukan_predikat(akhir)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        query = """INSERT INTO nilai (id_siswa, id_mapel, nilai_tugas, nilai_praktik, nilai_ujian, nilai_akhir, predikat) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s)"""
        val = (id_siswa, id_mapel, tugas, praktik, ujian, akhir, predikat)
        cursor.execute(query, val)
        conn.commit()
        
        cursor.close()
        conn.close()
        
        messagebox.showinfo("Sukses", f"Nilai berhasil disimpan!\nNilai Akhir: {akhir:.2f}\nPredikat: {predikat}")
        tampilkan_data()
        bersihkan_form()
    except ValueError:
        messagebox.showerror("Error Input", "Pastikan Nilai Tugas, Praktik, dan Ujian diisi dengan ANGKA!")
    except Exception as e:
        messagebox.showerror("Error Database", f"Gagal menyimpan:\n{e}")

def bersihkan_form():
    combo_siswa.set('')
    combo_mapel.set('')
    entry_tugas.delete(0, tk.END)
    entry_praktik.delete(0, tk.END)
    entry_ujian.delete(0, tk.END)


# ==========================================
# GUI UTAMA
# ==========================================
root = tk.Tk()
root.title("Aplikasi Pengolahan Nilai Siswa - db_nilai_siswaarga")
root.geometry("950x650")
root.configure(padx=10, pady=10)

# Frame Input
frame_input = tk.LabelFrame(root, text="Input Nilai Siswa", padx=10, pady=10, font=("Arial", 10, "bold"))
frame_input.pack(fill="x", pady=(0, 10))

tk.Label(frame_input, text="Pilih Siswa:").grid(row=0, column=0, sticky="w", pady=5)
combo_siswa = ttk.Combobox(frame_input, width=30, state="readonly")
combo_siswa.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_input, text="Pilih Mapel:").grid(row=0, column=2, sticky="w", padx=(20,0), pady=5)
combo_mapel = ttk.Combobox(frame_input, width=30, state="readonly")
combo_mapel.grid(row=0, column=3, padx=5, pady=5)

tk.Label(frame_input, text="Nilai Tugas:").grid(row=1, column=0, sticky="w", pady=5)
entry_tugas = tk.Entry(frame_input, width=33)
entry_tugas.grid(row=1, column=1, padx=5, pady=5)

tk.Label(frame_input, text="Nilai Praktik:").grid(row=1, column=2, sticky="w", padx=(20,0), pady=5)
entry_praktik = tk.Entry(frame_input, width=33)
entry_praktik.grid(row=1, column=3, padx=5, pady=5)

tk.Label(frame_input, text="Nilai Ujian:").grid(row=2, column=0, sticky="w", pady=5)
entry_ujian = tk.Entry(frame_input, width=33)
entry_ujian.grid(row=2, column=1, padx=5, pady=5)

btn_frame = tk.Frame(frame_input)
btn_frame.grid(row=3, column=0, columnspan=4, pady=10, sticky="we")
tk.Button(btn_frame, text="Simpan & Hitung Nilai", bg="#4CAF50", fg="white", width=20, command=simpan_nilai).pack(side="left", padx=5)
tk.Button(btn_frame, text="Refresh Data", bg="#2196F3", fg="white", width=15, command=tampilkan_data).pack(side="left", padx=5)
tk.Button(btn_frame, text="Bersihkan Form", bg="#f44336", fg="white", width=15, command=bersihkan_form).pack(side="left", padx=5)

# Frame Tabel
frame_tabel = tk.LabelFrame(root, text="Ranking & Daftar Nilai (Otomatis Urut Tertinggi)", padx=10, pady=10, font=("Arial", 10, "bold"))
frame_tabel.pack(fill="both", expand=True)

columns = ("Rank", "NIS", "Nama Siswa", "Kelas", "Mata Pelajaran", "Nilai Akhir", "Predikat")
tree = ttk.Treeview(frame_tabel, columns=columns, show="headings", height=15)

tree.heading("Rank", text="Rank")
tree.column("Rank", width=50, anchor="center")
tree.heading("NIS", text="NIS")
tree.column("NIS", width=80, anchor="center")
tree.heading("Nama Siswa", text="Nama Siswa")
tree.column("Nama Siswa", width=150)
tree.heading("Kelas", text="Kelas")
tree.column("Kelas", width=100)
tree.heading("Mata Pelajaran", text="Mata Pelajaran")
tree.column("Mata Pelajaran", width=150)
tree.heading("Nilai Akhir", text="Nilai Akhir")
tree.column("Nilai Akhir", width=80, anchor="center")
tree.heading("Predikat", text="Predikat")
tree.column("Predikat", width=80, anchor="center")

tree.pack(fill="both", expand=True)

scrollbar = ttk.Scrollbar(frame_tabel, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
scrollbar.place(relx=1.0, rely=0, relheight=1.0, anchor="ne")

# ==========================================
# INISIALISASI DATA (DIJALANKAN SETELAH GUI SIAP)
# ==========================================
def mulai_aplikasi():
    # Fungsi ini dipanggil setelah GUI benar-benar tergambar di layar
    load_combobox_data()
    tampilkan_data()

# root.after(500, mulai_aplikasi) akan menunda eksekusi database selama 0.5 detik
# agar jendela GUI sempat muncul terlebih dahulu.
root.after(500, mulai_aplikasi)

# Mulai Loop GUI
root.mainloop()