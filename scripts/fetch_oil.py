#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取全国各省成品油零售价，生成 oil.json（供工具箱 App 直接 fetch）。

数据来源：汽车之家油价页 https://www.autohome.com.cn/oil/ 内嵌的 __NEXT_DATA__
         （31 个省级行政区当日的 92#/95#/98# 汽油、0# 柴油最高零售价，约一天一更）

设计原则：
  - 只用 Python 标准库，GitHub Actions 无需装依赖；
  - 解析失败、省份数量异常一律非零退出，不覆盖旧 oil.json（App 继续显示上次成功的数据）；
  - 只有当「日期或价格」变化时才重写文件（updatedAt 表示数据最近一次变化的时间），
    避免每天重复提交无意义的 commit。

用法：
  python3 scripts/fetch_oil.py            # 抓取并写入 oil.json（无变化则不写）
  python3 scripts/fetch_oil.py --dry-run  # 只打印结果，不写文件
  python3 scripts/fetch_oil.py --force    # 即使无变化也重写（刷新 updatedAt）
"""
import datetime
import json
import os
import re
import sys
import urllib.request

SRC_URL = "https://www.autohome.com.cn/oil/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "oil.json")
UA = ("Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36")
MIN_PROVINCES = 28  # 正常 31 个；少太多说明页面改版或被拦截，宁可失败


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "ignore")


def num(row, key):
    v = row.get(key)
    if v is None:
        return None
    try:
        return round(float(v), 2)
    except (TypeError, ValueError):
        return None


def parse(html):
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        raise ValueError("页面里没有找到 __NEXT_DATA__（可能改版）")
    data = json.loads(m.group(1))
    info = data["props"]["pageProps"]["baseData"]["oilPriceInfo"]
    rows = info["oilPrices"]
    prices, dates = [], []
    for r in rows:
        name = str(r.get("provinceName") or "").strip()
        if not name:
            continue
        prices.append({
            "province": name,
            "p92": num(r, "oilPrice92"),
            "p95": num(r, "oilPrice95"),
            "p98": num(r, "oilPrice98"),
            "p0": num(r, "oilPrice0"),
        })
        d = str(r.get("dateTime") or "").strip()
        if d:
            dates.append(d)
    if len(prices) < MIN_PROVINCES:
        raise ValueError("省份数量异常：%d（期望 >= %d）" % (len(prices), MIN_PROVINCES))
    valid = sum(1 for p in prices if p["p92"] and p["p95"] and p["p0"])
    if valid < MIN_PROVINCES:
        raise ValueError("有效价格行数异常：%d" % valid)
    date = max(dates) if dates else ""
    return prices, date


def unchanged(old, date, prices):
    return (isinstance(old, dict) and old.get("date") == date
            and old.get("prices") == prices)


def main():
    dry = "--dry-run" in sys.argv
    force = "--force" in sys.argv
    tz = datetime.timezone(datetime.timedelta(hours=8))
    now = datetime.datetime.now(tz)

    html = fetch(SRC_URL)
    prices, date = parse(html)

    doc = {
        "updatedAt": now.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
        "source": "汽车之家油价",
        "sourceUrl": "https://www.autohome.com.cn/oil/",
        "date": date,
        "unit": "元/升",
        "note": "各省最高零售价参考，实际以加油站挂牌为准",
        "prices": prices,
    }
    text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"

    if dry:
        print("provinces=%d date=%s bytes=%d" % (len(prices), date, len(text.encode("utf-8"))))
        print(text[:420] + " ...")
        return

    old = None
    if os.path.exists(OUT):
        try:
            with open(OUT, "r", encoding="utf-8") as f:
                old = json.load(f)
        except Exception:
            old = None

    if not force and unchanged(old, date, prices):
        print("oil.json 无变化（date=%s），跳过写入" % date)
        return

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("已写入 %s：%d 个省份，数据日期 %s" % (OUT, len(prices), date))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa
        print("[fetch_oil] FAILED:", e, file=sys.stderr)
        sys.exit(1)
