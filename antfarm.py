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

if os.path.exists(FLAG_FILE):
    with open(FLAG_FILE, "r", encoding="utf-8") as f:
        flag_date = f.read().strip()
    if flag_date == today_str:
        print(f"✅ {today_str} 已推送，直接跳过")
        exit(0)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.duotegame.com/"
}
try:
    resp = requests.get(WEB_URL, headers=headers, timeout=20, allow_redirects=True)
    resp.raise_for_status()
    print("HTTP 状态码：", resp.status_code)
    print("最终跳转地址：", resp.url)
except Exception as e:
    print(f"❌ 网页请求失败：{e}")
    exit(1)

soup = BeautifulSoup(resp.text, "html.parser")
raw_text = soup.get_text()
# 打印全部文本，用来确认拿到的内容
print("===== FULL TEXT DEBUG =====")
print(raw_text)

# 先收集所有日期块
date_pattern = re.compile(r"(\d{1,2}月\d{1,2}日)：")
all_date_pos = []
for m in date_pattern.finditer(raw_text):
    all_date_pos.append((m.group(1), m.start()))

# 按日期分割段落
blocks = []
for i in range(len(all_date_pos)):
    d, pos = all_date_pos[i]
    if i + 1 < len(all_date_pos):
        next_pos = all_date_pos[i+1][1]
        block = raw_text[pos:next_pos]
    else:
        block = raw_text[pos:]
    blocks.append((d, block.strip()))

today_blocks = [b for d, b in blocks if d == md_str]
if len(today_blocks) < 2:
    print(f"⚠️ 没有找到 {md_str} 的两条，今日块数量：{len(today_blocks)}")
    exit(1)

# 分别提取两条
def parse_block(text):
    q = ""
    a = ""
    exp = ""
    m_q = re.search(r"：(.*?)答案\s*：", text, re.S)
    m_a = re.search(r"答案\s*：(.*?)解析\s*：", text, re.S)
    m_exp = re.search(r"解析\s*：(.*)", text, re.S)
    if m_q:
        q = m_q.group(1).strip()
    if m_a:
        a = m_a.group(1).strip()
    if m_exp:
        exp = m_exp.group(1).strip()
    return q, a, exp

q1, a1, exp1 = parse_block(today_blocks[0])
q2, a2, exp2 = parse_block(today_blocks[1])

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
        print(f"❌ 推送异常：{e}")
        exit(1)

with open(FLAG_FILE, "w", encoding="utf-8") as f:
    f.write(today_str)
print("flag.txt 写入完成")
