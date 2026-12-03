"""毎日の盤画像を作る。使い方: python src/main.py [YYYY-MM-DD]（省略時は日本時間の今日）"""
import sys, os, json, subprocess, datetime as dt, pathlib
sys.path.insert(0, os.path.dirname(__file__))
from koyomi import info, instagram_day, STAR, JST
from cards import make_cards, DJP, board

ROOT = pathlib.Path(__file__).resolve().parent.parent
WD = "月火水木金土日"

def caption(i, ig):
    d = i["date"]; Y, M, D = i["year"], i["month"], i["day"]
    def bad(c, b):
        _, g, a, h = board(c, b); j = lambda x: DJP[x] if x else "なし"
        return f"五黄殺 {j(g)}／暗剣殺 {j(a)}／破 {j(h)}"
    label, name, start = ig
    head = {"前日": f"明日{start.month}月{start.day}日は「{name}」の節入り。月盤が切り替わります🌙",
            "当日": f"今日は「{name}」の節入り。今日から新しい月盤です🌙",
            "翌日": f"昨日「{name}」の節入りを迎え、新しい月に入りました🌙"}[label]
    return f"""✦ 九星氣学 ✦ {d.month}月{d.day}日（{WD[d.weekday()]}）

{head}

📅 日盤｜{D['kanshi']}日・中宮 {STAR[D['star']]}
　避けたい方位：{bad(D['star'], D['branch'])}

🌙 月盤｜{M['kanshi']}月・中宮 {STAR[M['star']]}（{M['start'].month}/{M['start'].day}〜{M['end'].month}/{M['end'].day}）
　避けたい方位：{bad(M['star'], M['branch'])}

🌏 年盤｜{Y['kanshi']}年・中宮 {STAR[Y['star']]}
　避けたい方位：{bad(Y['star'], Y['branch'])}

スワイプして日盤・月盤・年盤をチェックしてね ✨
※盤はすべて南が上です

#九星氣学 #九星気学 #今日の運勢 #日盤 #月盤 #年盤 #開運 #吉方位 #節入り #{name}"""

def main():
    d = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(JST).date()
    i = info(d)
    out = ROOT / "output" / f"{d:%Y}" / f"{d:%m}" / f"{d:%d}"
    build = ROOT / "build"; out.mkdir(parents=True, exist_ok=True); build.mkdir(exist_ok=True)
    fonts = (ROOT / "fonts" / "fonts.css").as_uri()
    for k, h in make_cards(i, fonts).items():
        (build / f"{k}.html").write_text(h, encoding="utf-8")
    subprocess.run(["node", str(ROOT / "src" / "shot.js"), str(build), str(out)], check=True)
    ig = instagram_day(d)
    meta = {"date": d.isoformat(), "instagram": bool(ig),
            "files": [f"output/{d:%Y}/{d:%m}/{d:%d}/{k}.jpg" for k in ("nichiban", "getsuban", "nenban")]}
    if ig:
        meta["caption"] = caption(i, ig)
        (out / "caption.txt").write_text(meta["caption"], encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as fp:
            fp.write(f"date={d.isoformat()}\ninstagram={'true' if ig else 'false'}\nmeta=output/{d:%Y}/{d:%m}/{d:%d}/meta.json\n")

if __name__ == "__main__":
    main()
