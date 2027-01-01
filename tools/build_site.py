"""Static site generator for the AdSense calculator site. Usage: python3 build_site.py OUTDIR"""
import sys, os, calendar, glob, shutil, re, datetime

OUT = sys.argv[1]
SITE = "매일계산"
UPDATED = "2026-12-13"
SITE_URL = os.environ.get("SITE_URL", "https://ssagagi83-dotcom.github.io/maeil-calc/")
GSC_VERIFY = ""  # Google Search Console HTML tag content value
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# posts/*.html: first lines "title: ...", "desc: ...", "date: YYYY-MM-DD", then "---", then body HTML
POSTS = []
for fp in sorted(glob.glob(os.path.join(ROOT, "posts", "*.html"))):
    raw = open(fp, encoding="utf-8").read()
    head, body = raw.split("\n---\n", 1)
    meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
    POSTS.append(dict(slug=os.path.basename(fp), body=body, **meta))
POSTS.sort(key=lambda p: p["date"], reverse=True)

NAV = [("index.html", "홈"), ("weekly-holiday-pay.html", "주휴수당"), ("freelance-tax.html", "3.3% 실수령액"),
       ("severance-pay.html", "퇴직금"), ("annual-leave.html", "연차"), ("holidays-2027.html", "2027 공휴일"), ("minimum-wage-2027.html", "최저임금표"), ("age.html", "만 나이"), ("dday.html", "D-day"), ("leave-pay.html", "연차수당"), ("wage-convert.html", "시급↔월급")]


def page(fname, title, desc, body, script=""):
    gsc = f'<meta name="google-site-verification" content="{GSC_VERIFY}">\n' if GSC_VERIFY else ""
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV[1:])
    html = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | {SITE}</title><meta name="description" content="{desc}">
<link rel="stylesheet" href="style.css">
{gsc}<!-- ADSENSE_HEAD -->
</head><body>
<header><div class="w"><a class="logo" href="index.html">{SITE}</a><nav>{nav}</nav></div></header>
<main class="w">{body}
<p class="note">최종 확인일: {UPDATED}. 계산 결과는 참고용이며, 실제 금액은 회사 규정·개별 사정에 따라 달라질 수 있습니다.</p>
</main>
<footer><div class="w">© {datetime.date.today().year} {SITE} · <a href="guides.html">가이드</a> · <a href="about.html">소개</a> · <a href="privacy.html">개인정보처리방침</a> · <a href="contact.html">문의</a></div></footer>
<script>const won=n=>Math.round(n).toLocaleString('ko-KR')+'원';{script}</script>
</body></html>"""
    with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
        f.write(html)


# ---------- index
cards = [("weekly-holiday-pay.html", "주휴수당 계산기", "2027 최저시급 10,700원 반영"),
         ("freelance-tax.html", "프리랜서 3.3% 실수령액", "사업소득 원천징수 계산"),
         ("severance-pay.html", "퇴직금 계산기", "평균임금·재직일수로 계산"),
         ("annual-leave.html", "연차 계산기", "입사일 기준 발생 연차"),
         ("holidays-2027.html", "2027년 공휴일", "대체공휴일·연휴 한눈에"),
         ("minimum-wage-2027.html", "2027 최저임금 월급표", "주 근무시간별 월급"),
         ("age.html", "만 나이 계산기", "생년월일로 만 나이·띠"),
         ("dday.html", "D-day·날짜 계산기", "남은 날짜·N일 후"),
         ("leave-pay.html", "연차수당 계산기", "못 쓴 연차를 돈으로"),
         ("wage-convert.html", "시급↔월급 변환기", "주휴 포함 월 환산")]
grid = "".join(f'<a href="{h}"><b>{t}</b><small>{s}</small></a>' for h, t, s in cards)
page("index.html", "생활·근로 계산기 모음", "주휴수당, 프리랜서 3.3% 실수령액, 퇴직금, 연차, 2027 공휴일을 무료로 계산하세요.",
     f"""<h1>자주 쓰는 생활·근로 계산기</h1>
