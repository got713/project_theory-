
# ================================================================
#   CET313 – Theory of Computing | Spring 2026
#   Switch Statement Compiler
#   ----------------------------------------------------------------
#   Phase 1 : Lexical Analyzer  (Tokenizer)
#   Phase 2 : Syntax Analyzer   (RMD Parser + Parse Tree)
#   Phase 3 : Semantic Analyzer (Type / Duplicate / Break checks)
#   Bonus   : Assembly Code Generator (x86-style)
# ================================================================

import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# ----------------------------------------------------------------
#  SOURCE CODE INPUT
# ----------------------------------------------------------------
source_code = """\
switch (day) {
    case 6:
        printf("Today is Saturday");
        break;
    case 7:
        printf("Today is Sunday");
        break;
    default:
        printf("Looking forward to the Weekend");
}"""

DIVIDER  = "=" * 65
DIVIDER2 = "-" * 65

print(DIVIDER)
print("  CET313 – Theory of Computing  |  Switch Compiler")
print(DIVIDER)
print("\n  ► SOURCE CODE INPUT:\n")
for ln, line in enumerate(source_code.splitlines(), 1):
    print(f"  {ln:>2}│ {line}")
print()


# ================================================================
#  PHASE 1 — LEXICAL ANALYZER
# ================================================================
print(DIVIDER)
print("  PHASE 1 — LEXICAL ANALYZER (TOKENIZER)")
print(DIVIDER)

# ---------- Token category sets ----------
KEYWORDS   = {"switch", "case", "default", "break", "printf"}
SEPARATORS = set("(){}:;")
OPERATORS  = set("<>=+-*/!")

# ---------- Tokenizer ----------
lexeme_table = []   # list of (lexeme, token_type)
code = source_code
i = 0

while i < len(code):
    ch = code[i]

    # Whitespace
    if ch in " \t\n\r":
        i += 1
        continue

    # String literal  "..."
    if ch == '"':
        j = i + 1
        while j < len(code) and code[j] != '"':
            j += 1
        literal = code[i:j+1]
        lexeme_table.append((literal, "STRING_LITERAL"))
        i = j + 1
        continue

    # Keyword or Identifier
    if ch.isalpha() or ch == '_':
        j = i
        while j < len(code) and (code[j].isalnum() or code[j] == '_'):
            j += 1
        word = code[i:j]
        tok  = "KEYWORD" if word in KEYWORDS else "IDENTIFIER"
        lexeme_table.append((word, tok))
        i = j
        continue

    # Integer number
    if ch.isdigit():
        j = i
        while j < len(code) and code[j].isdigit():
            j += 1
        lexeme_table.append((code[i:j], "NUMBER"))
        i = j
        continue

    # Two-char operators
    if i + 1 < len(code) and code[i:i+2] in ("==", "!=", "<=", ">="):
        lexeme_table.append((code[i:i+2], "OPERATOR"))
        i += 2
        continue

    # Separator
    if ch in SEPARATORS:
        lexeme_table.append((ch, "SEPARATOR"))
        i += 1
        continue

    # Operator
    if ch in OPERATORS:
        lexeme_table.append((ch, "OPERATOR"))
        i += 1
        continue

    # Unknown
    lexeme_table.append((ch, "UNKNOWN"))
    i += 1

# ---------- Print Lexeme Table ----------
print(f"\n  {'No.':<5} {'Lexeme':<30} {'Token Type'}")
print("  " + DIVIDER2)
for idx, (lex, tok) in enumerate(lexeme_table, 1):
    print(f"  {idx:<5} {lex:<30} {tok}")
print()

