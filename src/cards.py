"""SNS向けの盤画像（HTML）を作る"""
import math
from koyomi import STAR, SHI, STAR as _S
DIR=["S","SW","W","NW","N","NE","E","SE"]  # 南を上にして時計回り
DJP={"S":"南","SW":"南西","W":"西","NW":"北西","N":"北","NE":"北東","E":"東","SE":"南東"}
OFF={"NW":1,"W":2,"NE":3,"S":4,"N":5,"SW":6,"E":7,"SE":8}
OPP={"S":"N","N":"S","E":"W","W":"E","NE":"SW","SW":"NE","NW":"SE","SE":"NW"}
BR={"子":"N","丑":"NE","寅":"NE","卯":"E","辰":"SE","巳":"SE","午":"S","未":"SW","申":"SW","酉":"W","戌":"NW","亥":"NW"}
BROPP={b:SHI[(SHI.index(b)+6)%12] for b in SHI}
def board(c, branch):
    pos={d:((c+OFF[d]-1)%9)+1 for d in OFF}
    goou=next((d for d in pos if pos[d]==5),None)
    anken=OPP[goou] if goou else None
    return pos,goou,anken,BR[BROPP[branch]]
COL={1:"#dbeafe",2:"#e7dfd6",3:"#bfe3f7",4:"#c9f0d6",5:"#fff1a8",6:"#f4f4f8",7:"#ffc9cf",8:"#fbf3e2",9:"#e3d3fb"}
TXT={1:"#3b5b8c",2:"#6b5847",3:"#2b6f99",4:"#2f8a55",5:"#9a7400",6:"#7a7a8c",7:"#c2485a",8:"#9a7a48",9:"#7a4bbf"}
def svg(c,branch):
    pos,goou,anken,ha=board(c,branch)
    R,r=280,98
    P=lambda rad,a:(300+rad*math.sin(math.radians(a)),300-rad*math.cos(math.radians(a)))
    s=['<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#b48ad6" flood-opacity=".35"/></filter>'
       '<radialGradient id="cg" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="'+COL[c]+'"/></radialGradient></defs>']
    R1,R2=R+6,R+46
    s.append(f'<circle cx="300" cy="300" r="{R2}" fill="#fff" filter="url(#sh)"/>')
    hb=BROPP[branch]
    for i in range(12):
        b=SHI[(6+i)%12]; a0,a1=i*30-15,i*30+15
        (x0,y0),(x1,y1),(x2,y2),(x3,y3)=P(R1,a0),P(R2,a0),P(R2,a1),P(R1,a1)
        hit=b==hb
        s.append(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f} A{R2},{R2} 0 0 1 {x2:.1f},{y2:.1f} L{x3:.1f},{y3:.1f} A{R1},{R1} 0 0 0 {x0:.1f},{y0:.1f}Z" fill="{"#ffd6e2" if hit else "#f3ecff"}" stroke="#fff" stroke-width="3"/>')
        lx,ly=P((R1+R2)/2,i*30)
        s.append(f'<text x="{lx:.1f}" y="{ly+8:.1f}" font-size="22" font-weight="700" text-anchor="middle" fill="{"#e2557a" if hit else "#8c7bb8"}">{b}</text>')
    for k,d in enumerate(DIR):
        half=15 if len(d)==1 else 30
        a0,a1=k*45-half,k*45+half
        n=pos[d]; bad=d in (goou,anken,ha)
        (x0,y0),(x1,y1),(x2,y2),(x3,y3)=P(r,a0),P(R,a0),P(R,a1),P(r,a1)
        s.append(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f} A{R},{R} 0 0 1 {x2:.1f},{y2:.1f} L{x3:.1f},{y3:.1f} A{r},{r} 0 0 0 {x0:.1f},{y0:.1f}Z" fill="{"#fff0f4" if bad else ("#fffefb" if half==30 else "#fbf8ff")}" stroke="#ead9f7" stroke-width="3"/>')
        cx,cy=P(146,k*45); lx,ly=P(254,k*45); tx,ty=P(214,k*45)
        if d in ('E','W'): tx,ty=P(228,k*45); ty+=36
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="35" fill="{COL[n]}" stroke="#fff" stroke-width="4"/>')
        s.append(f'<text x="{cx:.1f}" y="{cy+8:.1f}" font-size="23" font-weight="900" text-anchor="middle" fill="{TXT[n]}">{STAR[n][:2]}</text>')
        s.append(f'<text x="{lx:.1f}" y="{ly+7:.1f}" font-size="19" font-weight="700" text-anchor="middle" fill="#a596c4">{DJP[d]}</text>')
        tags=[t for t,dd in (("五黄殺",goou),("暗剣殺",anken),("破",ha)) if dd==d]
        if tags:
            t="・".join(tags); w=16*len(t)+18
            s.append(f'<rect x="{tx-w/2:.1f}" y="{ty-13:.1f}" width="{w}" height="26" rx="13" fill="#ff7a9c"/>')
            s.append(f'<text x="{tx:.1f}" y="{ty+6:.1f}" font-size="15" font-weight="700" text-anchor="middle" fill="#fff">{t}</text>')
    s.append(f'<circle cx="300" cy="300" r="{r-6}" fill="url(#cg)" stroke="#fff" stroke-width="5"/>')
    s.append(f'<text x="300" y="300" font-size="34" font-weight="900" text-anchor="middle" fill="{TXT[c]}">{STAR[c][:2]}</text>')
    s.append(f'<text x="300" y="330" font-size="17" font-weight="700" text-anchor="middle" fill="{TXT[c]}" letter-spacing="2">中宮</text>')
    return f'<svg viewBox="-50 -50 700 700" width="600" height="600">{"".join(s)}</svg>',(goou,anken,ha)
