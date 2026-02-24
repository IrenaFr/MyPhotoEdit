#!/usr/bin/env python3
"""Simple Tkinter dialog to select images and run the grouping script.

Usage:
  python scripts/upload_dialog.py

Behavior:
- Select multiple image files with the file picker.
- Files are copied into `images/uploads_<timestamp>/`.
- Calls the grouping script using the same Python interpreter.
"""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import shutil
import subprocess
import sys
import time


SCRIPT = Path(__file__).resolve().parent / 'group_photos.py'


class App:
    def __init__(self, root):
        self.root = root
        root.title('Upload & Group Photos')

        self.select_btn = tk.Button(root, text='Select Images', command=self.select_files)
        self.select_btn.pack(fill='x', padx=8, pady=6)

        self.listbox = tk.Listbox(root, width=80, height=12)
        self.listbox.pack(fill='both', expand=True, padx=8)

        self.group_btn = tk.Button(root, text='Group Selected', command=self.group_selected)
        self.group_btn.pack(fill='x', padx=8, pady=6)

        self.quit_btn = tk.Button(root, text='Quit', command=root.quit)
        self.quit_btn.pack(fill='x', padx=8, pady=(0,8))

        self.selected = []

    def select_files(self):
        files = filedialog.askopenfilenames(title='Select images', filetypes=[
            ('Image files', '*.jpg *.jpeg *.png *.bmp *.gif'), ('All files', '*.*')])
        if not files:
            return
        self.selected = list(files)
        self.listbox.delete(0, tk.END)
        for f in self.selected:
            self.listbox.insert(tk.END, f)

    def group_selected(self):
        if not self.selected:
            messagebox.showinfo('No files', 'Please select images first')
            return

        ts = int(time.time())
        dest_root = Path('images') / f'uploads_{ts}'
        dest_root.mkdir(parents=True, exist_ok=True)

        for f in self.selected:
            try:
                shutil.copy2(f, dest_root / Path(f).name)
            except Exception as e:
                messagebox.showwarning('Copy failed', f'Failed to copy {f}: {e}')
                return

        # Call grouping script
        if not SCRIPT.exists():
            messagebox.showerror('Missing script', f'Could not find grouping script: {SCRIPT}')
            return

        cmd = [sys.executable, str(SCRIPT), '--input', str(dest_root), '--output', 'grouped', '--tolerance', '0.6']
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            messagebox.showerror('Grouping failed', f'Grouping script failed: {e}')
            return

        messagebox.showinfo('Done', f'Grouped photos from {dest_root} into grouped/')


def main():
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == '__main__':
    main()