# ---------- CFG ----------
print(DIVIDER)
print("  CONTEXT FREE GRAMMAR (CFG) — Switch Statement")
print(DIVIDER)
cfg_rules = [
    ("R1", "S",         "switch ( IDENTIFIER ) { CASE_LIST }"),
    ("R2", "CASE_LIST", "CASE CASE_LIST"),
    ("R3", "CASE_LIST", "DEFAULT"),
    ("R4", "CASE_LIST", "ε  (empty)"),
    ("R5", "CASE",      "case NUMBER : STMT_LIST break ;"),
    ("R6", "DEFAULT",   "default : STMT_LIST"),
    ("R7", "STMT_LIST", "STATEMENT ; STMT_LIST"),
    ("R8", "STMT_LIST", "ε  (empty)"),
    ("R9", "STATEMENT", "printf ( STRING_LITERAL )"),
]
print()
for rule_id, lhs, rhs in cfg_rules:
    print(f"  [{rule_id}]  {lhs:<15} →  {rhs}")
print()


# ================================================================
#  PHASE 2 — SYNTAX ANALYZER  (RMD Parser + Parse Tree)
# ================================================================
print(DIVIDER)
print("  PHASE 2 — SYNTAX ANALYZER (RIGHT-MOST DERIVATION PARSER)")
print(DIVIDER)

tokens = lexeme_table[:]   # work on a copy
pos    = 0
tree_lines = []
rmd_steps  = []
parse_error = None

# ---- Parser helpers ----
def cur():
    return tokens[pos] if pos < len(tokens) else ("EOF", "EOF")

def eat(val=None, typ=None):
    global pos
    tok = cur()
    if val and tok[0] != val:
        raise SyntaxError(f"Expected '{val}', got '{tok[0]}' (pos {pos})")
    if typ and tok[1] != typ:
        raise SyntaxError(f"Expected type '{typ}', got '{tok[1]}' (pos {pos})")
    pos += 1
    return tok

def node(label, depth):
    prefix = "    " * depth + "|── "
    tree_lines.append(prefix + label)

def rmd(step, sentential_form):
    rmd_steps.append((step, sentential_form))

# ---- Grammar productions ----
def parse_switch():
    node("SwitchStatement  [R1]", 0)
    rmd(1, "switch ( IDENTIFIER ) { CASE_LIST }")
    eat("switch");  node("● switch  (KEYWORD)",    1)
    eat("(");       node("● (  (SEPARATOR)",        1)
    id_tok = eat(typ="IDENTIFIER")
    node(f"● {id_tok[0]}  (IDENTIFIER)",            1)
    eat(")");       node("● )  (SEPARATOR)",        1)
    eat("{");       node("● {  (SEPARATOR)",        1)
    node("CASE_LIST", 1)
    parse_case_list(depth=2)
    eat("}");       node("● }  (SEPARATOR)",        1)

def parse_case_list(depth):
    while cur()[0] in ("case", "default"):
        if cur()[0] == "case":
            rmd(len(rmd_steps)+1, "CASE CASE_LIST  [R2]")
            parse_case(depth)
        else:
            rmd(len(rmd_steps)+1, "DEFAULT  [R3]")
            parse_default(depth)
    rmd(len(rmd_steps)+1, "ε  [R4]")

def parse_case(depth):
    node("CASE  [R5]", depth)
    eat("case");    node("● case  (KEYWORD)",       depth+1)
    num = eat(typ="NUMBER")
    node(f"● {num[0]}  (NUMBER)",                   depth+1)
    eat(":");       node("● :  (SEPARATOR)",        depth+1)
    node("STMT_LIST", depth+1)
    parse_stmt_list(depth+2)
    eat("break");   node("● break  (KEYWORD)",      depth+1)
    eat(";");       node("● ;  (SEPARATOR)",        depth+1)

def parse_default(depth):
    node("DEFAULT  [R6]", depth)
    eat("default"); node("● default  (KEYWORD)",    depth+1)
    eat(":");       node("● :  (SEPARATOR)",        depth+1)
    node("STMT_LIST", depth+1)
    parse_stmt_list(depth+2)