<p>알바·직장인·프리랜서가 자주 찾는 금액을 법정 기준에 맞춰 바로 계산할 수 있습니다. 회원가입이나 개인정보 입력 없이 브라우저 안에서만 계산합니다.</p>
<div class="grid">{grid}</div>"""
     + (("<h2>최신 가이드</h2><ul>" + "".join(f'<li><a href="{p["slug"]}">{p["title"]}</a></li>' for p in POSTS[:8]) + '</ul><p><a href="guides.html">가이드 전체 보기</a></p>') if POSTS else ""))

# ---------- weekly holiday pay
page("weekly-holiday-pay.html", "주휴수당 계산기 (2027 최저시급 10,700원)",
     "주 근무시간과 시급을 넣으면 주휴수당과 주휴수당 포함 월급을 계산합니다. 2026·2027 최저시급 반영.",
     """<h1>주휴수당 계산기</h1>
<div class="card">
<label>시급 <select id="preset" onchange="hw.value=this.value||hw.value"><option value="">직접 입력</option><option value="10700">2027년 최저시급 10,700원</option><option value="10320">2026년 최저시급 10,320원</option></select></label>
<input id="hw" type="number" value="10700" min="0">
<label>1주 소정근로시간 (시간)</label><input id="hrs" type="number" value="20" min="0" max="68">
<button onclick="calc()">계산하기</button>
<div class="result" id="r"></div></div>
<h2>주휴수당이란</h2>
<p>근로기준법 제55조에 따라 1주 소정근로일을 개근한 근로자에게 1주에 평균 1회 이상 주는 유급휴일 수당입니다. 1주 소정근로시간이 15시간 이상이어야 받을 수 있습니다(근로기준법 제18조 제3항).</p>
<h2>계산 방법</h2>
<p>주휴시간 = (1주 소정근로시간 ÷ 40) × 8시간. 주 40시간 이상이면 8시간으로 고정됩니다. 주휴수당 = 주휴시간 × 시급입니다.</p>
<table><tr><th>주 근무시간</th><th>주휴시간</th><th>2027 주휴수당(시급 10,700원)</th></tr>
<tr><td>15시간</td><td>3시간</td><td>32,100원</td></tr><tr><td>20시간</td><td>4시간</td><td>42,800원</td></tr>
<tr><td>30시간</td><td>6시간</td><td>64,200원</td></tr><tr><td>40시간</td><td>8시간</td><td>85,600원</td></tr></table>
<h2>월급으로 환산하면</h2>
<p>한 달은 평균 약 4.345주(365 ÷ 7 ÷ 12)이므로 월 환산시간 = (주 근무시간 + 주휴시간) × 4.345를 반올림한 시간이고, 월 환산액 = 월 환산시간 × 시급입니다. 주 40시간이면 월 209시간이 되어 2027년 최저임금 월 환산액은 2,236,300원입니다.</p>""",
     """function calc(){const w=+hw.value,h=+hrs.value;let t='';
if(h<15){t=`주 ${h}시간은 15시간 미만이라 <span class="red">주휴수당 대상이 아닙니다.</span><br>월 예상 급여: <b>${won(Math.round(h*365/7/12)*w)}</b>`;}
else{const hh=Math.min(h,40)/40*8;const wk=hh*w;
t=`주휴시간: ${hh.toFixed(1)}시간<br>1주 주휴수당: <b>${won(wk)}</b><br>주급(근무+주휴): ${won((h+hh)*w)}<br>월 환산 시간: ${Math.round((h+hh)*365/7/12)}시간<br>월 환산 급여(주휴 포함): <b>${won(Math.round((h+hh)*365/7/12)*w)}</b>`;}
r.innerHTML=t;r.style.display='block';}""")

# ---------- freelance 3.3
page("freelance-tax.html", "프리랜서 3.3% 실수령액 계산기",
     "프리랜서 사업소득 3.3% 원천징수 후 실수령액과, 받고 싶은 금액에서 거꾸로 계약금액을 계산합니다.",
     """<h1>프리랜서 3.3% 실수령액 계산기</h1>
