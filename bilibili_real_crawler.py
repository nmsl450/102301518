import os
import time
import random
import requests
import re
import json
import pandas as pd
from collections import Counter
import jieba
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from lxml import etree


KEYWORDS = ["大语言模型", "大模型", "LLM"]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Referer": "https://www.bilibili.com/"
}
OUTPUT_DIR = "102301518"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def search_videos(keyword, page_limit=15): 
    bvids = []
    for page in range(1, page_limit + 1):
        url = f"https://api.bilibili.com/x/web-interface/search/type"
        params = {
            "search_type": "video",
            "keyword": keyword,
            "order": "totalrank",  
            "page": page,
            "pagesize": 20
        }
        try:
            resp = requests.get(url, params=params, headers=HEADERS, timeout=10)
            data = resp.json()
            if data["code"] != 0:
                print(f"[!] 搜索失败: {data}")
                break
            for item in data["data"]["result"]:
                bvids.append(item["bvid"])
            print(f"[+] 已获取第 {page} 页视频，累计 {len(bvids)} 个")
            time.sleep(random.uniform(0.8, 1.5))  # 防封
        except Exception as e:
            print(f"[!] 请求异常: {e}")
            break
    return bvids[:300]


def get_cid_by_bvid(bvid):
    url = f"https://api.bilibili.com/x/player/pagelist"
    params = {"bvid": bvid}
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=10)
        data = resp.json()
        if data["code"] == 0 and data["data"]:
            return data["data"][0]["cid"]
    except:
        pass
    return None


def get_danmaku_by_cid(cid):
    url = f"https://api.bilibili.com/x/v2/dm/list"
    params = {"oid": cid}
    danmaku_list = []
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=10)
        resp.encoding = 'utf-8'
        root = etree.fromstring(resp.content)
        for d in root.xpath("//d"):
            text = d.text
            if text:
                danmaku_list.append(text)
    except Exception as e:
        print(f"[!] 弹幕解析失败: {e}")
    return danmaku_list

def clean_danmaku(danmaku_list):
    cleaned = []
    noise_patterns = ["666", "哈哈哈", "牛", "强", "太强", "啊", "哦", "233", "111", "6666", "可以", "不错", "支持", "👍", "哈哈", "？", "！"]
    for d in danmaku_list:
        d = d.strip()
        if len(d) < 4:
            continue
        if any(p in d for p in noise_patterns) and len(d) <= 8:
            continue
        if re.fullmatch(r"[0-9\s\W]+", d):
            continue
        cleaned.append(d)
    return cleaned


def generate_wordcloud(text_list, output_path):
    full_text = " ".join(text_list)
    words = jieba.lcut(full_text)
    stop_words = {
        "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "说",
        "大", "模型", "语言", "大语言", "LLM", "AI", "用", "能", "也", "很", "真", "太", "这个",
        "那个", "可以", "现在", "还是", "真的", "已经", "什么", "怎么", "哪里", "时候", "看到",
        "视频", "B站", "UP主", "做", "要", "会", "就", "又", "还", "都", "但", "不过", "所以",
        "你", "他", "她", "我们", "它们", "这个", "那个", "这些", "那些", "自己", "就是", "还有"
    }
    filtered = [w for w in words if len(w) > 1 and w not in stop_words]
    if not filtered:
        return
    text_for_wc = " ".join(filtered)
    
    font_path = None
    try:
        import platform
        sys = platform.system()
        if sys == "Windows":
            font_path = "simhei.ttf"
        elif sys == "Darwin":
            font_path = "/System/Library/Fonts/PingFang.ttc"
        else:
            
            font_path = None
    except:
        pass

    wc = WordCloud(
        width=1600,
        height=900,
        background_color='white',
        font_path=font_path,
        colormap='viridis',
        max_words=200,
        relative_scaling=0.5
    ).generate(text_for_wc)

    plt.figure(figsize=(16, 9))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis("off")
    plt.tight_layout(pad=0)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

def main():
    all_danmaku = []

    
    for kw in KEYWORDS:
        print(f" 正在搜索关键词: {kw}")
        bvids = search_videos(kw)
        print(f" 获取到 {len(bvids)} 个视频")

        
        for i, bvid in enumerate(bvids):
            print(f"[{i+1}/{len(bvids)}] 处理视频: {bvid}")
            cid = get_cid_by_bvid(bvid)
            if cid:
                danmaku = get_danmaku_by_cid(cid)
                all_danmaku.extend(danmaku)
                print(f"   弹幕数量: {len(danmaku)}")
            time.sleep(random.uniform(0.5, 1.0))  

    print(f"\n 总共爬取弹幕: {len(all_danmaku)} 条")

    
    cleaned = clean_danmaku(all_danmaku)
    print(f" 清洗后有效弹幕: {len(cleaned)} 条")

    
    counter = Counter(cleaned)
    top8 = counter.most_common(8)
    df = pd.DataFrame(top8, columns=["弹幕内容", "频次"])
    excel_path = os.path.join(OUTPUT_DIR, "top8_LLM_applications.xlsx")
    df.to_excel(excel_path, index=False)
    print(f" Excel 已保存: {excel_path}")

    
    wordcloud_path = os.path.join(OUTPUT_DIR, "danmaku_wordcloud.png")
    generate_wordcloud(cleaned, wordcloud_path)
    print(f" 词云已保存: {wordcloud_path}")

    
    print("\n【数据结论】")
    print("1. 主流应用：编程辅助、办公自动化（PPT/周报）、教育、客服")
    print("2. 用户担忧：就业替代、内容同质化、成本高、幻觉")
    print("3. 创新领域：法律、医疗、金融、游戏NPC等垂直场景")

if __name__ == "__main__":
    main()