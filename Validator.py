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
            with open(file_path, "r", encoding="UTF-8") as file:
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

            if html.startswith("<!--", index):
                start_line = line
                end = html.find("-->", index + 4)

                if end == -1:
                    return None, f"Line {start_line}: Unclosed comment"

                comment = html[index:end + 3]
                tokens.append(("COMMENT", comment, start_line))

                line += comment.count("\n")
                index = end + 3

            elif html[index] == "<":
                start_line = line
                end = find_tag_end(html, index)

                if end == -1:
                    return None, f"Line {start_line}: Unfinished tag"

                raw_tag = html[index + 1:end].strip()

                if not raw_tag:
                    return None, f"Line {start_line}: Empty tag"

                if raw_tag.lower().startswith("!doctype"):
                    tokens.append(("DOCTYPE", raw_tag, start_line))

                elif raw_tag.startswith("!"):
                    return None, f"Line {start_line}: Invalid declaration"

                elif raw_tag.startswith("/"):
                    tag_name = raw_tag[1:].strip().split()[0] if raw_tag[1:].strip() else ""

                    if not tag_name:
                        return None, f"Line {start_line}: Invalid closing tag"

                    tokens.append(("CLOSE_TAG", tag_name.lower(), start_line))

                else:
                    tag_name = raw_tag.split()[0].rstrip("/")

                    if not tag_name:
                        return None, f"Line {start_line}: Invalid opening tag"

                    tokens.append(("OPEN_TAG", tag_name.lower(), start_line))

                line += html[index:end + 1].count("\n")
                index = end + 1

            else:
                start = index
                start_line = line

                while index < len(html) and html[index] != "<":
                    index += 1

                text_content = html[start:index]

                tokens.append(("TEXT", text_content, start_line))
                line += text_content.count("\n")

        return tokens, None
    

    def parse_tag(raw_tag, line):
        if len(raw_tag) < 3 or raw_tag[0] != "<" or raw_tag[-1] != ">":
            return None, "Malformed tag"

        content = raw_tag[1:-1].strip()

        if not content:
            return None, "Empty tag"

        closing = content.startswith("/")

        if closing:
            content = content[1:].strip()

        self_closing = False

        if not closing and content.endswith("/"):
            self_closing = True
            content = content[:-1].rstrip()

        if not content:
            return None, "Missing tag name"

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
        
    
    if __name__=="__main__":
        if len(sys.argv) != 2:
            print( "<file.html> expected")
        else:
            html_content= read_html_file(sys.argv[1])
            
            if html_content is not None:
                print("file read successfully!")
                print(html_content)