<div class="card">
<label>계산 방향</label><select id="mode"><option value="g">계약금액(세전) → 실수령액</option><option value="n">원하는 실수령액 → 필요한 계약금액</option></select>
<label>금액 (원)</label><input id="amt" type="number" value="1000000" min="0">
<button onclick="calc()">계산하기</button><div class="result" id="r"></div></div>
<h2>3.3%는 무엇인가요</h2>
<p>회사가 프리랜서(인적용역 사업소득자)에게 대가를 줄 때 소득세 3%와 지방소득세 0.3%(소득세의 10%)를 미리 떼어 국세청에 냅니다. 이를 원천징수라고 합니다. 소득세법 제129조 제1항 제3호, 지방세법 제103조의13에 근거합니다.</p>
<h2>떼인 세금은 돌려받을 수 있나요</h2>
<p>원천징수는 미리 낸 세금입니다. 다음 해 5월 종합소득세 신고 때 실제 세금과 비교해 정산되며, 경비와 공제가 많으면 일부를 환급받을 수 있습니다.</p>
<h2>계산 규칙</h2>
<p>소득세 = 지급액 × 3%, 지방소득세 = 소득세 × 10%이며 각각 10원 미만은 버립니다(국세 등의 끝수계산 규정). 실수령액 = 지급액 − 소득세 − 지방소득세입니다.</p>""",
     """function tax(g){const it=Math.floor(g*0.03/10)*10;const lt=Math.floor(it*0.1/10)*10;return[it,lt,g-it-lt];}
function calc(){const a=+amt.value;let g=a;if(mode.value==='n'){g=Math.ceil(a/0.967);while(tax(g)[2]<a)g++;}
const[it,lt,net]=tax(g);r.innerHTML=`계약금액(세전): <b>${won(g)}</b><br>소득세(3%): ${won(it)}<br>지방소득세(0.3%): ${won(lt)}<br>실수령액: <b>${won(net)}</b>`;r.style.display='block';}""")

# ---------- severance
page("severance-pay.html", "퇴직금 계산기",
     "입사일, 퇴사일, 최근 3개월 급여와 연간 상여금·연차수당으로 법정 퇴직금을 계산합니다.",
     """<h1>퇴직금 계산기</h1>
<div class="card">
<label>입사일</label><input id="s" type="date" value="2023-03-02">
<label>퇴직일 (마지막 근무일의 다음 날)</label><input id="e" type="date" value="2027-01-01">
<label>퇴직 전 3개월 급여 합계 (세전, 원)</label><input id="p3" type="number" value="9000000">
<label>최근 1년 상여금 합계 (원)</label><input id="bo" type="number" value="0">
<label>최근 1년 연차수당 합계 (원)</label><input id="al" type="number" value="0">
<button onclick="calc()">계산하기</button><div class="result" id="r"></div></div>
<h2>퇴직금 받는 조건</h2>
<p>계속근로기간이 1년 이상이고 4주 평균 1주 소정근로시간이 15시간 이상이면 받을 수 있습니다(근로자퇴직급여 보장법 제4조).</p>
<h2>계산 공식</h2>
<p>퇴직금 = 1일 평균임금 × 30일 × (재직일수 ÷ 365). 1일 평균임금 = 퇴직 전 3개월 임금 총액 ÷ 그 기간의 총 일수입니다(근로기준법 제2조 제1항 제6호). 상여금과 연차수당은 1년치의 3/12를 3개월 임금에 더합니다.</p>
<p class="note">이 계산기는 퇴직일 직전 3개월의 달력 일수(89~92일)를 사용합니다. 평균임금이 통상임금보다 적으면 통상임금으로 계산해야 하며, 퇴직소득세는 별도입니다.</p>""",
     """function calc(){const sd=new Date(s.value),ed=new Date(e.value);const days=Math.round((ed-sd)/864e5);
if(days<365){r.innerHTML='재직일수 '+days+'일: <span class="red">1년 미만이라 법정 퇴직금 대상이 아닙니다.</span>';r.style.display='block';return;}
const b=new Date(ed);b.setMonth(b.getMonth()-3);const d3=Math.round((ed-b)/864e5);
const tot=+p3.value+(+bo.value)*3/12+(+al.value)*3/12;const avg=tot/d3;const sev=avg*30*days/365;
r.innerHTML=`재직일수: ${days.toLocaleString()}일<br>3개월 일수: ${d3}일<br>1일 평균임금: ${won(avg)}<br>예상 퇴직금(세전): <b>${won(sev)}</b>`;r.style.display='block';}""")

# ---------- annual leave
page("annual-leave.html", "연차 계산기 (입사일 기준)",
     "입사일과 기준일로 근로기준법상 발생하는 연차휴가 일수를 계산합니다. 1년 미만 월차 포함.",
     """<h1>연차 계산기</h1>
