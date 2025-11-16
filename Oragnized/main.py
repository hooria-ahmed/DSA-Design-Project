# main.py
import tkinter as tk
from huffman_gui import HuffmanGUI

if __name__ == "__main__":
    root = tk.Tk()
    app = HuffmanGUI(root)  #Time O(n log k), space O(n)
    root.mainloop()
