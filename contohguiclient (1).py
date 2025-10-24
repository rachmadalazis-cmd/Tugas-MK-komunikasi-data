import tkinter as tk
from tkinter import messagebox, scrolledtext
import datetime
import socket
import threading

class TCPClientGUI:
    def __init__(self, window):
        self.window = window
        self.window.configure(bg="black")
        self.window.title("Klien TCP")
        self.window.geometry("500x500")
        self.window.resizable(False,False)
        

        self.client_socket = None
        self.is_connected = False
        
        # --- Frame Konfigurasi ---
        self.config_frame = tk.Frame(self.window, padx=10, pady=10)
        self.config_frame.pack(pady=10)
        
        tk.Label(self.config_frame, text="Nama:").grid(row=1, column=0, sticky="w")
        self.nama_entry = tk.Entry(self.config_frame)
        self.nama_entry.insert(0, "AAAA")  # Default Nama
        self.nama_entry.grid(row=2, column=0, padx=10, pady=10)
      
        tk.Label(self.config_frame, text="IP Address:").grid(row=3, column=0, sticky="w")
        self.ip_entry = tk.Entry(self.config_frame)
        self.ip_entry.insert(0, "0.0.0.0")  # Default IP
        self.ip_entry.grid(row=4, column=0, padx=10, pady=10)
        
        tk.Label(self.config_frame, text="Port:").grid(row=5, column=0, sticky="w")
        self.port_entry = tk.Entry(self.config_frame)
        self.port_entry.insert(0, "00000")  # Default Port
        self.port_entry.grid(row=6, column=0, padx=10, pady=10)
        
        self.connect_button = tk.Button(self.config_frame, text="Sambungkan", command=self.connect_to_server)
        self.connect_button.grid(row=6, column=6, padx=10, pady=10)
        
        self.disconnect_button = tk.Button(self.config_frame, text="Putuskan", command=self.disconnect_from_server, state=tk.DISABLED)
        self.disconnect_button.grid(row=6, column=1, padx=10, pady=10)

        # --- Frame Komunikasi ---
        self.chat_frame = tk.Frame(self.window, padx=10, pady=10)
        
        self.chat_history = scrolledtext.ScrolledText(self.chat_frame, wrap=tk.WORD, state='disabled')
        self.chat_history.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
        
        self.msg_entry = tk.Entry(self.chat_frame)
        self.msg_entry.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.X, expand=True)
        self.msg_entry.bind("<Return>", self.send_message_event)  # Kirim pesan dengan tombol Enter
        
        self.send_button = tk.Button(self.chat_frame, text="Kirim", command=self.send_message)
        self.send_button.pack(side=tk.RIGHT, padx=5, pady=5)

    def log(msg):
        waktu = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{waktu}] {msg}")

    def connect_to_server(self):
        if self.is_connected:
            messagebox.showwarning("Peringatan", "Sudah terhubung ke server.")
            return
        
        try:
            nama = self.nama_entry.get()
            ip = self.ip_entry.get()
            port = int(self.port_entry.get())
            
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((ip, port))
            nama = self.nama_entry.get().strip()
            self.client_socket.send(nama.encode('utf-8'))
            self.is_connected = True
            
            self.update_gui_state()
            self.log_message(f"Berhasil terhubung ke {nama}:{ip}:{port}\n")
            
            # Memulai thread untuk menerima pesan
            receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            receive_thread.start()

        except Exception as e:
            messagebox.showerror("Error Koneksi", f"Tidak dapat terhubung ke server: {e}")

    def disconnect_from_server(self):
        if not self.is_connected:
            return
            
        self.is_connected = False
        self.client_socket.close()
        self.update_gui_state()
        self.log_message("Koneksi diputus.\n")
    
    def update_gui_state(self):
        """Mengubah status widget berdasarkan koneksi."""
        if self.is_connected:
            self.config_frame.pack_forget()  # Sembunyikan frame konfigurasi
            self.chat_frame.pack(fill=tk.BOTH, expand=True) # Tampilkan frame chat
            self.connect_button.config(state=tk.DISABLED)
            self.disconnect_button.config(state=tk.NORMAL)
            self.msg_entry.focus()
        else:
            self.config_frame.pack(pady=10) # Tampilkan frame konfigurasi
            self.chat_frame.pack_forget() # Sembunyikan frame chat
            self.connect_button.config(state=tk.NORMAL)
            self.disconnect_button.config(state=tk.DISABLED)

    def receive_messages(self):
        while self.is_connected:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if message:
                    self.log_message(f"Server: {message}\n")
                else:
                    # Server menutup koneksi
                    self.disconnect_from_server()
                    break
            except (socket.error, OSError):
                # Server menutup koneksi atau terjadi error
                if self.is_connected: # Hanya tampilkan jika belum terputus
                    self.log_message("Koneksi ke server terputus.\n")
                    self.disconnect_from_server()
                break

    def send_message_event(self, event):
        self.send_message()

    def send_message(self):
        if not self.is_connected:
            messagebox.showwarning("Peringatan", "Tidak terhubung ke server.")
            return

        message = self.msg_entry.get()
        if message:
            try:
                self.client_socket.sendall(message.encode('utf-8'))
                self.log_message(f"Azis: {message}\n")
                self.msg_entry.delete(0, tk.END)
            except Exception as e:
                self.log_message(f"Gagal mengirim pesan: {e}\n")
                self.disconnect_from_server()

    def log_message(self, message):
        """Menambahkan pesan ke riwayat chat."""
        self.chat_history.config(state='normal')
        self.chat_history.insert(tk.END, message)
        self.chat_history.see(tk.END)
        self.chat_history.config(state='disabled')

# Menjalankan aplikasi
if __name__ == "__main__":
    root = tk.Tk()
    app = TCPClientGUI(root)
    app.update_gui_state() # Memastikan frame yang benar ditampilkan di awal
    root.mainloop()