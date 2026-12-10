import heapq
import sys
from collections import Counter


class Node:
    def __init__(self, frequency, byte=None, left=None, right=None):
        self.frequency = frequency
        self.byte = byte
        self.left = left
        self.right = right

    def is_leaf(self):
        return self.left is None and self.right is None


def read_file(path):
    with open(path, "rb") as file:
        return file.read()


def write_file(path, data):
    with open(path, "wb") as file:
        file.write(data)


def count_frequencies(data):
    return Counter(data)


def build_tree(frequencies):
    if not frequencies:
        return None

    heap = []
    order = 0
    for byte in sorted(frequencies):
        heap.append((frequencies[byte], order, Node(frequencies[byte], byte=byte)))
        order += 1
    heapq.heapify(heap)

    while len(heap) > 1:
        left_frequency, _, left = heapq.heappop(heap)
        right_frequency, _, right = heapq.heappop(heap)
        parent = Node(left_frequency + right_frequency, left=left, right=right)
        heapq.heappush(heap, (parent.frequency, order, parent))
        order += 1

    return heap[0][2]


def build_codes(root):
    if root is None:
        return {}

    if root.is_leaf():
        return {root.byte: "0"}

    codes = {}

    def walk(node, code):
        if node.is_leaf():
            codes[node.byte] = code
            return
        walk(node.left, code + "0")
        walk(node.right, code + "1")

    walk(root, "")
    return codes


def make_header(frequencies, original_size):
    header = bytearray()
    header += original_size.to_bytes(8, "big")
    header += len(frequencies).to_bytes(2, "big")
    for byte in sorted(frequencies):
        header += byte.to_bytes(1, "big")
        header += frequencies[byte].to_bytes(4, "big")
    return bytes(header)


def pack_bits(bits):
    padding = (8 - len(bits) % 8) % 8
    bits += "0" * padding

    result = bytearray()
    for i in range(0, len(bits), 8):
        result.append(int(bits[i:i + 8], 2))
    return bytes(result)


def encode(data):
    frequencies = count_frequencies(data)
    codes = build_codes(build_tree(frequencies))
    bits = "".join(codes[byte] for byte in data)
    return make_header(frequencies, len(data)) + pack_bits(bits)


def print_usage():
    print("Использование:")
    print("  python huffman.py encode <исходный файл> <сжатый файл>")


def main():
    if len(sys.argv) != 4 or sys.argv[1] != "encode":
        print_usage()
        sys.exit(1)

    input_path = sys.argv[2]
    output_path = sys.argv[3]

    try:
        data = read_file(input_path)
    except OSError:
        print(f"Ошибка: не удалось открыть файл {input_path}")
        sys.exit(1)

    encoded = encode(data)

    try:
        write_file(output_path, encoded)
    except OSError:
        print(f"Ошибка: не удалось записать файл {output_path}")
        sys.exit(1)

    print(f"Исходный размер: {len(data)} байт")
    print(f"Сжатый размер: {len(encoded)} байт")
    if len(data) > 0:
        print(f"Степень сжатия: {len(data) / len(encoded):.2f}")


if __name__ == "__main__":
    main()