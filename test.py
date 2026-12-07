from Validator import Stack

stack = Stack()
stack.push(("div", 1))
stack.push(("p", 2))
stack.push(("h1", 3))

print(stack.peek())
print(stack.pop())
print(stack.peek())
print(stack.is_empty())