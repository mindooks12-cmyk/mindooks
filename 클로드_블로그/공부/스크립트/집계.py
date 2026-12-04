import json, sys, collections, re

daum_path, google_path, out = sys.argv[1:4]
rows = [json.loads(l) for l in open(daum_path, encoding="utf-8")]

# ---- Daum: rank blogs by appearances, weighted by rank
PLAT = {"tstory": "티스토리", "blog": "네이버블로그", "brunch": "브런치", "naver": "네이버블로그"}
def plat(r):
    p = r["platform"]
    if p.startswith("tstory"): return "티스토리"
    if "naver" in r["url"]: return "네이버블로그"
    if "brunch" in r["url"]: return "브런치"
    return p or "기타"

agg = {}
for r in rows:
    key = r["url"].split("/")[2]
    if "blog.naver.com" in r["url"]:
        key = "blog.naver.com/" + r["url"].split("blog.naver.com/")[1].split("/")[0].split("?")[0]
    bn = (r["domain"] + " ⭐" + r["blog"].replace(" 분야 크리에이터","")) if "크리에이터" in r["blog"] else r["blog"]
    a = agg.setdefault(key, dict(domain=key, blog=bn, plat=plat(r), n=0, top5=0, kws=set(), cats=collections.Counter(), dates=[], sample=None))
    a["n"] += 1
    pos = (r["page"] - 1) * 15 + r["rank"]
    if pos <= 5: a["top5"] += 1
    a["kws"].add(r["kw"]); a["cats"][r["cat"]] += 1
    a["dates"].append(r["date"])
    if a["sample"] is None or pos <= 3: a["sample"] = (r["title"], r["url"])

def recent(ds):
    ds = sorted(d for d in ds if re.match(r"\d{4}\.\d{2}\.\d{2}", d))
    return ds[-1] if ds else "-"

lst = sorted(agg.values(), key=lambda a: (len(a["kws"]), a["top5"], a["n"]), reverse=True)
plat_count = collections.Counter(plat(r) for r in rows)

# ---- Google
g = collections.defaultdict(lambda: dict(kws=set(), cats=collections.Counter()))
gk = 0
for line in open(google_path, encoding="utf-8"):
    cat, kw, doms = line.rstrip("\n").split("\t")
    gk += 1
    for d in set(doms.split("|")):
        g[d]["kws"].add(kw); g[d]["cats"][cat] += 1
glst = sorted(g.items(), key=lambda x: len(x[1]["kws"]), reverse=True)

def root(d):
    parts = d.split(".")
    if len(parts) < 2: return d
    return ".".join(parts[-3:]) if parts[-2] in ("co","or","go","ne") else ".".join(parts[-2:])
farm = collections.defaultdict(set)
for a in agg.values():
    if a["plat"] == "티스토리" and not a["domain"].endswith("tistory.com"):
        farm[root(a["domain"])].add(a["domain"])
farms = sorted(((r, s) for r, s in farm.items() if len(s) >= 2), key=lambda x: -len(x[1]))

with open(out, "w", encoding="utf-8") as f:
    kwn = len({r["kw"] for r in rows})
    f.write(f"## 다음 블로그 검색 결과\n\n키워드 {kwn}개, 키워드마다 1~2페이지(최대 30개)를 모아서 결과 {len(rows)}개를 집계했습니다.\n\n")
    f.write("**플랫폼 비율**: " + ", ".join(f"{k} {v}개({v*100//len(rows)}%)" for k, v in plat_count.most_common()) + "\n\n")
    f.write("### 여러 키워드에 반복해서 나온 블로그 (상위 40)\n\n| 순위 | 블로그 | 주소 | 플랫폼 | 잡힌 키워드 수 | 5위 안 노출 | 주력 분야 | 최근 글 날짜 | 대표 글 |\n|---|---|---|---|---|---|---|---|---|\n")
    for i, a in enumerate(lst[:40], 1):
        cat = ", ".join(c for c, _ in a["cats"].most_common(2))
        t, u = a["sample"]
        f.write(f"| {i} | {a['blog'] or '-'} | {a['domain']} | {a['plat']} | {len(a['kws'])} | {a['top5']} | {cat} | {recent(a['dates'])} | [{t[:40]}]({u}) |\n")
    f.write("\n### 같은 주인이 여러 하위 주소로 운영하는 것으로 보이는 블로그 묶음\n\n")
    for r, subs in farms[:15]:
        f.write(f"- **{r}**: 하위 주소 {len(subs)}개 ({', '.join(sorted(subs)[:6])}{' 등' if len(subs) > 6 else ''})\n")
    f.write("\n### 분야별 상위 블로그 (분야마다 10곳)\n\n")
    for cat in ["지원금·정책", "부동산·대출·금리", "주식·경제", "AI·IT"]:
        sub = sorted((a for a in agg.values() if a["cats"][cat]), key=lambda a: (a["cats"][cat], a["top5"]), reverse=True)[:10]
        f.write(f"**{cat}**: " + ", ".join(f"{a['domain']}({a['cats'][cat]})" for a in sub) + "\n\n")
    f.write(f"## 구글 검색 결과\n\n키워드 {gk}개의 상위 결과를 모았습니다. 블로그가 아닌 공식 사이트·언론도 포함돼 있습니다.\n\n| 사이트 | 잡힌 키워드 수 | 분야 |\n|---|---|---|\n")
    for d, v in glst[:40]:
        f.write(f"| {d} | {len(v['kws'])} | {', '.join(c for c, _ in v['cats'].most_common(2))} |\n")
print("ok", len(rows), len(lst), len(glst))
