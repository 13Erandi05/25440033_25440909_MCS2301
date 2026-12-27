# Verify variable resolution under static and dynamic scoping
# expect ast: (let x 10 (fun add n (+ n x) (let x 20 (call add 5))))
# expect check: OK
# expect static: 15
# expect dynamic: 25
let x = 10 in
let fun add(n) = n + x in
let x = 20 in
add(5)