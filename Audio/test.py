import re

def extract_section(content, filename):
    # Match the section that starts with Parsing program: "<filename>"
    pattern = rf'-+[\s\S]*?Parsing program: "{re.escape(filename)}"[\s\S]*?Parse Successful\.\s*-+'
    match = re.search(pattern, content)
    return match.group(0) if match else None

def extract_symbols_and_table(section):
    symbols = re.findall(r'Symbol: "(.*?)"', section)
    symbol_table_match = re.search(r'Symbol Table is:\s*\((.*?)\)', section)
    if symbol_table_match:
        symbol_table = re.findall(r'"(.*?)"', symbol_table_match.group(1))
    else:
        symbol_table = []
    return set(symbols), set(symbol_table)

def compare_file_sections(file1, file2, test_filename):
    with open(file1, 'r') as f1, open(file2, 'r') as f2:
        content1 = f1.read()
        content2 = f2.read()

    section1 = extract_section(content1, test_filename)
    section2 = extract_section(content2, test_filename)

    if not section1 or not section2:
        print(f"Error: Could not find section for {test_filename} in both files.")
        return

    symbols1, table1 = extract_symbols_and_table(section1)
    symbols2, table2 = extract_symbols_and_table(section2)

    symbols_diff = symbols1.symmetric_difference(symbols2)
    table_diff = table1.symmetric_difference(table2)

    print(f"\n=== Comparing: {test_filename} ===")

    print("\n--- Symbol Comparison ---")
    if not symbols_diff:
        print("✔ Symbols match (order-independent).")
    else:
        print("✘ Differences in symbols:")
        print("  ", symbols_diff)

    print("\n--- Symbol Table Comparison ---")
    if not table_diff:
        print("✔ Symbol tables match.")
    else:
        print("✘ Differences in symbol tables:")
        print("  ", table_diff)

# Example usage:
compare_file_sections('parser_output1.txt', 'expected_output1.txt', 'testfiles/testi.pas')
