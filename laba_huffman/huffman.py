import sys
from collections import Counter


def read_file(path):
    
    with open(path, "rb") as file:
        return file.read()


def count_frequencies(data):
    
    return Counter(data)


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


def print_frequencies(frequencies):
    
    print(f"{'Байт':>6} {'Символ':>7} {'Частота':>8}")

    by_count = sorted(frequencies.items(), key=lambda item: item[1], reverse=True)
    for byte, count in by_count:
        print(f"{byte:>6} {describe_byte(byte):>7} {count:>8}")

    print()
    print(f"Всего байтов в файле: {sum(frequencies.values())}")
    print(f"Разных байтов: {len(frequencies)}")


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
    print_frequencies(frequencies)


if __name__ == "__main__":
    main()