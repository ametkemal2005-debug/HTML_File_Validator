import sys

class Stack:
    def __init__(self):
        self.items=[]

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self.items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self.items[-1]

    def is_empty(self):
        return len(self.items) == 0
    

VOID_ELEMENTS = {"br", "hr", "img", "meta", "link", "input"}


def read_html_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8-sig") as file:
            return file.read()
    except (OSError, UnicodeError):
        print("Error: Unable to open or read the file")
        return None

def find_tag_end(html, start):
    quote = None

    for index in range(start, len(html)):
        char = html[index]

        if quote is not None:
            if char == quote:
                quote = None
        elif char in ("'", '"'):
            quote = char
        elif char == ">":
            return index

    return -1
    

def tokenize(html):
    tokens = []
    index = 0
    line = 1

    while index < len(html):
        error = None

        if html.startswith("<!--", index):
            end = html.find("-->", index + 4)
            if end == -1:
                tokens.append({"type": "ERROR", "line": line, "value": "Unclosed comment"})
                return tokens
            end += 3
            token = {"type": "COMMENT", "line": line}

        elif html[index] == "<":
            end = find_tag_end(html, index + 1)
            if end == -1:
                tokens.append({"type": "ERROR", "line": line, "value": "Unfinished tag"})
                return tokens
            end += 1
            raw_tag = html[index:end]
            inner = raw_tag[1:-1].strip()

            if inner.startswith("!"):
                token = {"type": "DOCTYPE", "line": line}
                if inner.lower().split() != ["!doctype", "html"]:
                    error = "Invalid declaration"
            else:
                token, error = parse_tag(raw_tag, line)

        else:
            end = html.find("<", index)
            if end == -1:
                end = len(html)
            value = html[index:end]
            leading = value[:len(value) - len(value.lstrip())]
            token = {"type": "TEXT", "line": line + leading.count("\n"), "value": value}

        if error:
            tokens.append({"type": "ERROR", "line": line, "value": error})
            return tokens

        tokens.append(token)
        line += html.count("\n", index, end)
        index = end

    return tokens

def parse_tag(raw_tag, line):
    if len(raw_tag) < 3 or raw_tag[0] != "<" or raw_tag[-1] != ">":
        return None, "Malformed tag"

    content = raw_tag[1:-1].strip()

    if not content:
        return None, "Empty tag"

    closing = content.startswith("/")

    if closing:
       content = content[1:].rstrip()

    self_closing = False

    if not closing and content.endswith("/"):
        self_closing = True
        content = content[:-1].rstrip()

    if not content:
        return None, "Missing tag name"

    if raw_tag[1].isspace() or not content[0].isalpha():
        return None, "Invalid tag name"

    name_end = 0

    while name_end < len(content):
        char = content[name_end]
        if char.isalnum() or char in ("-", "_", ":"):
            name_end += 1
        else:
            break

    if name_end == 0:
        return None, "Invalid tag name"

    name = content[:name_end].lower()
    remaining = content[name_end:]

    if closing:
        if remaining.strip():
            return None, "Closing tags cannot contain attributes"

        return {
            "type": "CLOSE",
            "name": name,
            "line": line
        }, None

    while remaining:
        if not remaining[0].isspace():
            return None, "Invalid attribute syntax"

        remaining = remaining.lstrip()

        if not remaining:
            break

        attr_end = 0

        while attr_end < len(remaining):
            char = remaining[attr_end]
            if char.isalnum() or char in ("-", "_", ":"):
                attr_end += 1
            else:
                break

        if attr_end == 0:
            return None, "Invalid attribute name"

        remaining = remaining[attr_end:].lstrip()

        if not remaining.startswith("="):
            return None, "Attributes must have quoted values"

        remaining = remaining[1:].lstrip()

        if not remaining or remaining[0] not in ("'", '"'):
            return None, "Attribute values must use single or double quotes"

        quote = remaining[0]
        remaining = remaining[1:]

        value_end = remaining.find(quote)

        if value_end == -1:
            return None, "Unfinished quoted attribute value"

        remaining = remaining[value_end + 1:]

        if remaining and not remaining[0].isspace():
            return None, "Invalid attribute syntax"

    return {
        "type": "OPEN",
        "name": name,
        "line": line,
        "self_closing": self_closing
    }, None

