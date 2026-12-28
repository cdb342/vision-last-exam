"""Check the published CSV locally. No network access or third-party modules."""

import csv
import hashlib
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
source = Path(sys.argv[1]).read_bytes()
blob = hashlib.sha1(b"blob %d\0" % len(source) + source).hexdigest()
assert blob == "49fae96db32de211434d19cbb59ccee14f17a037"
lines = source.decode().split("\n")
assert lines[0].strip().split(",") == ["image", "gt"] + [
    f"annot{i}" for i in range(1, 10)
]
records = json.loads((here / "sample/index.json").read_text())
gt = json.loads((here.parent / "tests/gt.json").read_text())
count = 0
for i, (key, data) in enumerate(records.items()):
    group, row = "AB"[i // 8], i % 8
    fields = next(csv.reader([lines[int(key) + 1]]))
    assert len(fields) == 11 and fields[0] == Path(data["file"]).name
    assert fields[1].strip() == data["txt"].strip()
    letters = fields[1].strip().replace("፡", "")
    for value in fields[2:]:
        text = "".join(value.split()).translate(str.maketrans("", "", "፡.፤"))
        assert text == letters, (key, value)
        count += len(text)
    assert gt[group][row] == "".join(str(ord(c) % 8 + 1) for c in letters)
    print(f"{group}{row + 1}  CSV L{int(key) + 2}  {len(letters)} letters  9/9")
assert count == 1773
print(count, "matching character comparisons")