def parse_stmt_list(depth):
    if cur()[0] == "printf":
        rmd(len(rmd_steps)+1, "STATEMENT ; STMT_LIST  [R7]")
        node("STATEMENT  [R9]", depth)
        parse_statement(depth+1)
        eat(";");   node("● ;  (SEPARATOR)",        depth)
        node("STMT_LIST → ε  [R8]", depth)
    else:
        node("STMT_LIST → ε  [R8]", depth)

def parse_statement(depth):
    eat("printf");  node("● printf  (KEYWORD)",     depth)
    eat("(");       node("● (  (SEPARATOR)",        depth)
    s = eat(typ="STRING_LITERAL")
    node(f"● {s[0]}  (STRING_LITERAL)",             depth)
    eat(")");       node("● )  (SEPARATOR)",        depth)

try:
    parse_switch()
    parse_ok = True
except SyntaxError as e:
    parse_ok    = False
    parse_error = str(e)

# ---------- Print Parse Tree ----------
print("\n  ► PARSE TREE:\n")
for line in tree_lines:
    print(" ", line)
print()

# ---------- Print RMD Steps ----------
print("  ► RIGHT-MOST DERIVATION STEPS:\n")
print(f"  {'Step':<6} {'Sentential Form'}")
print("  " + DIVIDER2)
for step, form in rmd_steps:
    print(f"  {step:<6} {form}")
print()

if parse_ok:
    print("  ✔ Syntax Analysis PASSED — No structural errors.\n")
else:
    print(f"  ✘ SYNTAX ERROR: {parse_error}\n")


# ================================================================
#  PHASE 3 — SEMANTIC ANALYZER
# ================================================================
print(DIVIDER)
print("  PHASE 3 — SEMANTIC ANALYZER")
print(DIVIDER)

sem_errors   = []
sem_warnings = []
cases_info   = []
has_default  = False
seen_vals    = []
switch_var   = None

j = 0
while j < len(lexeme_table):
    lex, tok = lexeme_table[j]

    # Extract the switch variable
    if lex == "switch":
        if j + 2 < len(lexeme_table):
            switch_var = lexeme_table[j + 2][0]   # token after '('

    # Each 'case' block
    if lex == "case":
        if j + 1 < len(lexeme_table):
            nlex, ntok = lexeme_table[j+1]
            if ntok != "NUMBER":
                sem_errors.append(
                    f"Case label must be a NUMBER, got '{nlex}' ({ntok})")
            else:
                val = int(nlex)
                if val in seen_vals:
                    sem_errors.append(f"Duplicate case value: {val}")
                else:
                    seen_vals.append(val)
                    # look ahead for break before next case/default/}
                    has_brk = False
                    k = j + 2
                    while k < len(lexeme_table) and \
                          lexeme_table[k][0] not in ("case", "default", "}"):
                        if lexeme_table[k][0] == "break":
                            has_brk = True
                        k += 1
                    cases_info.append({"value": val, "break": has_brk})
                    if not has_brk:
                        sem_warnings.append(
                            f"Case {val}: missing 'break' — fall-through!")

    if lex == "default":
        if has_default:
            sem_errors.append("Multiple 'default' labels — only one allowed")
        has_default = True

    j += 1

# Check printf arguments are strings
for idx, (lex, tok) in enumerate(lexeme_table):
    if lex == "printf":
        # find string literal inside
        found_str = False
        k = idx
        while k < len(lexeme_table) and lexeme_table[k][0] != ";":
            if lexeme_table[k][1] == "STRING_LITERAL":
                found_str = True
            k += 1
        if not found_str:
            sem_errors.append(
                f"printf at token {idx+1} has no string argument")

# ---------- Print Semantic Report ----------
print(f"\n  Switch variable  : {switch_var}  (IDENTIFIER)")
print(f"  Cases found      : {[c['value'] for c in cases_info]}")
print(f"  Default present  : {'YES ✔' if has_default else 'NO  ← WARNING'}")
print()
print(f"  {'Check':<35} {'Result'}")
print("  " + DIVIDER2)

