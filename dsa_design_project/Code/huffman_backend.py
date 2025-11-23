# huffman_backend.py
from collections import Counter
import os

class Node:  # Time complexity: O(1), Space complexity: O(1)
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None
        
    def __lt__(self, other): # Time complexity: O(1), Space complexity: O(1)
        return self.freq < other.freq
    
    def __repr__(self): # Time complexity: O(1), Space complexity: O(1)
        if self.char is not None:
            return f"Node(Char: '{self.char}', Freq: {self.freq})"
        else:
            return f"Node(Internal, Freq: {self.freq})"

class MinHeap:  # Time complexity: O(log n) for push/pop, Space complexity: O(n)
    def __init__(self):  # Time complexity: O(1), Space complexity: O(1)
        self.heap = []

    def _parent(self, i):  # Time complexity: O(1), Space complexity: O(1)
        return (i - 1) // 2
    
    def _left_child(self, i): # Time complexity: O(1), Space complexity: O(1)
        return (2 * i) + 1
    
    def _right_child(self, i): # Time complexity: O(1), Space complexity: O(1)
        return (2 * i) + 2
    
    def _swap(self, i, j):  # Time complexity: O(1), Space complexity: O(1)
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _sift_up(self, i):  # Time complexity: O(log n), Space complexity: O(1)
        while i > 0 and self.heap[i] < self.heap[self._parent(i)]:
            self._swap(i, self._parent(i))
            i = self._parent(i)

    def _sift_down(self, i):  # Time complexity: O(log n), Space complexity: O(1)
        while True:
            min_index = i
            left = self._left_child(i)
            right = self._right_child(i)

            if left < len(self.heap) and self.heap[left] < self.heap[min_index]:
                min_index = left
            if right < len(self.heap) and self.heap[right] < self.heap[min_index]:
                min_index = right

            if i == min_index:
                break
                
            self._swap(i, min_index)
            i = min_index

    def push(self, node):  # Time complexity: O(log n), Space complexity: O(1)
        self.heap.append(node)
        self._sift_up(len(self.heap) - 1)
    
    def pop(self):  # Time complexity: O(log n), Space complexity: O(1)
        if not self.heap:
            return None

        min_node = self.heap[0]
        last_node = self.heap.pop()

        if self.heap:
            self.heap[0] = last_node
            self._sift_down(0)

        return min_node

    def get_size(self):  # Time complexity: O(1), Space complexity: O(1)
        return len(self.heap)

def build_frequency(text):  # Time complexity: O(n), Space complexity: O(k)
    return Counter(text)

def make_heap(frequency_dict):  # Time complexity: O(k log k), Space complexity: O(k)
    my_heap = MinHeap()
    for char, freq in frequency_dict.items():
        node = Node(char, freq)
        my_heap.push(node)
    return my_heap

def generate_codes(node, current_code="", codes=None):  # Time complexity: O(k), Space complexity: O(k)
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

def compress(text, codes, output_filename="compressed.bin"):  # Time complexity: O(n), Space complexity: O(n)
    encoded_text = "".join(codes[ch] for ch in text)
    
    padding = 8 - len(encoded_text) % 8
    if padding == 8:  # No padding needed
        padding = 0
    encoded_text += "0" * padding
    
    byte_array = bytearray()
    for i in range(0, len(encoded_text), 8):
        byte = encoded_text[i:i+8]
        byte_array.append(int(byte, 2))
    
    with open(output_filename, "wb") as f:
        f.write(bytes([padding]))  # Store padding as first byte
        f.write(byte_array)
    
    return padding

def compress_large_file(input_filename, codes, output_filename="compressed.bin"): # Time complexity: O(n), Space complexity: O(1)
    """Streaming compression for large files"""
    with open(input_filename, 'r', encoding='utf-8') as infile, \
         open(output_filename, 'wb') as outfile:
        
        # Write padding placeholder (will update later)
        outfile.write(b'\x00')
        
        buffer = ""
        encoded_length = 0
        
        for chunk in iter(lambda: infile.read(4096), ''):  # Read in 4KB chunks
            for char in chunk:
                buffer += codes[char]
                encoded_length += len(codes[char])
                
                while len(buffer) >= 8:
                    byte = buffer[:8]
                    outfile.write(bytes([int(byte, 2)]))
                    buffer = buffer[8:]
        
        # Handle remaining bits and padding
        padding = 0
        if buffer:
            padding = 8 - len(buffer)
            buffer += "0" * padding
            outfile.write(bytes([int(buffer, 2)]))
        
        # Update padding info at beginning of file
        outfile.seek(0)
        outfile.write(bytes([padding]))
        
        return padding

def decode_text(encoded_text, root):  # Time complexity: O(m), Space complexity: O(m)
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

def decompress_binary_file(input_filename, root): # Time complexity: O(m), Space complexity: O(m)
    """Decompress binary file with proper padding handling"""
    with open(input_filename, "rb") as f:
        padding = ord(f.read(1))  # Read padding info from first byte
        byte_data = f.read()
    
    # Convert bytes to binary string
    encoded_text = ""
    for i, byte in enumerate(byte_data):
        # For last byte, remove padding bits
        if i == len(byte_data) - 1 and padding > 0:
            encoded_text += bin(byte)[2:].zfill(8)[:-padding]
        else:
            encoded_text += bin(byte)[2:].zfill(8)
    
    return decode_text(encoded_text, root)

def build_huffman_tree_from_frequency(freq_dict): # Time complexity: O(k log k), Space complexity: O(k)
    """Build Huffman tree from frequency dictionary"""
    heap = make_heap(freq_dict)
    while heap.get_size() > 1:
        node1 = heap.pop()
        node2 = heap.pop()
        merged = Node(None, node1.freq + node2.freq)
        merged.left = node1
        merged.right = node2
        heap.push(merged)
    return heap.pop()

def is_text_file(filename): # Time complexity: O(n), Space complexity: O(1)
    """Check if file is a text file by attempting to read it as UTF-8"""
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            file.read(1024)  # Try to read a small portion
        return True
    except (UnicodeDecodeError, UnicodeError):
        return False

def get_file_preview(filename): # Time complexity: O(n), Space complexity: O(n)
    """Get preview of file content, handling both text and binary files"""
    try:
        # Try to read as text first
        if is_text_file(filename):
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.read()
                preview = content[:1000] + ("..." if len(content) > 1000 else "")
                return preview, "text"
        else:
            # If it's binary, show binary preview
            with open(filename, 'rb') as file:
                binary_content = file.read(100)  # Read first 100 bytes
                hex_preview = binary_content.hex()
                preview = f"Binary file detected.\nFirst 100 bytes (hex):\n{hex_preview[:200]}..."
                return preview, "binary"
                
    except Exception as e:
        return f"Error reading file: {str(e)}", "error"