from Validator import Stack, tokenize, validate_html


def page(body, head=""):
    return f"<!DOCTYPE html>\n<html>\n<head>{head}</head>\n<body>\n{body}\n</body>\n</html>"


# Stack tests
stack = Stack()
assert stack.is_empty()
assert stack.peek() is None
assert stack.pop() is None
stack.push(("div", 1))
stack.push(("p", 2))
assert stack.peek() == ("p", 2)
assert stack.pop() == ("p", 2)
assert stack.pop() == ("div", 1)
assert stack.is_empty()
print("Stack tests passed")


# Validator tests
tests = [
    ("simple page", page("<p>Hello</p>"), None),
    ("> inside quotes", page('<p title="3 > 2">x</p>'), None),
    ("void elements", page('<br><hr/><img src="a.png">', '<meta charset="utf-8">'), None),
    ("any letter case", page("<DIV>x</div>"), None),
    ("comment", page("<!-- <p> -->"), None),
    ("wrong order", page("<p><em></p></em>"), "Line 5: Expected </em>, found </p>"),
    ("unclosed comment", page("<!-- oops"), "Line 5: Unclosed comment"),
    ("unfinished tag", "<!DOCTYPE html>\n<html", "Line 2: Unfinished tag"),
    ("bad tag name", page("<1a></1a>"), "Line 5: Invalid tag name"),
    ("unquoted value", page("<p id=a></p>"),
     "Line 5: Attribute values must use single or double quotes"),
    ("self-closed div", page("<div/>"),
     "Line 5: Ordinary tag <div> requires an explicit closing tag"),
    ("unclosed html", "<!DOCTYPE html>\n<html>\n<head></head>\n<body></body>",
     "Line 2: Unclosed tag <html>"),
    ("missing doctype", "<html><head></head><body></body></html>",
     "Line 1: Missing <!DOCTYPE html> before html"),
    ("missing body", "<!DOCTYPE html>\n<html>\n<head></head>\n</html>",
     "Line 4: html must contain exactly one head followed by one body"),
]

passed = 0
for name, html, expected in tests:
    result = validate_html(tokenize(html))
    if result == expected:
        passed += 1
        print("PASS:", name)
    else:
        print(f"FAIL: {name} (expected {expected!r}, got {result!r})")

print(f"{passed}/{len(tests)} validator tests passed")