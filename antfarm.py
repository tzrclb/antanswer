import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import os

WEB_URL = "https://www.duotegame.com/mgl/25944.html"
WEBHOOK = os.getenv("WECOM_WEBHOOK_KEY", "")
FLAG_FILE = "flag.txt"

now = datetime.now()
today_str = now.strftime("%Y-%m-%d")
month = now.month
day = now.day
md_str = f"{month}月{day}日"

# 防重复判断
if os.path.exists(FLAG_FILE):
    with open(FLAG_FILE, "r", encoding="utf-8") as f:
        flag_date = f.read().strip()
    if flag_date == today_str:
        print(f"✅ {today_str} 已推送，直接跳过")
        exit(0)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
try:
    resp = requests.get(WEB_URL, headers=headers, timeout=15)
    resp.raise_for_status()
except Exception as e:
    print(f"❌ 网页请求失败：{e}")
    exit(1)

soup = BeautifulSoup(resp.text, "html.parser")
raw_text = soup.get_text()

# 宽松正则，允许中间任意空白
pattern = re.compile(
    r"(\d{1,2}月\d{1,2}日)\s*：\s*(.*?)答案\s*：\s*(.*?)解析\s*：\s*(.*?)(?=\d{1,2}月\d{1,2}日|$)",
    re.S
)
items = pattern.findall(raw_text)
print("DEBUG 全部匹配项：", items)

today_items = [x for x in items if x[0] == md_str]
if len(today_items) < 2:
    print(f"⚠️ 没有找到 {md_str} 的两条题目，当前抓到数量：{len(today_items)}")
    exit(1)

q1, a1, exp1 = today_items[0][1].strip(), today_items[0][2].strip(), today_items[0][3].strip()
q2, a2, exp2 = today_items[1][1].strip(), today_items[1][2].strip(), today_items[1][3].strip()

content = (
    f"【蚂蚁庄园 {today_str}】\n"
    f"① {q1}\n答案：{a1}\n解析：{exp1}\n\n"
    f"② {q2}\n答案：{a2}\n解析：{exp2}"
)
print(content)

if WEBHOOK:
    payload = {"msgtype": "text", "text": {"content": content}}
    try:
        r = requests.post(WEBHOOK, json=payload, timeout=10)
        print("推送返回：", r.json())
    except Exception as e:
        print(f"❌ 推送接口异常：{e}")
        exit(1)

# 推送成功才写标记
with open(FLAG_FILE, "w", encoding="utf-8") as f:
    f.write(today_str)
print("flag.txt 本地写入完成")
