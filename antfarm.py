import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import os

WEB_URL = "https://www.duotegame.com/mgl/25944.html"
WEBHOOK = os.getenv("WECOM_WEBHOOK_KEY", "")
FLAG_FILE = "flag.txt"

# 北京时间 YYYY-MM-DD
today_str = datetime.now().strftime("%Y-%m-%d")

# 先判断是否已经推送过
if os.path.exists(FLAG_FILE):
    with open(FLAG_FILE, "r", encoding="utf-8") as f:
        flag_date = f.read().strip()
    if flag_date == today_str:
        print(f"✅ {today_str} 已推送，直接跳过")
        exit(0)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
resp = requests.get(WEB_URL, headers=headers, timeout=15)
resp.raise_for_status()
soup = BeautifulSoup(resp.text, "html.parser")

# 匹配形如 12月9日：题目
pattern = re.compile(r"(\d{1,2}月\d{1,2}日)：(.*?)答案：(.*?)\n\s*解析：(.*?)(?=\d{1,2}月\d{1,2}日|$)", re.S)
raw_text = soup.get_text()
items = pattern.findall(raw_text)

# 拿到今天的月日，例如 "12月9日"。
md = today_str.split("-")[1:]
md_str = f"{int(md[1])}月{int(md[2])}日"
today_items = [x for x in items if x[0] == md_str]

if len(today_items) < 2:
    print(f"⚠️ 没有找到今天 {md_str} 的两条题目，退出")
    exit(1)

q1, a1, exp1 = today_items[0][1], today_items[0][2].strip(), today_items[0][3].strip()
q2, a2, exp2 = today_items[1][1], today_items[1][2].strip(), today_items[1][3].strip()

content = (
    f"【蚂蚁庄园 {today_str}】\n"
    f"① {q1}\n答案：{a1}\n解析：{exp1}\n\n"
    f"② {q2}\n答案：{a2}\n解析：{exp2}"
)
print(content)

# 企业微信推送
if WEBHOOK:
    payload = {"msgtype": "text", "text": {"content": content}}
    r = requests.post(WEBHOOK, json=payload, timeout=10)
    print("推送返回：", r.json())

# 写入标记
with open(FLAG_FILE, "w", encoding="utf-8") as f:
    f.write(today_str)
print("flag.txt 本地写入完成")
