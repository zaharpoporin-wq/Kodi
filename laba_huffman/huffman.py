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


def describe_byte(byte):
    special = {
        ord(" "): "' '",
        ord("\n"): "\\n",
        ord("\r"): "\\r",
        ord("\t"): "\\t",
    }
    if byte in special:
        return special[byte]
    if 33 <= byte <= 126:
        return chr(byte)
    return "-"


def print_code_table(frequencies, codes):
    print(f"{'Байт':>6} {'Символ':>7} {'Частота':>8}  Код")

    by_count = sorted(frequencies.items(), key=lambda item: item[1], reverse=True)
    for byte, count in by_count:
        print(f"{byte:>6} {describe_byte(byte):>7} {count:>8}  {codes[byte]}")

    total_bytes = sum(frequencies.values())
    total_bits = sum(frequencies[byte] * len(codes[byte]) for byte in frequencies)

    print()
    print(f"Всего байтов в файле: {total_bytes}")
    print(f"Разных байтов: {len(frequencies)}")
    if total_bytes > 0:
        print(f"Средняя длина кода: {total_bits / total_bytes:.3f} бит на байт (было 8)")
        print(f"Размер после кодирования: {(total_bits + 7) // 8} байт "
              f"(без таблицы частот, было {total_bytes})")


def main():
    if len(sys.argv) != 2:
        print("Использование: python huffman.py <файл>")
        sys.exit(1)

    path = sys.argv[1]
    try:
        data = read_file(path)
    except OSError:
        print(f"Ошибка: не удалось открыть файл {path}")
        sys.exit(1)

    frequencies = count_frequencies(data)
    root = build_tree(frequencies)
    codes = build_codes(root)
    print_code_table(frequencies, codes)


if __name__ == "__main__":
    main()