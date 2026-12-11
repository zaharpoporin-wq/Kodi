import heapq
import sys
import time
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


def frequency_width(frequencies):
    largest = max(frequencies.values(), default=0)
    return max(1, (largest.bit_length() + 7) // 8)


def make_header(frequencies, original_size):
    width = frequency_width(frequencies)

    header = bytearray()
    header += original_size.to_bytes(8, "big")
    header += len(frequencies).to_bytes(2, "big")
    header += width.to_bytes(1, "big")
    for byte in sorted(frequencies):
        header += byte.to_bytes(1, "big")
        header += frequencies[byte].to_bytes(width, "big")
    return bytes(header)


def pack_bits(bits):
    padding = (8 - len(bits) % 8) % 8
    bits += "0" * padding

    result = bytearray()
    for i in range(0, len(bits), 8):
        result.append(int(bits[i:i + 8], 2))
    return bytes(result)


def read_header(encoded):
    if len(encoded) < 11:
        raise ValueError("файл слишком короткий")

    original_size = int.from_bytes(encoded[0:8], "big")
    symbol_count = int.from_bytes(encoded[8:10], "big")
    width = encoded[10]

    if symbol_count > 256 or width == 0:
        raise ValueError("неверный заголовок")

    position = 11
    frequencies = {}
    for _ in range(symbol_count):
        if position + 1 + width > len(encoded):
            raise ValueError("таблица частот обрывается")
        byte = encoded[position]
        frequency = int.from_bytes(encoded[position + 1:position + 1 + width], "big")
        frequencies[byte] = frequency
        position += 1 + width

    if sum(frequencies.values()) != original_size:
        raise ValueError("частоты не совпадают с размером файла")

    return original_size, frequencies, position


def encode(data):
    frequencies = count_frequencies(data)
    codes = build_codes(build_tree(frequencies))
    bits = "".join(codes[byte] for byte in data)
    return make_header(frequencies, len(data)) + pack_bits(bits)


def decode(encoded):
    original_size, frequencies, position = read_header(encoded)
    root = build_tree(frequencies)

    if original_size == 0:
        return b""

    if root.is_leaf():
        return bytes([root.byte]) * original_size

    result = bytearray()
    node = root
    for byte in encoded[position:]:
        for shift in range(7, -1, -1):
            bit = (byte >> shift) & 1
            node = node.right if bit else node.left
            if node.is_leaf():
                result.append(node.byte)
                if len(result) == original_size:
                    return bytes(result)
                node = root

    raise ValueError("данные обрываются раньше, чем должны")


def print_usage():
    print("Использование:")
    print("  python huffman.py encode <исходный файл> <сжатый файл>")
    print("  python huffman.py decode <сжатый файл> <восстановленный файл>")


def run_encode(input_path, output_path):
    try:
        data = read_file(input_path)
    except OSError:
        print(f"Ошибка: не удалось открыть файл {input_path}")
        sys.exit(1)

    start = time.perf_counter()
    encoded = encode(data)
    elapsed = time.perf_counter() - start

    try:
        write_file(output_path, encoded)
    except OSError:
        print(f"Ошибка: не удалось записать файл {output_path}")
        sys.exit(1)

    print(f"Исходный размер: {len(data)} байт")
    print(f"Сжатый размер: {len(encoded)} байт")
    if len(data) > 0:
        print(f"Степень сжатия: {len(data) / len(encoded):.2f}")
    print(f"Время кодирования: {elapsed:.3f} с")


def run_decode(input_path, output_path):
    try:
        encoded = read_file(input_path)
    except OSError:
        print(f"Ошибка: не удалось открыть файл {input_path}")
        sys.exit(1)

    start = time.perf_counter()
    try:
        data = decode(encoded)
    except ValueError as error:
        print(f"Ошибка: файл повреждён ({error})")
        sys.exit(1)
    elapsed = time.perf_counter() - start

    try:
        write_file(output_path, data)
    except OSError:
        print(f"Ошибка: не удалось записать файл {output_path}")
        sys.exit(1)

    print(f"Сжатый размер: {len(encoded)} байт")
    print(f"Восстановленный размер: {len(data)} байт")
    print(f"Время декодирования: {elapsed:.3f} с")


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("encode", "decode"):
        print_usage()
        sys.exit(1)

    mode = sys.argv[1]
    input_path = sys.argv[2]
    output_path = sys.argv[3]

    if mode == "encode":
        run_encode(input_path, output_path)
    else:
        run_decode(input_path, output_path)


if __name__ == "__main__":
    main()