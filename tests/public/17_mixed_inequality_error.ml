# Verify that != rejects operands of different types
# expect ast: (!= 10 true)
# expect check: TYPE ERROR
10 != true