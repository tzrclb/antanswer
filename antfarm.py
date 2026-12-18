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
        print(f"✅ 脚本内判断：{today_str} 已推送，直接退出")
        exit(0)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9"
}

try:
    resp = requests.get(WEB_URL, headers=headers, timeout=20)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding
    html = resp.text
    if "�" in html:
        try:
            html = resp.content.decode("gbk")
        except Exception:
            html = resp.content.decode("gb2312")
except Exception as e:
    print(f"❌ 请求网页失败：{e}")
    exit(1)

soup = BeautifulSoup(html, "html.parser")
raw_text = soup.get_text()

pat = re.compile(
    r"(\d{1,2}月\d{1,2}日)：(.*?)答案\s*：\s*(.*?)解析\s*：\s*(.*?)(?=\d{1,2}月\d{1,2}日|$)",
    re.DOTALL
)
all_items = pat.findall(raw_text)
print(f"DEBUG：页面一共匹配到 {len(all_items)} 组问答")

today_list = [item for item in all_items if item[0] == md_str]
if len(today_list) < 2:
    print(f"⚠️ 未获取到【{md_str}】的2道题目，实际抓到:{len(today_list)}条，等待下一轮定时重试")
    exit(1)

_, q1, a1, exp1 = today_list[0]
_, q2, a2, exp2 = today_list[1]
q1 = q1.strip()
a1 = a1.strip()
exp1 = exp1.strip()
q2 = q2.strip()
a2 = a2.strip()
exp2 = exp2.strip()

# 美化后的消息
msg = (
    f"🐜【蚂蚁庄园tzrclb · {today_str}】\n"
    f"────────────────\n"
    f"❓ 题目①：{q1}\n"
    f"✅ 答案：{a1}\n"
    f"💡 解析：{exp1}\n\n"
    f"❓ 题目②：{q2}\n"
    f"✅ 答案：{a2}\n"
    f"💡 解析：{exp2}"
)

print("=====待推送消息=====")
print(msg)

if not WEBHOOK:
    print("❌ 环境变量 WECOM_WEBHOOK_KEY 未设置")
    exit(1)

try:
    r = requests.post(
        f"https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key={WEBHOOK}",
        json={"msgtype": "text", "text": {"content": msg}},
        timeout=15
    )
    print(f"企业微信返回：{r.json()}")
except Exception as e:
    print(f"❌企业微信推送异常:{e}")
    exit(1)

with open(FLAG_FILE, "w", encoding="utf-8") as f:
    f.write(today_str)
print("✅本地flag.txt写入完成，记录今日已推送")
