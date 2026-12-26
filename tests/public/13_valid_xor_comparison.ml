# expect ast: (if (xor (<= 2 3) (!= 4 5)) 10 20)
# expect check: OK
if 2 <= 3 xor 4 != 5 then 10 else 20
