# Verify division by zero runtime error
# expect ast: (/ 10 0)
# expect check: OK
# expect static: RUNTIME ERROR
# expect dynamic: RUNTIME ERROR
10 / 0