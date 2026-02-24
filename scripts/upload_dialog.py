#!/usr/bin/env python3
"""Tkinter UI for image upload, object detection, and image cutting.

Usage:
  python scripts/upload_dialog.py

Features:
- Select single or multiple image files
- Detect objects in images
- Cut images into pieces
- Group photos (optional)
"""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import sys
import os

# Add parent directory to path for myapp imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.myapp import detect_objects, print_detection_results, cut_image_and_save


class ImageToolApp:
    def __init__(self, root):
        self.root = root
        root.title('Image Processing Tools')
        root.geometry('700x500')
        
        self.selected_file = None
        
        # Title label
        title = tk.Label(root, text='Image Processing Tools', font=('Arial', 14, 'bold'))
        title.pack(pady=10)
        
        # File selection frame
        file_frame = tk.LabelFrame(root, text='File Selection', padx=10, pady=10)
        file_frame.pack(fill='x', padx=10, pady=5)
        
        self.select_btn = tk.Button(file_frame, text='Select Image File', command=self.select_file, 
                                     bg='#4CAF50', fg='white', padx=20, pady=8)
        self.select_btn.pack(side='left', padx=5)
        
        self.file_label = tk.Label(file_frame, text='No file selected', fg='gray')
        self.file_label.pack(side='left', padx=10)
        
        # Operations frame
        ops_frame = tk.LabelFrame(root, text='Operations', padx=10, pady=10)
        ops_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.detect_btn = tk.Button(ops_frame, text='Detect Objects', command=self.detect_objects_dialog,
                                     bg='#2196F3', fg='white', padx=20, pady=8, state='disabled')
        self.detect_btn.pack(fill='x', pady=5)
        
        self.cut_btn = tk.Button(ops_frame, text='Cut Image', command=self.cut_image_dialog,
                                 bg='#FF9800', fg='white', padx=20, pady=8, state='disabled')
        self.cut_btn.pack(fill='x', pady=5)
        
        # Output frame
        output_frame = tk.LabelFrame(root, text='Output', padx=10, pady=10)
        output_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.output_text = tk.Text(output_frame, height=10, width=80, state='disabled')
        self.output_text.pack(fill='both', expand=True)
        
        # Scrollbar for output
        scrollbar = tk.Scrollbar(output_frame, command=self.output_text.yview)
        self.output_text.config(yscrollcommand=scrollbar.set)
        
        # Bottom buttons
        bottom_frame = tk.Frame(root)
        bottom_frame.pack(fill='x', padx=10, pady=10)
        
        self.clear_btn = tk.Button(bottom_frame, text='Clear Output', command=self.clear_output)
        self.clear_btn.pack(side='left', padx=5)
        
        self.quit_btn = tk.Button(bottom_frame, text='Quit', command=root.quit, bg='#f44336', fg='white')
        self.quit_btn.pack(side='right', padx=5)
    
    def select_file(self):
        """Open file dialog to select an image."""
        file_path = filedialog.askopenfilename(
            title='Select Image',
            filetypes=[('Image files', '*.jpg *.jpeg *.png *.bmp *.gif'),
                      ('All files', '*.*')]
        )
        if file_path:
            self.selected_file = file_path
            filename = Path(file_path).name
            self.file_label.config(text=filename, fg='green')
            self.detect_btn.config(state='normal')
            self.cut_btn.config(state='normal')
            self.log_output(f'✓ Selected: {filename}')
    
    def detect_objects_dialog(self):
        """Dialog for object detection settings."""
        if not self.selected_file:
            messagebox.showwarning('No file', 'Please select an image first')
            return
        
        # Ask for confidence threshold
        conf_str = simpledialog.askstring('Object Detection',
                                          'Enter confidence threshold (0.0-1.0)\n[default: 0.5]:',
                                          initialvalue='0.5')
        if conf_str is None:
            return
        
        try:
            confidence = float(conf_str)
            if confidence < 0 or confidence > 1:
                messagebox.showerror('Invalid input', 'Confidence must be between 0.0 and 1.0')
                return
        except ValueError:
            messagebox.showerror('Invalid input', 'Please enter a valid number')
            return
        
        self.run_object_detection(confidence)
    
    def run_object_detection(self, confidence=0.5):
        """Run object detection on the selected image."""
        try:
            self.log_output(f'\n🔍 Detecting objects in {Path(self.selected_file).name}...')
            self.root.update()
            
            results = detect_objects(self.selected_file, confidence_threshold=confidence)
            
            # Capture and display results
            self.log_output('\n=== Detection Results ===')
            self.log_output(f'Image: {Path(self.selected_file).name}')
            self.log_output(f'Objects found: {len(results["detections"])}')
            
            for i, det in enumerate(results['detections'], 1):
                self.log_output(f'  {i}. {det["label"]}: {det["score"]:.1%}')
            
            messagebox.showinfo('Success', f'Detected {len(results["detections"])} objects')
        except Exception as e:
            messagebox.showerror('Error', f'Detection failed: {e}')
            self.log_output(f'❌ Error: {e}')
    
    def cut_image_dialog(self):
        """Dialog for image cutting settings."""
        if not self.selected_file:
            messagebox.showwarning('No file', 'Please select an image first')
            return
        
        # Ask for grid dimensions
        rows_str = simpledialog.askstring('Cut Image', 'Number of rows [default: 2]:', initialvalue='2')
        if rows_str is None:
            return
        
        try:
            rows = int(rows_str)
            if rows < 1:
                messagebox.showerror('Invalid input', 'Rows must be at least 1')
                return
        except ValueError:
            messagebox.showerror('Invalid input', 'Please enter a valid number')
            return
        
        cols_str = simpledialog.askstring('Cut Image', 'Number of columns [default: 2]:', initialvalue='2')
        if cols_str is None:
            return
        
        try:
            cols = int(cols_str)
            if cols < 1:
                messagebox.showerror('Invalid input', 'Columns must be at least 1')
                return
        except ValueError:
            messagebox.showerror('Invalid input', 'Please enter a valid number')
            return
        
        # Ask for output directory
        output_dir = filedialog.askdirectory(title='Select Output Directory')
        if not output_dir:
            return
        
        self.run_image_cutting(rows, cols, output_dir)
    
    def run_image_cutting(self, rows, cols, output_dir):
        """Run image cutting on the selected image."""
        try:
            self.log_output(f'\n✂️  Cutting {Path(self.selected_file).name} into {rows}x{cols}...')
            self.root.update()
            
            saved_paths = cut_image_and_save(
                self.selected_file,
                output_dir,
                rows=rows,
                cols=cols,
                prefix='piece'
            )
            
            self.log_output(f'✓ Successfully saved {len(saved_paths)} pieces:')
            for path in saved_paths:
                self.log_output(f'  - {Path(path).name}')
            
            messagebox.showinfo('Success', f'Saved {len(saved_paths)} image pieces to:\n{output_dir}')
        except Exception as e:
            messagebox.showerror('Error', f'Cutting failed: {e}')
            self.log_output(f'❌ Error: {e}')
    
    def log_output(self, message):
        """Append message to output text area."""
        self.output_text.config(state='normal')
        self.output_text.insert(tk.END, message + '\n')
        self.output_text.see(tk.END)
        self.output_text.config(state='disabled')
    
    def clear_output(self):
        """Clear output text area."""
        self.output_text.config(state='normal')
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state='disabled')

def main():
    root = tk.Tk()
    app = ImageToolApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
