import requests
import hashlib
import os
import smtplib
from email.mime.text import MIMEText

BASE_URL = "https://jhomes.to-kousya.or.jp/"
TARGET_URL = "https://jhomes.to-kousya.or.jp/search/jkknet/service/akiyaJyoukenRefMobile"

# ===== セッション開始 =====
session = requests.Session()
headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)"
}

# ① トップページでCookie取得
session.get(BASE_URL, headers=headers)

# ② リファラー付きで本ページへ
headers["Referer"] = BASE_URL
response = session.get(TARGET_URL, headers=headers)

if response.status_code != 200:
    print("アクセス失敗:", response.status_code)
    exit()

content = response.text
new_hash = hashlib.md5(content.encode("utf-8")).hexdigest()

old_hash = None
if os.path.exists("hash.txt"):
    with open("hash.txt", "r") as f:
        old_hash = f.read()

if old_hash and old_hash != new_hash:
    print("更新検出 → メール送信")

    sender = os.environ["MAIL_ADDRESS"]
    password = os.environ["MAIL_PASSWORD"]
    receiver = os.environ["MAIL_ADDRESS"]

    msg = MIMEText("空き家ページが更新されました！")
    msg["Subject"] = "【更新通知】JKK空き家ページ"
    msg["From"] = sender
    msg["To"] = receiver

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.send_message(msg)

with open("hash.txt", "w") as f:
    f.write(new_hash)
