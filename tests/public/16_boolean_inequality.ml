# Verify that != accepts boolean operands
# expect ast: (!= true false)
# expect check: OK
# expect static: true
# expect dynamic: true
true != false