checks = [
    ("Case labels are NUMBER type",       not any("label must" in e for e in sem_errors)),
    ("No duplicate case values",          not any("Duplicate" in e for e in sem_errors)),
    ("All cases have break statements",   len(sem_warnings) == 0),
    ("printf() arguments are strings",    not any("printf" in e for e in sem_errors)),
    ("Default case present",              has_default),
]
for desc, ok in checks:
    mark = "✔  PASS" if ok else "✘  FAIL"
    print(f"  {desc:<35} {mark}")

print()
if sem_errors:
    print("  ► ERRORS:")
    for e in sem_errors:
        print(f"    [ERROR]   {e}")
else:
    print("  ► No semantic errors found.")

if sem_warnings:
    print("  ► WARNINGS:")
    for w in sem_warnings:
        print(f"    [WARN]    {w}")
else:
    print("  ► No warnings.")

print()
result = "PASSED ✔" if not sem_errors else "FAILED ✘"
print(f"  >>> Semantic Analysis {result}")
print()


# ================================================================
#  BONUS — ASSEMBLY CODE GENERATOR (x86-style)
# ================================================================
print(DIVIDER)
print("  ASSEMBLY CODE GENERATOR (x86 / MASM style)")
print(DIVIDER)

asm_lines = [
    "; ----- Data Segment -----",
    "",
]
for idx, c in enumerate(cases_info, 1):
    # find the string for this case
    asm_lines.append(f'msg{idx}   DB  {lexeme_table[[l[0] for l in lexeme_table].index("case", idx-1)+2+1][0]}, 0'
                     if False else "")

# Rebuild cleanly
msg_map = {}
printf_count = 0
k = 0
while k < len(lexeme_table):
    if lexeme_table[k][0] == "case" and k+1 < len(lexeme_table):
        val = lexeme_table[k+1][0]
        # find next STRING_LITERAL
        m = k
        while m < len(lexeme_table) and lexeme_table[m][1] != "STRING_LITERAL":
            m += 1
        if m < len(lexeme_table):
            printf_count += 1
            msg_map[val] = (f"msg{printf_count}", lexeme_table[m][0].strip('"'))
    if lexeme_table[k][0] == "default":
        m = k
        while m < len(lexeme_table) and lexeme_table[m][1] != "STRING_LITERAL":
            m += 1
        if m < len(lexeme_table):
            printf_count += 1
            msg_map["default"] = (f"msg{printf_count}", lexeme_table[m][0].strip('"'))
    k += 1

# Build assembly output
asm = []
asm.append("; ======================================")
asm.append(";   Generated Assembly — Switch on day")
asm.append("; ======================================")
asm.append("")
asm.append(".DATA")
for key, (sym, text) in msg_map.items():
    asm.append(f'    {sym}  DB  "{text}", 0')
asm.append("")
asm.append(".CODE")
asm.append("main PROC")
asm.append(f"    MOV  AX, [{switch_var}]      ; load switch variable")
asm.append("")
for c in cases_info:
    asm.append(f"    CMP  AX, {c['value']}")
    asm.append(f"    JE   case_{c['value']}")
asm.append("    JMP  default_case")
asm.append("")
for c in cases_info:
    sym = msg_map.get(str(c['value']), ("msg?", ""))[0]
    asm.append(f"case_{c['value']}:")
    asm.append(f"    LEA  AX, {sym}       ; \"{msg_map.get(str(c['value']), ('','?'))[1]}\"")
    asm.append("    CALL printf")
    asm.append("    JMP  end_switch")
    asm.append("")
asm.append("default_case:")
default_sym = msg_map.get("default", ("msg?", ""))[0]
asm.append(f"    LEA  AX, {default_sym}")
asm.append("    CALL printf")
asm.append("")
asm.append("end_switch:")
asm.append("    ; switch block complete")
asm.append("main ENDP")
asm.append("END main")

print()
for line in asm:
    print("  " + line)
print()

print(DIVIDER)
print("  COMPILATION COMPLETE — All phases finished successfully.")
print(DIVIDER)
