# huffman_gui.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import threading
from huffman_backend import (Node, MinHeap, build_frequency, make_heap, 
                           generate_codes, compress, decompress_binary_file,
                           build_huffman_tree_from_frequency, compress_large_file,
                           is_text_file, get_file_preview)

class HuffmanGUI:
    def __init__(self, root): 
        self.root = root
        self.root.title("Huffman File Compressor")
        self.root.geometry("900x700")
        self.root.configure(bg='#2c3e50')
        
        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()
        
        self.setup_ui()
        self.codes = {}
        self.root_node = None
        self.compressed_filename = "compressed.bin"
        
    def configure_styles(self):
        self.style.configure('Title.TLabel', 
                           background='#2c3e50', 
                           foreground='#ecf0f1', 
                           font=('Arial', 16, 'bold'))
        
        self.style.configure('Subtitle.TLabel', 
                           background='#34495e', 
                           foreground='#bdc3c7', 
                           font=('Arial', 10))
        
        self.style.configure('Custom.TButton', 
                           background='#3498db', 
                           foreground='white',
                           font=('Arial', 10, 'bold'),
                           padding=(20, 10))
        
        self.style.configure('Success.TButton', 
                           background='#27ae60', 
                           foreground='white',
                           font=('Arial', 10, 'bold'))
        
        self.style.configure('Warning.TButton',
                           background='#e74c3c',
                           foreground='white',
                           font=('Arial', 10, 'bold'))
        
        self.style.configure('Frame.TFrame', 
                           background='#34495e')
        
        self.style.configure('Text.TFrame', 
                           background='#2c3e50')

    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, style='Frame.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="🎯 Huffman File Compressor", 
                               style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        # Description
        desc_label = ttk.Label(main_frame, 
                              text="Compress your text files using Huffman Coding Algorithm", 
                              style='Subtitle.TLabel')
        desc_label.pack(pady=(0, 30))
        
        # File selection frame
        file_frame = ttk.Frame(main_frame, style='Frame.TFrame')
        file_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.file_path = tk.StringVar()
        ttk.Label(file_frame, text="Selected File:", style='Subtitle.TLabel').pack(anchor='w')
        
        file_input_frame = ttk.Frame(file_frame, style='Frame.TFrame')
        file_input_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Entry(file_input_frame, textvariable=self.file_path, font=('Arial', 10), 
                 width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        ttk.Button(file_input_frame, text="Browse", 
                  command=self.browse_file, style='Custom.TButton').pack(side=tk.RIGHT)
        
        # File type indicator
        self.file_type_var = tk.StringVar(value="File Type: Not selected")
        self.file_type_label = ttk.Label(file_frame, textvariable=self.file_type_var, 
                                        style='Subtitle.TLabel')
        self.file_type_label.pack(anchor='w', pady=(5, 0))
        
        # Stats frame
        self.stats_frame = ttk.LabelFrame(main_frame, text="Compression Statistics", 
                                         style='Frame.TFrame')
        self.stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        stats_grid = ttk.Frame(self.stats_frame, style='Frame.TFrame')
        stats_grid.pack(fill=tk.X, padx=10, pady=10)
        
        self.original_size_var = tk.StringVar(value="Original Size: -")
        self.compressed_size_var = tk.StringVar(value="Compressed Size: -")
        self.compression_ratio_var = tk.StringVar(value="Compression Ratio: -")
        self.space_saving_var = tk.StringVar(value="Space Saving: -")
        
        ttk.Label(stats_grid, textvariable=self.original_size_var, 
                 style='Subtitle.TLabel').grid(row=0, column=0, sticky='w', padx=(0, 20))
        ttk.Label(stats_grid, textvariable=self.compressed_size_var, 
                 style='Subtitle.TLabel').grid(row=0, column=1, sticky='w', padx=(0, 20))
        ttk.Label(stats_grid, textvariable=self.compression_ratio_var, 
                 style='Subtitle.TLabel').grid(row=1, column=0, sticky='w', padx=(0, 20))
        ttk.Label(stats_grid, textvariable=self.space_saving_var, 
                 style='Subtitle.TLabel').grid(row=1, column=1, sticky='w')
        
        # Control buttons
        button_frame = ttk.Frame(main_frame, style='Frame.TFrame')
        button_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.compress_btn = ttk.Button(button_frame, text="Compress File", 
                                      command=self.compress_file, style='Custom.TButton')
        self.compress_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.decompress_btn = ttk.Button(button_frame, text="Decompress File", 
                                        command=self.decompress_file, style='Custom.TButton')
        self.decompress_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="Clear All", 
                  command=self.clear_all, style='Custom.TButton').pack(side=tk.LEFT)
        
        # Create Test File button
        ttk.Button(button_frame, text="Create Test File", 
                  command=self.create_test_file, style='Success.TButton').pack(side=tk.LEFT, padx=(10, 0))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=(0, 20))
        
        # Notebook for different views
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Frequency tab
        freq_frame = ttk.Frame(notebook, style='Frame.TFrame')
        notebook.add(freq_frame, text="Character Frequencies")
        
        self.freq_text = scrolledtext.ScrolledText(freq_frame, height=10, 
                                                  bg='#2c3e50', fg='#ecf0f1', 
                                                  font=('Consolas', 9))
        self.freq_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Huffman Codes tab
        codes_frame = ttk.Frame(notebook, style='Frame.TFrame')
        notebook.add(codes_frame, text="Huffman Codes")
        
        self.codes_text = scrolledtext.ScrolledText(codes_frame, height=10, 
                                                   bg='#2c3e50', fg='#ecf0f1', 
                                                   font=('Consolas', 9))
        self.codes_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Preview tab
        preview_frame = ttk.Frame(notebook, style='Frame.TFrame')
        notebook.add(preview_frame, text="File Preview")
        
        preview_grid = ttk.Frame(preview_frame, style='Frame.TFrame')
        preview_grid.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(preview_grid, text="Original Text:", style='Subtitle.TLabel').grid(row=0, column=0, sticky='w')
        ttk.Label(preview_grid, text="Modified Text:", style='Subtitle.TLabel').grid(row=0, column=1, sticky='w')
        
        self.original_preview = scrolledtext.ScrolledText(preview_grid, height=8, 
                                                         bg='#2c3e50', fg='#ecf0f1', 
                                                         font=('Consolas', 9))
        self.original_preview.grid(row=1, column=0, sticky='nsew', padx=(0, 5))
        
        self.decompressed_preview = scrolledtext.ScrolledText(preview_grid, height=8, 
                                                            bg='#2c3e50', fg='#ecf0f1', 
                                                            font=('Consolas', 9))
        self.decompressed_preview.grid(row=1, column=1, sticky='nsew', padx=(5, 0))
        
        preview_grid.columnconfigure(0, weight=1)
        preview_grid.columnconfigure(1, weight=1)
        preview_grid.rowconfigure(1, weight=1)

    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select text file to compress",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            file_size = os.path.getsize(filename)
            if file_size > 100 * 1024 * 1024:  # 100MB limit
                messagebox.showwarning("Warning", "File too large. Please select a file under 100MB.")
                return
            
            # Check if file is text or binary
            if not is_text_file(filename):
                result = messagebox.askyesno(
                    "Binary File Detected", 
                    "The selected file appears to be binary.\n\n"
                    "Huffman compression works best with text files. "
                    "Binary files may not compress well and could produce unexpected results.\n\n"
                    "Do you want to continue with this file?"
                )
                if not result:
                    return
                file_type = "Binary"
            else:
                file_type = "Text"
            
            self.file_path.set(filename)
            self.file_type_var.set(f"File Type: {file_type}")
            self.load_file_preview(filename)

    def load_file_preview(self, filename):
        try:
            preview, file_type = get_file_preview(filename)
            self.original_preview.delete(1.0, tk.END)
            self.original_preview.insert(1.0, preview)
        except Exception as e:
            messagebox.showerror("Error", f"Could not read file: {str(e)}")

    def create_test_file(self):
        """Create a sample text file for testing"""
        test_content = """This is a test file for Huffman compression.
Huffman coding is a lossless data compression algorithm.
The goal is to reduce the size of data without losing any information.
It works by assigning variable-length codes to input characters.
More frequent characters get shorter codes, less frequent get longer codes.
This is the fundamental concept behind Huffman coding.

Sample text with various characters:
ABCDEFGHIJKLMNOPQRSTUVWXYZ
abcdefghijklmnopqrstuvwxyz
0123456789
!@#$%^&*()_+-=[]{}|;:,.<>?

Repeated characters: aaaa bbbb cccc dddd eeee
Common words: the quick brown fox jumps over the lazy dog.
"""
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            title="Save test file as"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(test_content)
                self.file_path.set(filename)
                self.file_type_var.set("File Type: Text")
                self.load_file_preview(filename)
                messagebox.showinfo("Success", f"Test file created successfully!\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not create test file: {str(e)}")

    def compress_file(self):
        if not self.file_path.get():
            messagebox.showwarning("Warning", "Please select a file first!")
            return

        if not os.path.exists(self.file_path.get()):
            messagebox.showerror("Error", "Selected file does not exist!")
            return

        self.progress.start()
        self.compress_btn.config(state='disabled')

        def _compress_thread():
            try:
                input_filename = self.file_path.get()
                file_size = os.path.getsize(input_filename)
                
                # Ask user for save location
                output_file = filedialog.asksaveasfilename(
                    defaultextension=".bin",
                    filetypes=[("Binary files", "*.bin"), ("All files", "*.*")],
                    title="Save compressed file as"
                )

                if not output_file:
                    self.root.after(0, self._compression_finished)
                    return

                self.compressed_filename = output_file
                original_size = file_size

                # Check if file is text
                if not is_text_file(input_filename):
                    self.root.after(0, lambda: messagebox.showerror(
                        "Error", 
                        "Cannot compress binary files with this version.\n"
                        "Please select a text file (.txt) with UTF-8 encoding."
                    ))
                    return

                # For small files, read entire content
                if file_size < 1024 * 1024:  # 1MB threshold
                    with open(input_filename, 'r', encoding='utf-8') as file:
                        text = file.read()

                    # Build Huffman tree
                    freq_dict = build_frequency(text)
                    self.root_node = build_huffman_tree_from_frequency(freq_dict)
                    self.codes = generate_codes(self.root_node)

                    # Compress
                    compress(text, self.codes, output_file)
                    compressed_size = os.path.getsize(output_file)
                    
                    # Calculate statistics
                    compression_ratio = compressed_size / original_size
                    space_saving = (1 - compression_ratio) * 100

                    # Update UI
                    self.root.after(0, self._update_ui_after_compress,
                                    freq_dict, original_size, compressed_size,
                                    compression_ratio, space_saving, text)
                
                else:
                    # For large files, use streaming
                    with open(input_filename, 'r', encoding='utf-8') as file:
                        sample_text = file.read(1024 * 1024)  # Sample 1MB for frequency analysis
                        file.seek(0)  # Reset file pointer
                    
                    # Build Huffman tree from sample
                    freq_dict = build_frequency(sample_text)
                    self.root_node = build_huffman_tree_from_frequency(freq_dict)
                    self.codes = generate_codes(self.root_node)

                    # Stream compress
                    compress_large_file(input_filename, self.codes, output_file)
                    compressed_size = os.path.getsize(output_file)
                    
                    # Calculate statistics
                    compression_ratio = compressed_size / original_size
                    space_saving = (1 - compression_ratio) * 100

                    # Update UI with sample data
                    self.root.after(0, self._update_ui_after_compress,
                                    freq_dict, original_size, compressed_size,
                                    compression_ratio, space_saving, sample_text)

            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Compression failed: {str(e)}"))
            finally:
                self.root.after(0, self._compression_finished)

        thread = threading.Thread(target=_compress_thread)
        thread.daemon = True
        thread.start()

    def _update_ui_after_compress(self, freq_dict, original_size, compressed_size, 
                                 compression_ratio, space_saving, text):
        
        self.original_size_var.set(f"Original Size: {original_size} bytes")
        self.compressed_size_var.set(f"Compressed Size: {compressed_size} bytes")
        self.compression_ratio_var.set(f"Compression Ratio: {compression_ratio:.2%}")
        self.space_saving_var.set(f"Space Saving: {space_saving:.1f}%")
        
        self.freq_text.delete(1.0, tk.END)
        for char, freq in sorted(freq_dict.items(), key=lambda x: x[1], reverse=True):
            char_display = repr(char)[1:-1] if char in ['\n', '\t', ' '] else char
            self.freq_text.insert(tk.END, f"'{char_display}': {freq}\n")
        
        self.codes_text.delete(1.0, tk.END)
        for char, code in sorted(self.codes.items(), key=lambda x: len(x[1])):
            char_display = repr(char)[1:-1] if char in ['\n', '\t', ' '] else char
            self.codes_text.insert(tk.END, f"'{char_display}': {code}\n")
        
        encoded_text = "".join(self.codes[ch] for ch in text[:100])  # Sample encoding
        self.decompressed_preview.delete(1.0, tk.END)
        self.decompressed_preview.insert(tk.END, f"Sample Encoded (first 500 bits):\n{encoded_text[:500]}...")
        
        messagebox.showinfo("Success", 
                          f"File compressed successfully!\n"
                          f"Saved as '{self.compressed_filename}'\n"
                          f"Space saved: {space_saving:.1f}%")

    def decompress_file(self):
        if not hasattr(self, 'compressed_filename') or not os.path.exists(self.compressed_filename):
            messagebox.showwarning("Warning", "No compressed file found! Please compress a file first.")
            return
        
        if self.root_node is None:
            messagebox.showwarning("Warning", "Huffman tree not available. Please compress a file first.")
            return
        
        try:
            # Use the corrected decompression function
            decoded_text = decompress_binary_file(self.compressed_filename, self.root_node)
            
            # Save decompressed file
            decompressed_filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Save decompressed file as"
            )
            
            if decompressed_filename:
                with open(decompressed_filename, "w", encoding="utf-8") as f:
                    f.write(decoded_text)
                
                self.decompressed_preview.delete(1.0, tk.END)
                self.decompressed_preview.insert(tk.END, decoded_text[:1000] + 
                                            ("..." if len(decoded_text) > 1000 else ""))
                
                messagebox.showinfo("Success", f"File decompressed successfully!\nSaved as '{decompressed_filename}'")
            
        except Exception as e:
            messagebox.showerror("Error", f"Decompression failed: {str(e)}")

    def _compression_finished(self):
        self.progress.stop()
        self.compress_btn.config(state='normal')

    def clear_all(self):
        self.file_path.set("")
        self.file_type_var.set("File Type: Not selected")
        self.original_size_var.set("Original Size: -")
        self.compressed_size_var.set("Compressed Size: -")
        self.compression_ratio_var.set("Compression Ratio: -")
        self.space_saving_var.set("Space Saving: -")
        self.freq_text.delete(1.0, tk.END)
        self.codes_text.delete(1.0, tk.END)
        self.original_preview.delete(1.0, tk.END)
        self.decompressed_preview.delete(1.0, tk.END)
        self.codes = {}
        self.root_node = None

# def main():
#     root = tk.Tk()
#     app = HuffmanGUI(root)
#     root.mainloop()

# if __name__ == "__main__":
#     main()