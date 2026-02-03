import socket
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

#  SETTINGS
TIMEOUT = 1
MAX_THREADS = 100
LOG_FILE = "scan_results.txt"
stop_scan = False

#  LOGGING
def log_result(text):
    with open(LOG_FILE, "a") as file:
        file.write(text + "\n")

#  PORT SCAN
def scan_port(target, port, output_box):
    global stop_scan

    if stop_scan:
        return

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(TIMEOUT)
        result = sock.connect_ex((target, port))

        if result == 0:
            try:
                service = socket.getservbyport(port)
            except:
                service = "Unknown"

            text = f"[OPEN] Port {port} ({service})"
            output_box.insert(tk.END, text + "\n")
            log_result(text)

        sock.close()
    except:
        pass

#  START SCAN
def start_scan():
    global stop_scan
    stop_scan = False

    target = entry_ip.get()
    start_port = entry_start.get()
    end_port = entry_end.get()

    if not target or not start_port or not end_port:
        messagebox.showerror("Error", "Please fill all fields")
        return

    try:
        start_port = int(start_port)
        end_port = int(end_port)
    except ValueError:
        messagebox.showerror("Error", "Ports must be numbers")
        return

    output_box.delete(1.0, tk.END)
    progress_bar["value"] = 0
    progress_bar["maximum"] = end_port - start_port + 1

    header = f"\nScan started at {datetime.now()}\nTarget: {target}\nPorts: {start_port}-{end_port}\n"
    output_box.insert(tk.END, header)
    log_result(header)

    scanned = 0
    threads = []

    for port in range(start_port, end_port + 1):
        if stop_scan:
            output_box.insert(tk.END, "\nScan stopped by user.\n")
            log_result("Scan stopped by user.\n")
            break

        t = threading.Thread(target=scan_port, args=(target, port, output_box))
        threads.append(t)
        t.start()

        scanned += 1
        progress_bar["value"] = scanned
        root.update_idletasks()

        if len(threads) >= MAX_THREADS:
            for thread in threads:
                thread.join()
            threads = []

    for thread in threads:
        thread.join()

    if not stop_scan:
        output_box.insert(tk.END, "\nScan completed.\n")
        log_result("Scan completed.\n")

#  STOP SCAN
def stop_scanning():
    global stop_scan
    stop_scan = True

#  GUI
root = tk.Tk()
root.title("Port Scanner")
root.geometry("650x500")
root.resizable(False, False)
root.configure(bg="#1e1e1e")

title = tk.Label(root, text="Port Scanner",
                 font=("Helvetica", 16, "bold"),
                 bg="#1e1e1e", fg="white")
title.pack(pady=10)

frame = tk.Frame(root, bg="#1e1e1e")
frame.pack()

tk.Label(frame, text="Target IP:",
         bg="#1e1e1e", fg="white").grid(row=0, column=0, padx=5, pady=5)
entry_ip = tk.Entry(frame, width=25)
entry_ip.grid(row=0, column=1)

tk.Label(frame, text="Start Port:",
         bg="#1e1e1e", fg="white").grid(row=1, column=0, padx=5)
entry_start = tk.Entry(frame, width=25)
entry_start.grid(row=1, column=1)

tk.Label(frame, text="End Port:",
         bg="#1e1e1e", fg="white").grid(row=2, column=0, padx=5)
entry_end = tk.Entry(frame, width=25)
entry_end.grid(row=2, column=1)

btn_frame = tk.Frame(root, bg="#1e1e1e")
btn_frame.pack(pady=10)

start_btn = tk.Button(btn_frame, text="Start Scan",
                      command=start_scan,
                      bg="#4CAF50", fg="white",
                      font=("Helvetica", 11), width=15)
start_btn.grid(row=0, column=0, padx=10)

stop_btn = tk.Button(btn_frame, text="Stop Scan",
                     command=stop_scanning,
                     bg="#E53935", fg="white",
                     font=("Helvetica", 11), width=15)
stop_btn.grid(row=0, column=1, padx=10)

progress_bar = ttk.Progressbar(root, length=500)
progress_bar.pack(pady=10)

output_box = tk.Text(root, height=15, width=75,
                     bg="#2e2e2e", fg="#00ff00",
                     insertbackground="white")
output_box.pack(pady=10)

root.mainloop()
