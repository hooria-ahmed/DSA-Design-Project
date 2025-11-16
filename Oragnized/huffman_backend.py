# huffman_backend.py
from collections import Counter

class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None
        
    def __lt__(self, other):
        return self.freq < other.freq
    
    def __repr__(self):
        return f"Node(Char: '{self.char}', Freq: {self.freq})"

class MinHeap:
    def __init__(self):
        self.heap = []

    def _parent(self, i):
        return (i - 1) // 2
    
    def _left_child(self, i):
        return (2 * i) + 1
    
    def _right_child(self, i):
        return (2 * i) + 2
    
    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _sift_up(self, i):
        while i > 0 and self.heap[i] < self.heap[self._parent(i)]:
            self._swap(i, self._parent(i))
            i = self._parent(i)

    def _sift_down(self, i):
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
    
    padding = 8 - len(encoded_text) % 8
    encoded_text += "0" * padding
    
    byte_array = bytearray()
    for i in range(0, len(encoded_text), 8):
        byte = encoded_text[i:i+8]
        byte_array.append(int(byte, 2))
    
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


