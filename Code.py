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