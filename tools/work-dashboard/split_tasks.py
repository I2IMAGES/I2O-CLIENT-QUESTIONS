import json, os, sys
# usage: split_tasks.py <db_list as_file output> <dest tasks dir>
src, dest = sys.argv[1], sys.argv[2]
os.makedirs(dest, exist_ok=True)
n = 0
for line in open(src):
    line = line.strip()
    if not line: continue
    o = json.loads(line)
    if "id" not in o or "data" not in o:
        raise SystemExit("unexpected line keys: %s" % list(o))
    with open(os.path.join(dest, o["id"] + ".json"), "w") as f:
        json.dump(o["data"], f, indent=2, sort_keys=True)
    n += 1
print(dest.split("/")[-2], n)
