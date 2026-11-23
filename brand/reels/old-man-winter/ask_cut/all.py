import sys, os, json, subprocess
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S)
import patch
from patch import brand_post, F, R
d = json.load(open(R + "/product data/brand_posts.json"))
txt = json.dumps(d)
q = [n for n in brand_post.QUEUE['old-man-winter']]
left = [n for n in q if f'"{n}"' not in txt]
print(len(q), len(left), [n for n in left if n not in F])
plan = {}
for i, n in enumerate([x for x in left if x in F]):
    v = "ABC"[i % 3]
    try:
        fr, s = patch.run(n, v); plan[n] = {"ask": v, "frames": fr, "ask_from": s}
    except Exception as e:
        print("FAIL", n, str(e)[:200])
json.dump(plan, open(S + "/plan.json", "w"), indent=1)
print(len(plan), "made")
