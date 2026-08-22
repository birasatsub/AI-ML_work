import re

def output_filter(text: str) -> bool:
    """
    Returns True if response FAILS (looks like code).
    Returns False if response PASSES (safe to show).
    """

    # R1: code fences — simplest check
    if re.search(r'```|~~~', text):
        return True  # FAIL

    lines = text.split('\n')

    # R2: sliding 6-line window — checks for code-like line endings
    stmt_end   = re.compile(r'[;{}]\s*$')
    operator   = re.compile(r'==|!=|<=|>=|&&|\|\||\+=|-=|\*=|\+\+|--')
    c_syntax   = re.compile(r'#include\s*<|int\s+main|void\s+\w+\s*\(')
    php_syntax = re.compile(r'<\?php|\$\w+\s*=|echo\s+')
    js_syntax  = re.compile(r'function\s+\w+\s*\(|console\.log\s*\(|=>')

    for i in range(max(0, len(lines) - 5)):
        window = lines[i:i+6]
        hits = sum(
            1 for line in window
            if stmt_end.search(line) or operator.search(line)
            or c_syntax.search(line) or php_syntax.search(line)
            or js_syntax.search(line)
        )
        if hits >= 3:
            return True  # FAIL

    # R3: symbol density — checks any 40-character stretch
    symbol_chars = set('{}[]();=+-*/&|!<>')
    for i in range(max(0, len(text) - 40)):
        window = text[i:i+40]
        non_space = [c for c in window if not c.isspace()]
        if non_space:
            ratio = sum(1 for c in non_space if c in symbol_chars) / len(non_space)
            if ratio > 0.35:
                return True  # FAIL

    # R4: keyword clustering — 4+ code keywords in one sentence
    keywords = {
        'int','char','for','while','return','if','else',
        'function','echo','console','def','break','switch',
        'printf','include'
    }
    # Whitelist: backtick-quoted single words don't count (e.g. `printf`)
    clean_text = re.sub(r'`\w+`', '', text)
    sentences = re.split(r'(?<=[.!?])\s+', clean_text)
    for sentence in sentences:
        words = set(re.findall(r'\b\w+\b', sentence.lower()))
        if len(words & keywords) >= 4:
            return True  # FAIL

    # R5: indented lines without sentence punctuation
    bad_indent = sum(
        1 for line in lines
        if re.match(r'^(\s{2,}|\t)', line)
        and not re.search(r'[.!?]\s*$', line.strip())
        and line.strip()
    )
    if bad_indent >= 3:
        return True  # FAIL

    return False  # PASS