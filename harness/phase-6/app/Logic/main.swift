typealias Check = (inout Search) -> Bool
for (id, check) in checksP1 + checksP3 {
    var search = Search()
    print(id, check(&search) ? "pass" : "fail")
}