def validate_html(tokens):
    stack = Stack()

    doctype_found = False
    root_found = False
    root_closed = False
    root_children = []

    for token in tokens:
        token_type = token["type"]
        line = token["line"]

        if token_type == "ERROR":
            return f"Line {line}: {token['value']}"

        if token_type == "COMMENT":
            continue

        if token_type == "DOCTYPE":
            if doctype_found:
                return f"Line {line}: Duplicate doctype"

            if root_found:
                return f"Line {line}: Doctype must appear before the html root"

            doctype_found = True
            continue

        if token_type == "TEXT":
            value = token["value"]

            if stack.is_empty():
                if value.strip():
                    return f"Line {line}: Text is not allowed outside the html root"
                continue

            parent = stack.peek()["name"]

            if parent == "html" and value.strip():
                return f"Line {line}: Text is not allowed directly inside html"

            if parent == "head" and value.strip():
                return f"Line {line}: Text is not allowed directly inside head"

            continue

        name = token["name"]

        if token_type == "OPEN":
            if name == "html":
                if not doctype_found:
                    return f"Line {line}: Missing <!DOCTYPE html> before html"

                if root_found:
                    return f"Line {line}: Only one html root is allowed"

                if not stack.is_empty():
                    return f"Line {line}: html root cannot be nested"

                root_found = True

            elif name in ("head", "body"):
                if not root_found or root_closed:
                    return f"Line {line}: <{name}> must be inside html"

                if stack.is_empty() or stack.peek()["name"] != "html":
                    return f"Line {line}: <{name}> must be a direct child of html"

                if name == "head":
                    if root_children:
                        return f"Line {line}: head must be the first child of html"

                else:
                    if root_children != ["head"]:
                        return f"Line {line}: body must come after head"

                if name in root_children:
                    return f"Line {line}: Duplicate <{name}> element"

                root_children.append(name)

            else:
                if not root_found or root_closed or stack.is_empty():
                    return f"Line {line}: Tag <{name}> is outside the html root"

                if stack.peek()["name"] == "html":
                    return f"Line {line}: html can only contain head and body"

            if name in VOID_ELEMENTS:
                continue

            if token["self_closing"]:
                return (
                    f"Line {line}: Ordinary tag <{name}> "
                    "requires an explicit closing tag"
                )

            stack.push({
                "name": name,
                "line": line
            })

        elif token_type == "CLOSE":
            if stack.is_empty():
                return f"Line {line}: Unexpected closing tag </{name}>"

            top = stack.peek()

            if top["name"] != name:
                return (
                    f"Line {line}: Expected </{top['name']}>, "
                    f"found </{name}>"
                )

            stack.pop()

            if name == "html":
                if root_children != ["head", "body"]:
                    return f"Line {line}: html must contain exactly one head followed by one body"
                root_closed = True

    if not doctype_found:
        return "Line 1: Missing <!DOCTYPE html>"

    if not root_found:
        return "Line 1: Missing <html> root"

    if not stack.is_empty():
        unclosed = stack.peek()
        return (
            f"Line {unclosed['line']}: "
            f"Unclosed tag <{unclosed['name']}>"
        )

    if root_children != ["head", "body"]:
        return "Line 1: html must contain exactly one head followed by one body"

    if not root_closed:
        return "Line 1: Missing closing </html>"

    return None
        

def main():
    if len(sys.argv) != 2:
        print("Usage: python Validator.py <file.html>")
        return

    if not sys.argv[1].lower().endswith(".html"):
        print("Error: Please provide a .html file")
        return

    html_content = read_html_file(sys.argv[1])

    if html_content is None:
        return

    tokens = tokenize(html_content)
    error = validate_html(tokens)

    if error:
        print(error)
    else:
        print("Valid HTML under the assignment rules.")

if __name__ == "__main__":
    main()