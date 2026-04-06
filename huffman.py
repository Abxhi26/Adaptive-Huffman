import heapq
import os
from collections import Counter, namedtuple

# Node structure for Huffman Tree
class Node(namedtuple("Node", ["char", "freq", "left", "right"])):
    def __lt__(self, other):
        return self.freq < other.freq

# Build Huffman Tree
def build_huffman_tree(data):
    freq = Counter(data)
    heap = [Node(ch, freq[ch], None, None) for ch in freq]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        parent = Node(None, left.freq + right.freq, left, right)
        heapq.heappush(heap, parent)

    return heap[0]

# Generate Huffman Codes
def generate_codes(node, prefix="", codebook={}):
    if node is None:
        return
    if node.char is not None:
        codebook[node.char] = prefix
        return
    generate_codes(node.left, prefix + "0", codebook)
    generate_codes(node.right, prefix + "1", codebook)
    return codebook

# Encode data using Huffman codes
def huffman_encode(data, codebook):
    return ''.join(codebook[ch] for ch in data)

# Pad binary string to make it byte-aligned
def pad_encoded_data(encoded_data):
    extra_bits = 8 - len(encoded_data) % 8
    for i in range(extra_bits):
        encoded_data += "0"
    padded_info = "{0:08b}".format(extra_bits)
    return padded_info + encoded_data

# Convert bit string to bytes
def get_byte_array(padded_encoded_data):
    b = bytearray()
    for i in range(0, len(padded_encoded_data), 8):
        byte = padded_encoded_data[i:i+8]
        b.append(int(byte, 2))
    return b

# Save compressed file
def compress(input_path):
    with open(input_path, 'r', encoding='utf-8', errors='ignore') as file:
        data = file.read()

    if not data:
        print("Empty file.")
        return

    # Build tree & encode
    root = build_huffman_tree(data)
    codebook = generate_codes(root)
    encoded_data = huffman_encode(data, codebook)
    padded_data = pad_encoded_data(encoded_data)
    b = get_byte_array(padded_data)

    compressed_path = input_path + ".huff"
    with open(compressed_path, 'wb') as out:
        out.write(bytes(b))

    # Save codebook for decompression
    codebook_path = input_path + ".codebook"
    with open(codebook_path, 'w', encoding='utf-8') as cb:
        for ch, code in codebook.items():
            cb.write(f"{ord(ch)}:{code}\n")

    # Show sizes
    orig_size = os.path.getsize(input_path)
    comp_size = os.path.getsize(compressed_path)
    ratio = comp_size / orig_size

    print(f"Original file: {input_path}")
    print(f"Size: {orig_size:,} bytes")
    print(f"Compressed file: {compressed_path}")
    print(f"Size: {comp_size:,} bytes")
    print(f"Compression ratio: {ratio:.2f}")

    if ratio < 1:
        print(f"Compression saved: {(1 - ratio) * 100:.2f}% space")
    else:
        print("Compression increased file size slightly.")

# Decode Huffman data
def decompress(compressed_path, codebook_path):
    # Load codebook
    with open(codebook_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    codebook = {line.split(':')[1].strip(): chr(int(line.split(':')[0])) for line in lines}

    # Read compressed binary data
    with open(compressed_path, 'rb') as f:
        bit_string = ""
        byte = f.read(1)
        while byte:
            byte = ord(byte)
            bits = bin(byte)[2:].rjust(8, '0')
            bit_string += bits
            byte = f.read(1)

    # Remove padding
    extra_bits = int(bit_string[:8], 2)
    bit_string = bit_string[8:]
    encoded_data = bit_string[:-extra_bits]

    # Decode data
    decoded_text = ""
    current_code = ""
    for bit in encoded_data:
        current_code += bit
        if current_code in codebook:
            character = codebook[current_code]
            decoded_text += character
            current_code = ""

    output_path = compressed_path.replace(".huff", "_decompressed.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(decoded_text)

    print(f"Decompressed file saved as: {output_path}")

# ---------- MAIN ----------
if __name__ == "__main__":
    print("==== HUFFMAN FILE COMPRESSION TOOL ====")
    print("1. Compress a text file")
    print("2. Decompress a file")
    choice = input("Enter your choice (1/2): ").strip()

    if choice == "1":
        path = input("Enter path to text file (.txt): ").strip()
        compress(path)
    elif choice == "2":
        path = input("Enter path to compressed file (.huff): ").strip()
        codebook = input("Enter path to codebook (.codebook): ").strip()
        decompress(path, codebook)
    else:
        print("Invalid choice.")