<div class="card">
<label>입사일</label><input id="s" type="date" value="2024-03-04">
<label>기준일</label><input id="e" type="date" value="2027-01-01">
<button onclick="calc()">계산하기</button><div class="result" id="r"></div></div>
<h2>연차가 생기는 규칙 (근로기준법 제60조)</h2>
<table><tr><th>근속</th><th>연차</th></tr><tr><td>1년 미만</td><td>1개월 개근마다 1일, 최대 11일</td></tr>
<tr><td>1년 (출근율 80% 이상)</td><td>15일</td></tr><tr><td>3년 이상</td><td>최초 1년을 넘는 2년마다 1일 가산</td></tr><tr><td>상한</td><td>25일</td></tr></table>
<p>상시 5인 미만 사업장은 연차 규정이 적용되지 않습니다. 이 계산기는 입사일 기준이며, 회사가 회계연도 기준으로 운영하면 일수가 달라질 수 있습니다.</p>""",
     """function calc(){const sd=new Date(s.value),ed=new Date(e.value);let m=(ed.getFullYear()-sd.getFullYear())*12+(ed.getMonth()-sd.getMonth());if(ed.getDate()<sd.getDate())m--;
const y=Math.floor(m/12);let t;if(y<1){t=`근속 ${m}개월: 지금까지 발생한 연차 <b>${Math.min(m,11)}일</b> (매월 개근 가정)`;}
else{const n=Math.min(25,15+Math.floor((y-1)/2));t=`근속 ${y}년 ${m%12}개월: 올해 발생 연차 <b>${n}일</b> (직전 1년 출근율 80% 이상 가정)`;}
r.innerHTML=t;r.style.display='block';}""")

# ---------- holidays 2027
HOL = [((1, 1), "신정"), ((2, 6), "설 연휴"), ((2, 7), "설날"), ((2, 8), "설 연휴"), ((2, 9), "대체공휴일(설날)"),
       ((3, 1), "3·1절"), ((5, 1), "노동절"), ((5, 3), "대체공휴일(노동절)"), ((5, 5), "어린이날"), ((5, 13), "부처님오신날"),
       ((6, 6), "현충일"), ((7, 17), "제헌절"), ((7, 19), "대체공휴일(제헌절)"), ((8, 15), "광복절"), ((8, 16), "대체공휴일(광복절)"),
       ((9, 14), "추석 연휴"), ((9, 15), "추석"), ((9, 16), "추석 연휴"), ((10, 3), "개천절"), ((10, 4), "대체공휴일(개천절)"),
       ((10, 9), "한글날"), ((10, 11), "대체공휴일(한글날)"), ((12, 25), "성탄절"), ((12, 27), "대체공휴일(성탄절)")]
WD = "월화수목금토일"
rows = "".join(f"<tr><td>{m}월 {d}일 ({WD[calendar.weekday(2027, m, d)]})</td><td>{n}</td></tr>" for (m, d), n in HOL)
page("holidays-2027.html", "2027년 공휴일·대체공휴일 총정리",
     "2027년 공휴일과 대체공휴일 날짜, 요일, 연휴를 한눈에 정리했습니다. 한국천문연구원 월력요항 기준.",
     f"""<h1>2027년 공휴일·대체공휴일</h1>
