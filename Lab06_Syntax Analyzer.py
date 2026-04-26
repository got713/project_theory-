keywords = ["if", "else", "while", "int", "float", "return"]
operators = ['+', '-', '*', '/', '=', '<', '>']
separators = ['(', ')', '{', '}', ';', ',']
identifiers = []
numbers = []

lexeme_table = []

file = open("code.txt", "r")
code = file.read()
file.close()

i = 0
current = ""

while i < len(code):

    ch = code[i]

    if ch == ' ' or ch == '\n' or ch == '\t':
        i += 1
        continue

    if (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z'):

        current = ""

        while i < len(code) and (
            (code[i] >= 'a' and code[i] <= 'z') or
            (code[i] >= 'A' and code[i] <= 'Z') or
            (code[i] >= '0' and code[i] <= '9')
        ):
            current += code[i]
            i += 1

        if current in keywords:
            token = "KEYWORD"
        else:
            token = "IDENTIFIER"
            identifiers.append(current)

        lexeme_table.append((current, token))
        continue

    if ch >= '0' and ch <= '9':

        current = ""

        while i < len(code) and (code[i] >= '0' and code[i] <= '9'):
            current += code[i]
            i += 1

        numbers.append(current)
        lexeme_table.append((current, "NUMBER"))
        continue

    if ch in operators:
        lexeme_table.append((ch, "OPERATOR"))
        i += 1
        continue

    if ch in separators:
        lexeme_table.append((ch, "SEPARATOR"))
        i += 1
        continue

    lexeme_table.append((ch, "UNKNOWN"))
    i += 1

f = open("lexeme_table.txt", "w")
f.write("Lexeme Table\n")
f.write("----------------------\n")
f.write("Lexeme\t\tToken\n")

for item in lexeme_table:
    f.write(item[0] + "\t\t" + item[1] + "\n")

f.close()


# SYNTAX ANALYZER + TREE


tokens = lexeme_table
index = 0
tree_output = []

def current_token():
    if index < len(tokens):
        return tokens[index]
    return ("EOF", "EOF")

def syntax_error(expected):
    tok = current_token()
    print("Syntax Error at token", tok[0], "-> Expected:", expected, "at position", index)
    exit()

def add_node(name, level):
    prefix = ""
    for i in range(level):
        prefix += "|   "
    prefix += "|-- "
    tree_output.append(prefix + name)

def match(expected, level):
    global index
    if current_token()[0] == expected:
        add_node("match " + expected, level)
        index += 1
    else:
        syntax_error(expected)

def match_type(token_type, level):
    global index
    if current_token()[1] == token_type:
        add_node("match " + current_token()[0], level)
        index += 1
    else:
        syntax_error(token_type)

def program(level=0):
    add_node("Program", level)
    declaration_list(level + 1)
    statement_list(level + 1)

def declaration_list(level):
    add_node("DeclarationList", level)
    while current_token()[0] in ["int", "float"]:
        declaration(level + 1)

def declaration(level):
    add_node("Declaration", level)
    match(current_token()[0], level + 1)
    match_type("IDENTIFIER", level + 1)

    if current_token()[0] == "=":
        match("=", level + 1)
        expression(level + 1)

    match(";", level + 1)

def statement_list(level):
    add_node("StatementList", level)
    while current_token()[0] not in ["}", "EOF"]:
        statement(level + 1)

def statement(level):
    add_node("Statement", level)

    tok = current_token()[0]

    if current_token()[1] == "IDENTIFIER":
        assignment(level + 1)

    elif tok == "if":
        if_stmt(level + 1)

    elif tok == "while":
        while_stmt(level + 1)

    elif tok == "for":
        for_stmt(level + 1)

    elif tok == "{" | "(":
        block(level + 1)

    else:
        syntax_error("invalid statement")

def assignment(level):
    add_node("Assignment", level)
    match_type("IDENTIFIER", level + 1)
    match("=", level + 1)
    expression(level + 1)
    match(";", level + 1)

def if_stmt(level):
    add_node("IfStmt", level)
    match("if", level + 1)
    match("(", level + 1)
    condition(level + 1)
    match(")", level + 1)
    statement(level + 1)

def while_stmt(level):
    add_node("WhileStmt", level)
    match("while", level + 1)
    match("(", level + 1)
    condition(level + 1)
    match(")", level + 1)
    statement(level + 1)

def for_stmt(level):
    add_node("ForStmt", level)
    match("for", level + 1)
    match("(", level + 1)
    assignment(level + 1)
    condition(level + 1)
    match(";", level + 1)
    assignment(level + 1)
    match(")", level + 1)
    statement(level + 1)

def block(level):
    add_node("Block", level)
    match("{", level + 1)
    statement_list(level + 1)
    match("}", level + 1)

def condition(level):
    add_node("Condition", level)
    expression(level + 1)

    if current_token()[0] in ['<', '>', '==',"!="]:
        match(current_token()[0], level + 1)
    else:
        syntax_error("relational operator")

    expression(level + 1)

def expression(level):
    add_node("Expression", level)
    term(level + 1)
    while current_token()[0] in ['+', '-']:
        match(current_token()[0], level + 1)
        term(level + 1)

def term(level):
    add_node("Term", level)
    factor(level + 1)
    while current_token()[0] in ['*', '/']:
        match(current_token()[0], level + 1)
        factor(level + 1)

def factor(level):
    add_node("Factor", level)
    if current_token()[1] == "IDENTIFIER":
        match_type("IDENTIFIER", level + 1)
    elif current_token()[1] == "NUMBER":
        match_type("NUMBER", level + 1)
    else:
        syntax_error("IDENTIFIER or NUMBER")

program()

f = open("syntax_tree.txt", "w")
for line in tree_output:
    f.write(line + "\n")
f.close()
