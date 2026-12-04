import json,re,sys,collections
H={
 "질문형 (?)":r"\?|까요|나요|할까|일까|될까|얼마",
 "구체적 숫자 (금액·%)":r"\d[\d,\.]*\s*(만\s*원|만원|억|원|%p?|달러)",
 "리스트 (N가지·TOP)":r"\d+\s*가지|TOP\s*\d+|\d+개|\d+단계|\d+곳",
 "손해·경고 (놓치면·주의·실수)":r"놓치|손해|주의|함정|실수|모르면|안 하면|안하면|폭탄|줄어|날린|날아|불이익|낭패|후회",
 "마감·시급 (마감·지금·전에)":r"마감|지금|당장|전에|까지|D-|서두|곧|오늘",
 "호기심·반전 (진짜·이유·숨은)":r"진짜|사실|이유|왜|의외|숨은|숨겨진|몰랐던|알고 보니|비밀|반전|정체",
 "따옴표·감탄":r"[\"“”'‘’]|!",
 "대상 지목 (직장인·30대·신혼)":r"직장인|\d0대|신혼|맞벌이|청년|자영업|소상공인|초보|주린이|부모|어르신|학생|사회초년생|1인 가구|무주택",
 "경험담 (직접·후기·해봤)":r"직접|후기|해봤|해 봤|써봤|써 봤|받아보니|받아 보니|해보니|경험|실제로",
 "비교 (vs·차이)":r"vs|VS|차이|비교",
 "결과 약속 (총정리·한눈에·끝)":r"총정리|한눈에|한 번에|한번에|완벽|끝판|완전 정리|이것만",
}
rows=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]
for r in rows: r["pos"]=(r["page"]-1)*15+r["rank"]
seen=set(); uniq=[]
for r in sorted(rows,key=lambda r:r["pos"]):
    if r["title"] in seen: continue
    seen.add(r["title"]); uniq.append(r)
t5=[r for r in uniq if r["pos"]<=5]; rest=[r for r in uniq if r["pos"]>5]
print(f"고유 제목 {len(uniq)}개 (1~5위 {len(t5)})\n")
print("| 장치 | 전체 비율 | 1~5위 | 6~30위 |\n|---|---|---|---|")
for k,p in H.items():
    f=lambda L:100*sum(bool(re.search(p,r["title"])) for r in L)/len(L)
    print(f"| {k} | {f(uniq):.0f}% | {f(t5):.0f}% | {f(rest):.0f}% |")
nh=lambda r:sum(bool(re.search(p,r["title"])) for p in H.values())
print("\n장치 개수별 1~5위 비율:")
for n in range(0,5):
    L=[r for r in uniq if nh(r)==n]
    if L: print(n,"개:",len(L),"제목 중 1~5위",round(100*sum(r['pos']<=5 for r in L)/len(L)),"%")
print()
for k,p in H.items():
    ex=[r for r in uniq if re.search(p,r["title"]) and 18<=len(r["title"])<=45]
    ex.sort(key=lambda r:r["pos"])
    print("##",k); [print(f"  {r['pos']}위 [{r['kw']}] {r['title']}") for r in ex[:7]]
