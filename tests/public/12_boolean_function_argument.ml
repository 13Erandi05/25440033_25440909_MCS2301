# expect ast: (fun double n (* n 2) (call double true))
# expect check: TYPE ERROR
let fun double(n) = n * 2 in double(true)
