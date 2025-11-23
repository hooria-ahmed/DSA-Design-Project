# main.py
from huffman_gui import HuffmanGUI
import tkinter as tk

def main():
    """Main function to start the Huffman File Compressor application"""
    root = tk.Tk()
    app = HuffmanGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()