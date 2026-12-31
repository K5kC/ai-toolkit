from blind_test import judge, luck

rows = [{"question": str(n), "a": "good", "b": "bad"} for n in range(50)]
wins, ties = judge(rows, ["a", "b"], lambda q, first, second: "1" if first == "good" else "2")
assert (wins, ties) == ({"a": 50, "b": 0}, 0)  # the order on screen never mixes up the names
assert judge(rows, ["a", "b"], lambda *_: "t") == ({"a": 0, "b": 0}, 50)
first_only, _ = judge(rows, ["a", "b"], lambda *_: "1")
assert 0 < first_only["a"] < 50  # both models get shown first
assert luck(0, 0) == luck(5, 5) == 1.0
assert round(luck(5, 0), 4) == 0.0625
assert luck(14, 6) > 0.05 > luck(15, 5)
print("all tests passed", [(w, round(luck(w, 20 - w), 3)) for w in (11, 12, 13, 14, 15, 16)])
