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

stack = Stack()
stack.push(("div", 1))
stack.push(("p", 2))
stack.push(("h1", 3))

print(stack.peek())
print(stack.pop())
print(stack.peek())
print(stack.is_empty())


