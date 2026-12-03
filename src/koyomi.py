"""暦の計算：二十四節気（12節）・干支・九星（年盤・月盤・日盤）"""
import math, datetime as dt
from functools import lru_cache

JST = dt.timezone(dt.timedelta(hours=9))
KAN = "甲乙丙丁戊己庚辛壬癸"
SHI = "子丑寅卯辰巳午未申酉戌亥"
STAR = ["", "一白水星", "二黒土星", "三碧木星", "四緑木星", "五黄土星", "六白金星", "七赤金星", "八白土星", "九紫火星"]
# 月の節（寅月=立春 から順に）と太陽黄経
SETSU = [("立春",315),("啓蟄",345),("清明",15),("立夏",45),("芒種",75),("小暑",105),
         ("立秋",135),("白露",165),("寒露",195),("立冬",225),("大雪",255),("小寒",285)]

def _sun_lon(jd_tt):
    """太陽の視黄経（度）。Meeus の略算式、誤差およそ0.01度"""
    T = (jd_tt - 2451545.0) / 36525
    L0 = 280.46646 + 36000.76983*T + 0.0003032*T*T
    M = math.radians(357.52911 + 35999.05029*T - 0.0001537*T*T)
    C = ((1.914602 - 0.004817*T - 0.000014*T*T)*math.sin(M)
         + (0.019993 - 0.000101*T)*math.sin(2*M) + 0.000289*math.sin(3*M))
    om = math.radians(125.04 - 1934.136*T)
    return (L0 + C - 0.00569 - 0.00478*math.sin(om)) % 360

def _jd(t):  # aware datetime -> JD(TT)
    u = t.astimezone(dt.timezone.utc)
    return 2440587.5 + u.timestamp()/86400 + 69.2/86400

@lru_cache(None)
def solar_term(year, lon):
    """year 年の中で太陽黄経が lon 度になる日時（JST）"""
    approx = dt.datetime(year, 1, 1, tzinfo=JST) + dt.timedelta(days=((lon - 280) % 360) * 365.2422/360)
    lo, hi = approx - dt.timedelta(days=10), approx + dt.timedelta(days=10)
    diff = lambda t: (_sun_lon(_jd(t)) - lon + 180) % 360 - 180
    for _ in range(60):
        mid = lo + (hi - lo)/2
        if diff(mid) < 0: lo = mid
        else: hi = mid
    return lo

@lru_cache(None)
def setsu_list(y):
    """気学の y 年（立春〜翌年小寒）の12節： [(名前, JSTの日付, 月インデックス)]"""
    out = []
    for m, (name, lon) in enumerate(SETSU):
        yy = y + 1 if name == "小寒" else y
        out.append((name, solar_term(yy, lon).date(), m))
    return out

def month_info(d):
    """d の属する（気学の年, 月インデックス 寅=0, 節名, 開始日, 次の節名, 次の節の日）"""
    all_ = []
    for y in (d.year - 2, d.year - 1, d.year, d.year + 1):
        all_ += [(y, *s) for s in setsu_list(y)]
    all_.sort(key=lambda x: x[2])
    for i, (y, name, start, m) in enumerate(all_):
        if start <= d < all_[i+1][2]:
            return y, m, name, start, all_[i+1][1], all_[i+1][2]

def kanshi(i): return KAN[i % 10] + SHI[i % 12]

def day_kanshi_idx(d):  # 2000-01-01 = 戊午(54)
    return (54 + (d - dt.date(2000, 1, 1)).days) % 60

def _nearest_kasshi(d):
    i = day_kanshi_idx(d)
    back = d - dt.timedelta(days=i); fwd = back + dt.timedelta(days=60)
    return back if (d - back) <= (fwd - d) else fwd

def day_star(d):
    """日盤の中宮星。夏至・冬至に最も近い甲子日から陰遁・陽遁を切り替える"""
    starts = []
    for y in (d.year - 1, d.year):
        starts.append((_nearest_kasshi(solar_term(y, 90).date()), "陰"))
        starts.append((_nearest_kasshi(solar_term(y, 270).date()), "陽"))
    s, t = max(x for x in starts if x[0] <= d)
    n = (d - s).days
    return ((n % 9) + 1 if t == "陽" else 9 - (n % 9)), t

def year_star(y): return (11 - y % 9) % 9 or 9

def month_star(y, m):
    yb = SHI[(y - 4) % 12]
    start = 8 if yb in "子午卯酉" else 5 if yb in "辰戌丑未" else 2
    return ((start - m - 1) % 9) + 1

def info(d):
    """d（JSTの日付）の年盤・月盤・日盤の情報"""
    y, m, sname, sstart, nname, nstart = month_info(d)
    yi = (y - 4) % 60
    mstem = ((yi % 5) * 2 + 2 + m) % 10
    mbranch = (2 + m) % 12
    di = day_kanshi_idx(d); ds, ton = day_star(d)
    risshun = setsu_list(y)[0][1]
    return dict(
        date=d,
        year=dict(y=y, kanshi=kanshi(yi), branch=SHI[yi % 12], star=year_star(y), start=risshun,
                  end=setsu_list(y + 1)[0][1] - dt.timedelta(days=1)),
        month=dict(kanshi=KAN[mstem] + SHI[mbranch], branch=SHI[mbranch], star=month_star(y, m),
                   setsu=sname, start=sstart, end=nstart - dt.timedelta(days=1), next_setsu=nname, next_start=nstart),
        day=dict(kanshi=kanshi(di), branch=SHI[di % 12], star=ds, ton=ton),
    )

def instagram_day(d):
    """節入りの前日・当日・翌日なら ('前日'|'当日'|'翌日', 節名, 節入り日) を返す"""
    for off, label in ((1, "前日"), (0, "当日"), (-1, "翌日")):
        t = d + dt.timedelta(days=off)
        y, m, name, start, *_ = month_info(t)
        if start == t:
            return label, name, start
    return None

if __name__ == "__main__":
    for y in (2026, 2027):
        print(y, [(n, s.isoformat()) for n, s, _ in setsu_list(y)])
    print("夏至2026", solar_term(2026, 90), "冬至2026", solar_term(2026, 270))
    print(info(dt.date(2026, 12, 3)))
