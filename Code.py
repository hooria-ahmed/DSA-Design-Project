from collections import Counter

with open("input.txt", "r") as file:
    text = file.read()

def build_frequency(text):
    return Counter(text)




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
        # While the node is not the root and is smaller than its parent
        while i > 0 and self.heap[i] < self.heap[self._parent(i)]:
            # Swap the node with its parent
            self._swap(i, self._parent(i))
            # Move up to the parent's index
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

    # Add element to heap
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

def make_heap(frequency_dict):
    my_heap = MinHeap()
    for char, freq in frequency_dict.items():
        node = Node(char, freq)
        my_heap.push(node)
    return my_heap


# HUFFMAN TREE
def generate_codes(node, current_code="", codes={}):
    if node is None:
        return

    if node.char is not None:
        codes[node.char] = current_code
        return

    generate_codes(node.left, current_code + "0", codes)
    generate_codes(node.right, current_code + "1", codes)

    return codes


def compress(text, codes):
    encoded_text = "".join(codes[ch] for ch in text)
    with open("compressed.bin", "wb") as f:
        f.write(int(encoded_text, 2).to_bytes((len(encoded_text) + 7) // 8, byteorder="big"))


def decode_text(encoded_text, root):
    decoded_text = ""
    current = root

    for bit in encoded_text:
        # Move left for '0' and right for '1'
        if bit == '0':
            current = current.left
        else:
            current = current.right

        # If it's a leaf node → found a character
        if current.left is None and current.right is None:
            decoded_text += current.char
            current = root  # go back to top for next character
    print("Compression Ratio:", len(encoded_text) / (len(text) * 8))

    return decoded_text


if __name__ == "__main__":
    # Step 1: Build frequency dictionary
    freq_dict = build_frequency(text)
    print("Character Frequencies:")
    for char, freq in freq_dict.items():
        print(f"'{char}': {freq}")
    print()

    # Step 2: Build heap
    heap = make_heap(freq_dict)

    # Step 3: Build Huffman Tree
    while heap.get_size() > 1:
        node1 = heap.pop()
        node2 = heap.pop()

        merged = Node(None, node1.freq + node2.freq)
        merged.left = node1
        merged.right = node2

        heap.push(merged)

    # Root of Huffman Tree
    root = heap.pop()

    # Step 4: Generate Huffman codes
    codes = generate_codes(root)
    print("Huffman Codes:")
    for char, code in codes.items():
        print(f"'{char}': {code}")
    print()

    # Step 5: Compress and save file
    compress(text, codes)
    print("File compressed successfully into 'compressed.bin'.")

    # Step 6: Decode back (for testing)
    encoded_text = "".join(codes[ch] for ch in text)
    decoded_text = decode_text(encoded_text, root)

    print("\nDecoded Text:")
    print(decoded_text)

# freq_dict = build_frequency(text)
# heap = make_heap(freq_dict)

# print("Heap contents:")
# for node in heap.heap:
#     print(node)
