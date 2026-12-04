import json, re, html, time, subprocess, sys, urllib.parse, random

OUT = sys.argv[1]
KW = {
 "지원금·정책": ["근로장려금 신청","자녀장려금","청년월세 지원","청년도약계좌","청년미래적금","민생회복 소비쿠폰","상생페이백","에너지바우처","정부지원금 총정리","보조금24 조회","소상공인 지원금","부모급여","기초연금 수급자격","국민내일배움카드","고유가 피해지원금","긴급복지 생계지원","출산지원금","주거급여 신청","문화누리카드","실업급여 조건"],
 "부동산·대출·금리": ["주택담보대출 금리 비교","스트레스 DSR","디딤돌대출 조건","버팀목 전세대출","신생아 특례대출","청약 1순위 조건","청약통장 금리","특별공급 조건","전세사기 예방","대출 갈아타기","LTV DSR 차이","보금자리론","기준금리 인상 영향","한국은행 기준금리","주담대 고정금리 변동금리","생애최초 주택구입","전월세 신고제","재산세 납부","종부세 계산","부동산 대책"],
 "주식·경제": ["FOMC 일정","점도표 뜻","미국 CPI 발표","다음주 증시 일정","코스피 전망","배당락일","미국주식 양도세","ISA 계좌 장점","연금저축 세액공제","IRP 세액공제","환율 전망","금 시세 전망","비트코인 전망","ETF 추천","배당주 추천","공모주 일정","연말정산 꿀팁","금융소득종합과세","선물옵션 동시만기","증안펀드"],
 "AI·IT": ["챗GPT 사용법","제미나이 사용법","클로드 사용법","AI 이미지 생성","AI 영상 만들기","챗GPT 유료 무료 차이","AI 블로그 글쓰기","프롬프트 작성법","노트북LM 사용법","AI 엑셀 활용","퍼플렉시티 사용법","AI 번역 앱","갤럭시 AI 기능","아이폰 업데이트","윈도우 업데이트 오류","노트북 추천","스마트폰 추천","유튜브 프리미엄 가격","넷플릭스 요금제","에어팟 신제품"],
}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

def fetch(q, page):
    url = "https://search.daum.net/search?w=fusion&col=blog&q=" + urllib.parse.quote_plus(q) + (f"&p={page}" if page > 1 else "")
    r = subprocess.run(["curl", "-sS", "-m", "30", "-A", UA, "-H", "Accept-Language: ko-KR,ko", url], capture_output=True)
    return r.stdout.decode("utf-8", "ignore"), r.returncode

def parse(s):
    out = []
    for card in re.split(r'<c-card ', s)[1:]:
        m = re.search(r'data-docid="([^"]+)"', card)
        docid = m.group(1) if m else ""
        t = re.search(r'<c-title[^>]*data-href="([^"]+)"[^>]*?&r=(\d+)[^>]*>(.*?)</c-title>', card, re.S)
        if not t: continue
        frags = re.findall(r'<c-frag>(.*?)</c-frag>', card, re.S)
        date = re.search(r'<c-footer-desc slot="info">([^<]+)</c-footer-desc>', card)
        topic = re.search(r'"topic":\{"([^"]+)"', card)
        out.append(dict(rank=int(t.group(2)), url=html.unescape(t.group(1)),
                        title=html.unescape(re.sub(r'<[^>]+>', '', t.group(3))).strip(),
                        domain=html.unescape(frags[0]) if frags else "", blog=html.unescape(frags[1]) if len(frags) > 1 else "",
                        platform=docid.split("-")[0].split("_")[0] if docid else "", date=date.group(1) if date else "",
                        topic=topic.group(1) if topic else ""))
    return out

with open(OUT, "a", encoding="utf-8") as f:
    for cat, kws in KW.items():
        for q in kws:
            for page in (1, 2):
                s, rc = fetch(q, page)
                items = parse(s)
                if rc or (page == 1 and not items):
                    print(f"WARN {q} p{page} rc={rc} len={len(s)}", flush=True)
                    if "429" in s[:500] or len(s) < 500:
                        time.sleep(30)
                for it in items:
                    it.update(cat=cat, kw=q, page=page)
                    f.write(json.dumps(it, ensure_ascii=False) + "\n")
                f.flush()
                print(f"{cat} | {q} p{page}: {len(items)}", flush=True)
                time.sleep(random.uniform(2.0, 3.5))
print("DONE", flush=True)
