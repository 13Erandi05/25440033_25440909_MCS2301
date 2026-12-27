# Verify scoping behaviour with nested function calls
# expect ast: (let x 2 (fun multiply n (* n x) (fun calculate x (call multiply 5) (call calculate 10))))
# expect check: OK
# expect static: 10
# expect dynamic: 50
let x = 2 in
let fun multiply(n) = n * x in
let fun calculate(x) = multiply(5) in
calculate(10)