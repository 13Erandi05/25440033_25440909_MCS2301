# Verify that == rejects boolean operands
# expect ast: (== true false)
# expect check: TYPE ERROR
true == false