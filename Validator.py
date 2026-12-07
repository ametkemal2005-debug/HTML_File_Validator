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

    def read_html_file(file_path):
        try:
            with open(file_path, "r", encoding="UTF-8") as file:
                return file.read()
        except (OSError, UnicodeError):
            print("Error: Unable to open or read the file")
            return None

    if __name__=="__main__":
        if len(sys.argv) != 2:
            print( "<file.html> expected")
        else:
            html_content= read_html_file(sys.argv[1])
            
            if html_content is not None:
                print("file read successfully!")
                print(html_content)



