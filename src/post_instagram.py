"""Instagram にカルーセル投稿（日盤・月盤・年盤の3枚）する。
使い方: python src/post_instagram.py output/YYYY/MM/DD/meta.json
必要な環境変数:
  IG_USER_ID       Instagram のユーザーID
  IG_ACCESS_TOKEN  アクセストークン
  IMAGE_BASE_URL   画像を公開しているURLの先頭（例: https://raw.githubusercontent.com/ユーザー名/リポジトリ名/コミットID/）
  IG_API_HOST      省略時 graph.instagram.com（Facebookログイン方式なら graph.facebook.com）
"""
import sys, os, json, time, urllib.request, urllib.parse

HOST = os.environ.get("IG_API_HOST", "graph.instagram.com")
VER = "v21.0"
UID = os.environ["IG_USER_ID"]; TOKEN = os.environ["IG_ACCESS_TOKEN"]

def call(method, path, **params):
    params["access_token"] = TOKEN
    url = f"https://{HOST}/{VER}/{path}"
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Instagram API エラー {e.code}: {e.read().decode()}")

def wait_ready(cid):
    for _ in range(30):
        st = call("GET", cid, fields="status_code").get("status_code")
        if st == "FINISHED": return
        if st == "ERROR": sys.exit(f"メディアの準備に失敗しました: {cid}")
        time.sleep(5)
    sys.exit("メディアの準備がタイムアウトしました")

def main():
    meta = json.load(open(sys.argv[1], encoding="utf-8"))
    if not meta.get("instagram"):
        print("今日は Instagram の投稿日ではありません"); return
    base = os.environ["IMAGE_BASE_URL"].rstrip("/") + "/"
    children = []
    for f in meta["files"]:
        r = call("POST", f"{UID}/media", image_url=base + f, is_carousel_item="true")
        wait_ready(r["id"]); children.append(r["id"])
    car = call("POST", f"{UID}/media", media_type="CAROUSEL", children=",".join(children), caption=meta["caption"])
    wait_ready(car["id"])
    pub = call("POST", f"{UID}/media_publish", creation_id=car["id"])
    print("投稿しました:", pub)

if __name__ == "__main__":
    main()
