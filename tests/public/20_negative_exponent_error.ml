# Verify negative exponent runtime error
# expect ast: (^ 2 (- 0 3))
# expect check: OK
# expect static: RUNTIME ERROR
# expect dynamic: RUNTIME ERROR
2 ^ (0 - 3)