<p>2027년 빨간 날은 대체공휴일을 포함해 모두 {len(HOL)}일입니다. 주말과 겹치는 공휴일이 많아 대체공휴일이 7일 생깁니다.</p>
<div class="card"><table><tr><th>날짜</th><th>공휴일</th></tr>{rows}</table></div>
<h2>주요 연휴</h2>
<p>설 연휴는 2월 6일(토)부터 9일(화)까지 4일, 추석 연휴는 9월 14일(화)부터 16일(목)까지 3일입니다. 9월 13일(월) 하루 연차를 쓰면 9월 11일(토)부터 16일까지 6일을 쉴 수 있습니다.</p>
<p class="note">출처: <a href="https://astro.kasi.re.kr/kor/life/post/calendarData?year=2027">한국천문연구원 달력자료</a>(우주항공청 월력요항). 노동절·제헌절의 공휴일 적용은 관련 법령 개정에 따른 것으로, 민간 기업 적용 여부는 회사 규정을 확인하세요.</p>""")

# ---------- about / privacy / contact
page("about.html", "소개", f"{SITE} 소개",
     f"""<h1>{SITE} 소개</h1><p>{SITE}은 근로·세금·날짜처럼 자주 찾지만 계산이 번거로운 숫자를 쉽게 확인할 수 있도록 만든 무료 계산기 모음입니다.</p>
<p>모든 계산은 이용자의 브라우저 안에서만 이뤄지며, 입력한 값은 서버로 전송하거나 저장하지 않습니다. 계산 기준은 법령과 공공기관 자료를 확인해 반영하고, 페이지마다 최종 확인일을 표시합니다.</p>
<p>콘텐츠 작성과 계산 로직 구현에 AI(Claude)의 도움을 받았으며, 운영자가 기준을 검토해 게시합니다.</p>""")
page("privacy.html", "개인정보처리방침", "개인정보처리방침",
     f"""<h1>개인정보처리방침</h1>
<p>{SITE}(이하 사이트)은 회원가입이 없으며, 계산기에 입력한 값은 이용자의 브라우저에서만 처리되고 수집하지 않습니다.</p>
<h2>광고와 쿠키</h2><p>사이트는 Google AdSense 광고를 게재할 수 있습니다. Google을 포함한 제3자 광고 사업자는 쿠키를 사용해 이용자의 이전 방문 기록을 바탕으로 광고를 게재할 수 있습니다. 이용자는 <a href="https://adssettings.google.com">Google 광고 설정</a>에서 맞춤 광고를 해제할 수 있으며, 자세한 내용은 <a href="https://policies.google.com/technologies/ads">Google 광고 정책</a>에서 확인할 수 있습니다.</p>
<h2>접속 기록</h2><p>호스팅 서비스와 방문 통계 도구가 IP 주소, 브라우저 종류, 방문 시각 같은 접속 기록을 자동으로 남길 수 있으며, 이는 서비스 운영과 보안 목적에만 쓰입니다.</p>
<h2>문의</h2><p>개인정보 관련 문의는 <a href="contact.html">문의 페이지</a>를 이용해 주세요.</p><p>시행일: 2026년 12월 13일</p>""")
page("contact.html", "문의", "문의",
     f"""<h1>문의</h1><p>계산 오류 제보, 추가했으면 하는 계산기 제안은 아래 이메일로 보내주세요. 확인 후 반영 여부를 알려드립니다.</p>
<p>이메일: <b>ssagagi83@gmail.com</b></p>""")

# ---------- minimum wage table
def mw_rows():
    out=""
    for h in [10,15,20,25,30,35,40]:
        hh = 0 if h<15 else min(h,40)/40*8
        mh = round((h+hh)*365/7/12)
        out += f"<tr><td>{h}시간</td><td>{mh}시간</td><td>{mh*10320:,}원</td><td>{mh*10700:,}원</td></tr>"
    return out
page("minimum-wage-2027.html", "2027 최저임금 월급표 (시급 10,700원)",
     "2027년 최저시급 10,700원 기준 주 근무시간별 월급표. 2026년 10,320원과 비교.",
     f"""<h1>2027 최저임금 월급표</h1>