SPARK=[(40,120,22,"#ffb3c8"),(655,90,18,"#c7b3ff"),(80,520,14,"#a7e3d0"),(640,470,20,"#ffd59e"),(30,760,16,"#c7b3ff"),(675,700,14,"#ffb3c8"),(600,260,10,"#a7e3d0"),(115,300,10,"#ffd59e")]
def card(eng,title,date,sub,c,branch,note,tags,fonts):
    sv,(g,a,h)=svg(c,branch); j=lambda d:DJP[d] if d else "なし"
    sp="".join(f'<div class="sp" style="left:{x}px;top:{y}px;font-size:{z}px;color:{col}">✦</div>' for x,y,z,col in SPARK)
    return f'''<html><head><meta charset="utf-8"><link rel="stylesheet" href="{fonts}"><style>
*{{box-sizing:border-box}}body{{margin:0;font-family:"Zen Maru Gothic",sans-serif}}
.c{{position:relative;width:720px;height:900px;overflow:hidden;padding:34px 40px;display:flex;flex-direction:column;align-items:center;
background:radial-gradient(circle at 15% 10%,#ffe1ec 0,transparent 45%),radial-gradient(circle at 90% 25%,#e6dcff 0,transparent 45%),radial-gradient(circle at 20% 95%,#d6f5ec 0,transparent 45%),radial-gradient(circle at 95% 95%,#fff0d6 0,transparent 40%),#fdf9ff}}
.sp{{position:absolute;line-height:1}}
.pill{{font-size:15px;font-weight:700;letter-spacing:.25em;color:#fff;background:linear-gradient(90deg,#ff9ab6,#b79bff);padding:6px 18px;border-radius:99px}}
.eng{{font-family:Quicksand,sans-serif;font-weight:700;font-size:16px;letter-spacing:.35em;color:#b79bff;margin-top:12px}}
h1{{margin:2px 0 0;font-size:46px;font-weight:900;color:#5b4a86;letter-spacing:.05em}}
.date{{font-size:22px;font-weight:700;color:#7b6aa8;margin-top:2px}}
.sub{{margin-top:6px;font-size:17px;color:#9a8cc0;font-weight:500}}
.box{{margin-top:-6px;background:rgba(255,255,255,.75);border-radius:22px;padding:12px 18px;box-shadow:0 6px 20px rgba(180,138,214,.2);display:flex;align-items:center;gap:10px}}
.box b{{font-size:15px;color:#e2557a}} .chip{{font-size:15px;font-weight:700;color:#6b5a96;background:#f6f0ff;border-radius:99px;padding:5px 12px}}
.n{{margin-top:10px;font-size:12px;color:#b3a8cc}} .tag{{margin-top:4px;font-size:13px;color:#c39bd8;font-weight:700}}
</style></head><body><div class="c">{sp}
<div class="pill">九星氣学</div><div class="eng">{eng}</div><h1>{title}</h1><div class="date">{date}</div><div class="sub">{sub}</div>
{sv}
<div class="box"><b>⚠ 避けたい方位</b><span class="chip">五黄殺 {j(g)}</span><span class="chip">暗剣殺 {j(a)}</span><span class="chip">破 {j(h)}</span></div>
<div class="n">{note}　※南が上です</div><div class="tag">{tags}</div></div></body></html>'''

WD="月火水木金土日"
def f(d): return f"{d.month}/{d.day}"
def make_cards(i, fonts):
    d=i["date"]; Y=i["year"]; M=i["month"]; D=i["day"]
    reiwa=Y["y"]-2018
    return {
     "nichiban":card("DAILY","今日の日盤",f"{d.year}.{d.month}.{d.day} {['MON','TUE','WED','THU','FRI','SAT','SUN'][d.weekday()]}",
        f"{D['kanshi']}日 ・ 中宮 {STAR[D['star']]} ・ {D['ton']}遁",D["star"],D["branch"],
        "日盤の陰遁・陽遁は夏至・冬至に最も近い甲子日で切り替え","#九星氣学 #今日の運勢 #日盤 #開運",fonts),
     "getsuban":card("MONTHLY","今月の月盤",f"{M['start'].year}.{M['start'].month}.{M['start'].day} – {M['end'].month}.{M['end'].day}",
        f"{M['kanshi']}月 ・ 中宮 {STAR[M['star']]}",M["star"],M["branch"],
        f"{M['setsu']}から{M['next_setsu']}の前日までの盤です","#九星氣学 #今月の運勢 #月盤 #開運",fonts),
     "nenban":card("YEARLY","今年の年盤",f"{Y['y']}年（令和{reiwa}年）",
        f"{Y['kanshi']} ・ 中宮 {STAR[Y['star']]}",Y["star"],Y["branch"],
        f"立春（{f(Y['start'])}）から1年間の盤です",f"#九星氣学 #{Y['y']}年の運勢 #年盤 #開運",fonts),
    }
