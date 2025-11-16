import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
from collections import Counter
import threading

class HuffmanGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("File Compressor")
        self.root.geometry("900x700")
        self.root.configure(bg='#2c3e50')
        
        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()
        
        self.setup_ui()
        self.codes = {}
        self.root_node = None
        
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
                               text="File Compressor", 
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
        ttk.Label(preview_grid, text="Decompressed Text:", style='Subtitle.TLabel').grid(row=0, column=1, sticky='w')
        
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
            self.file_path.set(filename)
            self.load_file_preview(filename)

    def load_file_preview(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.read()
                self.original_preview.delete(1.0, tk.END)
                self.original_preview.insert(1.0, content[:1000] + ("..." if len(content) > 1000 else ""))
        except Exception as e:
            messagebox.showerror("Error", f"Could not read file: {str(e)}")

    def compress_file(self):
        if not self.file_path.get():
            messagebox.showwarning("Warning", "Please select a file first!")
            return
        
        self.progress.start()
        self.compress_btn.config(state='disabled')
        
        # Run compression in separate thread
        thread = threading.Thread(target=self._compress_thread)
        thread.daemon = True
        thread.start()

    def _compress_thread(self):
        try:
            with open(self.file_path.get(), 'r', encoding='utf-8') as file:
                text = file.read()
            
            # Build frequency dictionary
            freq_dict = build_frequency(text)
            
            # Build heap and Huffman tree
            heap = make_heap(freq_dict)
            while heap.get_size() > 1:
                node1 = heap.pop()
                node2 = heap.pop()
                merged = Node(None, node1.freq + node2.freq)
                merged.left = node1
                merged.right = node2
                heap.push(merged)
            
            self.root_node = heap.pop()
            self.codes = generate_codes(self.root_node)
            
            # Compress file
            original_size = len(text)
            compress(text, self.codes, "compressed.bin")
            compressed_size = os.path.getsize("compressed.bin")
            
            # Calculate statistics
            compression_ratio = compressed_size / original_size
            space_saving = (1 - compression_ratio) * 100
            
            # Update UI in main thread
            self.root.after(0, self._update_ui_after_compress, 
                          freq_dict, original_size, compressed_size, 
                          compression_ratio, space_saving, text)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Compression failed: {str(e)}"))
        finally:
            self.root.after(0, self._compression_finished)

    def _update_ui_after_compress(self, freq_dict, original_size, compressed_size, 
                                 compression_ratio, space_saving, text):
        # Update statistics
        self.original_size_var.set(f"Original Size: {original_size} bytes")
        self.compressed_size_var.set(f"Compressed Size: {compressed_size} bytes")
        self.compression_ratio_var.set(f"Compression Ratio: {compression_ratio:.2%}")
        self.space_saving_var.set(f"Space Saving: {space_saving:.1f}%")
        
        # Update frequency display
        self.freq_text.delete(1.0, tk.END)
        for char, freq in sorted(freq_dict.items(), key=lambda x: x[1], reverse=True):
            char_display = repr(char)[1:-1] if char in ['\n', '\t', ' '] else char
            self.freq_text.insert(tk.END, f"'{char_display}': {freq}\n")
        
        # Update codes display
        self.codes_text.delete(1.0, tk.END)
        for char, code in sorted(self.codes.items(), key=lambda x: len(x[1])):
            char_display = repr(char)[1:-1] if char in ['\n', '\t', ' '] else char
            self.codes_text.insert(tk.END, f"'{char_display}': {code}\n")
        
        # Show encoded text preview
        encoded_text = "".join(self.codes[ch] for ch in text)
        self.decompressed_preview.delete(1.0, tk.END)
        self.decompressed_preview.insert(tk.END, f"Encoded (first 500 bits):\n{encoded_text[:500]}...")
        
        messagebox.showinfo("Success", 
                          f"File compressed successfully!\n"
                          f"Saved as 'compressed.bin'\n"
                          f"Space saved: {space_saving:.1f}%")

    def decompress_file(self):
        if not os.path.exists("compressed.bin"):
            messagebox.showwarning("Warning", "No compressed file found! Please compress a file first.")
            return
        
        try:
            # Read compressed file and convert to bit string
            with open("compressed.bin", "rb") as f:
                byte_data = f.read()
                encoded_text = bin(int.from_bytes(byte_data, byteorder="big"))[2:]
            
            # Add leading zeros that were removed during conversion
            with open("compressed.bin", "rb") as f:
                first_byte = f.read(1)
                if first_byte:
                    first_byte_bin = bin(first_byte[0])[2:].zfill(8)
                    encoded_text = first_byte_bin + encoded_text[8:]
            
            # Decode text
            decoded_text = decode_text(encoded_text, self.root_node)
            
            # Save decompressed file
            with open("decompressed.txt", "w", encoding="utf-8") as f:
                f.write(decoded_text)
            
            # Update preview
            self.decompressed_preview.delete(1.0, tk.END)
            self.decompressed_preview.insert(tk.END, decoded_text[:1000] + 
                                           ("..." if len(decoded_text) > 1000 else ""))
            
            messagebox.showinfo("Success", "File decompressed successfully!\nSaved as 'decompressed.txt'")
            
        except Exception as e:
            messagebox.showerror("Error", f"Decompression failed: {str(e)}")

    def _compression_finished(self):
        self.progress.stop()
        self.compress_btn.config(state='normal')

    def clear_all(self):
        self.file_path.set("")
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


class Node:
    def __init__(self, char, freq): # Time Complexity o(1)
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None
        
    def __lt__(self, other): # Time Complexity o(1)
        return self.freq < other.freq
    
    def __repr__(self): # Time Complexity o(1)
        return f"Node(Char: '{self.char}', Freq: {self.freq})"

class MinHeap:
    def __init__(self): # Time Complexity o(1)
        self.heap = []

    def _parent(self, i): # Time Complexity o(1)
        return (i - 1) // 2
    
    def _left_child(self, i): # Time Complexity o(1)
        return (2 * i) + 1
    
    def _right_child(self, i): # Time Complexity o(1)
        return (2 * i) + 2
    
    def _swap(self, i, j): # Time Complexity o(1)
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _sift_up(self, i): 
        # Fixs heap after insertion
        while i > 0 and self.heap[i] < self.heap[self._parent(i)]:
            self._swap(i, self._parent(i))
            i = self._parent(i)

    def _sift_down(self, i):
        # Fixs heap after removal of root
        min_index = i
        left = self._left_child(i)
        right = self._right_child(i)

        if left < len(self.heap) and self.heap[left] < self.heap[min_index]:
            min_index = left
        if right < len(self.heap) and self.heap[right] < self.heap[min_index]:
            min_index = right

        if i != min_index:
            self._swap(i, min_index)
            self._sift_down(min_index)

    def push(self, node):
        self.heap.append(node)
        self._sift_up(len(self.heap) - 1)
    
    def pop(self):
        if not self.heap:
            return None

        min_node = self.heap[0]
        last_node = self.heap.pop()

        if self.heap:
            self.heap[0] = last_node
            self._sift_down(0)

        return min_node

    def get_size(self):
        return len(self.heap)

def build_frequency(text):
    return Counter(text)

def make_heap(frequency_dict):
    my_heap = MinHeap()
    for char, freq in frequency_dict.items():
        node = Node(char, freq)
        my_heap.push(node)
    return my_heap

def generate_codes(node, current_code="", codes=None):
    if codes is None:
        codes = {}
    
    if node is None:
        return codes

    if node.char is not None:
        codes[node.char] = current_code
        return codes

    generate_codes(node.left, current_code + "0", codes)
    generate_codes(node.right, current_code + "1", codes)

    return codes

def compress(text, codes, output_filename="compressed.bin"):
    encoded_text = "".join(codes[ch] for ch in text)
    
    # Add padding to make length multiple of 8
    padding = 8 - len(encoded_text) % 8
    encoded_text += "0" * padding
    
    # Convert to bytes
    byte_array = bytearray()
    for i in range(0, len(encoded_text), 8):
        byte = encoded_text[i:i+8]
        byte_array.append(int(byte, 2))
    
    # Save to file
    with open(output_filename, "wb") as f:
        f.write(byte_array)
    
    return padding

def decode_text(encoded_text, root):
    if root is None:
        return ""
        
    decoded_text = ""
    current = root

    for bit in encoded_text:
        if bit == '0':
            current = current.left
        else:
            current = current.right

        if current.left is None and current.right is None:
            decoded_text += current.char
            current = root
    
    return decoded_text

if __name__ == "__main__":
    root = tk.Tk()
    app = HuffmanGUI(root)
    root.mainloop()