<p>2027년 최저임금은 시간급 10,700원으로 2026년(10,320원)보다 380원, 3.7% 올랐습니다. 주 40시간 근무자의 월 환산액은 2,236,300원입니다(월 209시간, 주휴 포함).</p>
<div class="card"><table><tr><th>주 근무시간</th><th>월 환산시간</th><th>2026 월급</th><th>2027 월급</th></tr>{mw_rows()}</table>
<p class="note">주 15시간 이상은 주휴시간을 포함했습니다. 월 환산시간 = (주 근무시간 + 주휴시간) × 365 ÷ 7 ÷ 12를 반올림한 값입니다. 세금·4대보험 공제 전 금액입니다.</p></div>
<h2>최저임금 적용 기간과 주의할 점</h2>
<p>2027년 최저임금은 2027년 1월 1일부터 12월 31일까지 모든 사업장에 적용됩니다. 수습 3개월 이내(1년 이상 계약, 단순노무 제외)는 90%까지 감액할 수 있습니다. 식대·교통비 같은 복리후생비 일부는 최저임금 계산에 포함됩니다.</p>
<p>주휴수당만 따로 계산하려면 <a href="weekly-holiday-pay.html">주휴수당 계산기</a>를 이용하세요.</p>
<p class="note">출처: 고용노동부 2027년 적용 최저임금 고시(2026년 8월).</p>""")

# ---------- age
page("age.html", "만 나이 계산기", "생년월일과 기준일로 만 나이, 연 나이, 띠를 계산합니다. 2023년 만 나이 통일법 반영.",
     """<h1>만 나이 계산기</h1>
<div class="card"><label>생년월일</label><input id="b" type="date" value="1990-05-15">
<label>기준일</label><input id="e" type="date" value="2027-01-01">
<button onclick="calc()">계산하기</button><div class="result" id="r"></div></div>
<h2>만 나이 기준</h2>
<p>2023년 6월 28일부터 민법과 행정기본법 개정으로 법령·계약·공문서의 나이는 특별한 규정이 없으면 만 나이로 셉니다. 만 나이는 태어난 날 0살에서 시작해 생일이 지날 때마다 1살씩 늘어납니다.</p>
<p>다만 청소년보호법(술·담배 구매), 병역법 등 일부 법률은 지금도 연 나이(현재 연도 − 출생 연도)를 사용합니다.</p>""",
     """function calc(){const bd=new Date(b.value),ed=new Date(e.value);let a=ed.getFullYear()-bd.getFullYear();
if(ed.getMonth()<bd.getMonth()||(ed.getMonth()===bd.getMonth()&&ed.getDate()<bd.getDate()))a--;
const z='원숭이,닭,개,돼지,쥐,소,호랑이,토끼,용,뱀,말,양'.split(',')[bd.getFullYear()%12];
r.innerHTML=`만 나이: <b>${a}세</b><br>연 나이: ${ed.getFullYear()-bd.getFullYear()}세<br>띠: ${z}띠 (양력 출생연도 기준)`;r.style.display='block';}""")

# ---------- dday
page("dday.html", "D-day·날짜 계산기", "두 날짜 사이 일수, 특정 날짜까지 남은 D-day, 오늘부터 N일 후 날짜를 계산합니다.",
     """<h1>D-day·날짜 계산기</h1>
