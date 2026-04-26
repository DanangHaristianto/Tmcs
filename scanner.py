import tkinter as tk
import os

def scan():
    target = entry.get()
    os.system(f"nmap {192.168.1.128}")

root = tk.Tk()
root.title("Simple Scanner")
tk.Label(root, text="192.168.1.128:").pack()
entry = tk.Entry(root)
entry.pack()

tk.Button(root, text="Scan", command=scan).pack()

root.mainloop()