<div class="card"><label>시작일</label><input id="a" type="date" value="2027-01-01">
<label>종료일</label><input id="z" type="date" value="2027-02-07">
<label>또는 시작일로부터 며칠 후? (선택)</label><input id="n" type="number" placeholder="예: 100">
<button onclick="calc()">계산하기</button><div class="result" id="r"></div></div>
<h2>사용 방법</h2>
<p>시작일과 종료일을 넣으면 두 날짜 사이의 일수와 D-day를 보여줍니다. 시작일을 1일째로 세는 방식(기념일 계산)과 그렇지 않은 방식을 함께 표시합니다. 며칠 후 칸에 숫자를 넣으면 그 날짜를 알려줍니다.</p>
<p>예: 2027년 1월 1일부터 2027년 설날(2월 7일)까지는 37일 남았습니다.</p>""",
     """function calc(){const A=new Date(a.value),Z=new Date(z.value);const d=Math.round((Z-A)/864e5);let t=`두 날짜 차이: <b>${d}일</b> (D-${d})<br>시작일 포함 일수: ${d+1}일`;
if(n.value){const x=new Date(A);x.setDate(x.getDate()+(+n.value));t+=`<br>${n.value}일 후: <b>${x.getFullYear()}년 ${x.getMonth()+1}월 ${x.getDate()}일</b>`;}
r.innerHTML=t;r.style.display='block';}""")

# ---------- leave pay
page("leave-pay.html", "연차수당 계산기 (미사용 연차 수당)",
     "시급이나 월급, 하루 근로시간, 못 쓴 연차 일수를 넣으면 미사용 연차수당을 계산합니다.",
     """<h1>연차수당 계산기</h1>
<div class="card">
<label>임금 형태</label><select id="tp"><option value="h">시급</option><option value="m">월급(통상임금)</option></select>
<label>금액 (원)</label><input id="amt" type="number" value="10700" min="0">
<label>월 소정근로시간 (월급일 때, 주 40시간이면 209)</label><input id="mh" type="number" value="209" min="1">
<label>1일 소정근로시간</label><input id="dh" type="number" value="8" min="1" max="8">
<label>못 쓴 연차 일수</label><input id="dd" type="number" value="5" min="0" step="0.5">
<button onclick="calc()">계산하기</button><div class="result" id="r"></div></div>
<h2>계산 방법</h2>
<p>연차수당 = 1일 통상임금 × 미사용 일수입니다. 1일 통상임금은 시간급 통상임금 × 1일 소정근로시간으로 구합니다. 월급제는 월 통상임금을 월 소정근로시간(주 40시간이면 209시간)으로 나눠 시간급을 먼저 구합니다.</p>
<table><tr><th>예시</th><th>1일 통상임금</th><th>5일분 연차수당</th></tr>
<tr><td>2027 최저시급 10,700원, 하루 8시간</td><td>85,600원</td><td>428,000원</td></tr>
<tr><td>월 통상임금 300만 원, 209시간, 하루 8시간</td><td>114,833원</td><td>574,163원</td></tr></table>
<p>통상임금에는 정기적·일률적으로 주는 기본급과 고정수당이 들어가고, 연장근로수당처럼 실제 일한 만큼 받는 돈은 빠집니다. 회사가 근로기준법 제61조의 사용촉진 절차를 지켰다면 수당 지급 의무가 없을 수 있습니다. 자세한 내용은 <a href="unused-annual-leave-pay.html">미사용 연차수당 가이드</a>를, 연차 일수는 <a href="annual-leave.html">연차 계산기</a>를 참고하세요.</p>""",
     """function leavePay(tp,amt,mh,dh,dd){const hr=tp==='m'?amt/mh:amt;const day=hr*dh;return{hr,day,pay:day*dd};}
function calc(){const o=leavePay(tp.value,+amt.value,+mh.value,+dh.value,+dd.value);
r.innerHTML=`시간급 통상임금: ${won(o.hr)}<br>1일 통상임금: ${won(o.day)}<br>연차수당(${dd.value}일): <b>${won(o.pay)}</b>`;r.style.display='block';}""")

# ---------- wage convert
page("wage-convert.html", "시급 월급 변환기 (주휴수당 포함 환산)",
     "주 근무시간을 기준으로 시급을 월급으로, 월급을 시급으로 바꿔 계산합니다. 주휴시간 포함 월 환산시간과 2027 최저임금 충족 여부를 함께 보여줍니다.",
     """<h1>시급 ↔ 월급 변환기</h1>
<div class="card">
<label>변환 방향</label><select id="md"><option value="h2m">시급 → 월급</option><option value="m2h">월급 → 시급</option></select>
<label>금액 (원)</label><input id="amt" type="number" value="10700" min="0">
<label>1주 소정근로시간 (시간, 법정 최대 40)</label><input id="wh" type="number" value="40" min="1" max="40">
<button onclick="calc()">계산하기</button><div class="result" id="r"></div></div>
<h2>계산 방법</h2>
<p>월 환산시간 = (1주 소정근로시간 + 주휴시간) × 365 ÷ 7 ÷ 12를 반올림한 값입니다. 주휴시간은 주 15시간 이상일 때 (주 근로시간 ÷ 40) × 8시간이고, 40시간 이상이면 8시간입니다. 그래서 주 40시간이면 209시간, 주 20시간이면 104시간이 됩니다.</p>
<table><tr><th>주 근무시간</th><th>월 환산시간</th><th>2027 최저임금 월급(10,700원)</th></tr>
<tr><td>40시간</td><td>209시간</td><td>2,236,300원</td></tr>
<tr><td>30시간</td><td>156시간</td><td>1,669,200원</td></tr>
<tr><td>20시간</td><td>104시간</td><td>1,112,800원</td></tr>
<tr><td>14시간(주휴 없음)</td><td>61시간</td><td>652,700원</td></tr></table>
<p>월급을 시급으로 바꿀 때는 연장·야간수당처럼 소정근로 외에 받는 돈은 빼고 넣으세요. 결과가 2027년 최저시급 10,700원보다 낮다면 <a href="minimum-wage-2027-guide.html">최저임금 정리</a>를 확인하세요. 주휴수당만 따로 보려면 <a href="weekly-holiday-pay.html">주휴수당 계산기</a>를 쓰세요.</p>""",
     """function monthHours(wh){wh=Math.min(wh,40);const hh=wh>=15?Math.min(wh,40)/40*8:0;return Math.round((wh+hh)*365/7/12);}
function convert(md,amt,wh){const mh=monthHours(wh);return md==='h2m'?{mh,hr:amt,mo:amt*mh}:{mh,hr:amt/mh,mo:amt};}
function calc(){const o=convert(md.value,+amt.value,+wh.value);const ok=o.hr>=10700;
r.innerHTML=`월 환산시간: ${o.mh}시간<br>시급: <b>${won(o.hr)}</b><br>월급: <b>${won(o.mo)}</b><br>2027 최저시급(10,700원) ${ok?'이상':'<b>미달</b>'}`;r.style.display='block';}""")

# ---------- posts
for p in POSTS:
    page(p["slug"], p["title"], p["desc"], f'<article><h1>{p["title"]}</h1><p class="note">작성일 {p["date"]}</p>{p["body"]}</article>')
page("guides.html", "생활·근로 가이드", "주휴수당, 퇴직금, 연차, 세금 등 생활·근로 정보를 정리한 가이드 목록입니다.",
     "<h1>가이드</h1><ul>" + "".join(f'<li><a href="{p["slug"]}">{p["title"]}</a> <small>{p["date"]}</small></li>' for p in POSTS) + "</ul>")

# ---------- static, sitemap, robots
shutil.copy(os.path.join(ROOT, "tools", "style.css"), os.path.join(OUT, "style.css"))
open(os.path.join(OUT, ".nojekyll"), "w").close()
today = datetime.date.today().isoformat()
urls = sorted(f for f in os.listdir(OUT) if f.endswith(".html"))
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        loc = SITE_URL + ("" if u == "index.html" else u)
        f.write(f"<url><loc>{loc}</loc><lastmod>{today}</lastmod></url>\n")
    f.write("</urlset>\n")
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n")
print("built", len(urls), "pages,", len(POSTS), "posts")
