# -*- coding: utf-8 -*-
"""
buyrawpeptide.com 自动收录引擎
从线上 sitemap 读取全部页面 URL,推送给 IndexNow (Bing/Yandex/IndexNow联盟)
让新页面的收录从"等爬虫几个月的碰运气"变成"主动通知,几小时到几天"

不碰站点文件、不碰服务器、不刷社交、不违反任何平台条款 —— 纯搜索引擎收录通知。
定时: 每周跑一次 (见 .github/workflows/promote_buyrawpeptide.yml)
"""
import re
import json
import sys
import urllib.request
import urllib.error

SITEMAP = "https://buyrawpeptide.com/sitemap.xml"
KEY = "ddf049d15a3142608f78f59258d31b5a"          # 站点根目录纯文本 key (nginx 精确 location 提供)
HOST = "buyrawpeptide.com"
ENDPOINTS = [
    "https://api.indexnow.org/indexnow",           # 联盟总入口 (Bing/Yandex/Seznam/Yep...)
    "https://www.bing.com/indexnow",               # Bing 直连
]


def fetch_urls():
    req = urllib.request.Request(
        SITEMAP, headers={"User-Agent": "RTPeptidePromoBot/1.0"}
    )
    xml = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    urls = re.findall(r"<loc>(.*?)</loc>", xml)
    return urls


def submit(urls):
    # 全量单次提交 (实测 IndexNow 接受; 分批快速连打会触发冷却 403)
    # 不传 keyLocation: 密钥在站点根目录由 nginx 精确 location 返回纯文本,
    # IndexNow 自动校验; 传了反而可能触发 UserForbiddedToAccessSite
    payload = json.dumps({
        "host": HOST,
        "key": KEY,
        "urlList": urls,
    }).encode("utf-8")
    for ep in ENDPOINTS:
        try:
            req = urllib.request.Request(
                ep, data=payload,
                headers={"Content-Type": "application/json; charset=utf-8",
                         "User-Agent": "RTPeptidePromoBot/1.0"},
                method="POST",
            )
            resp = urllib.request.urlopen(req, timeout=30)
            print(f"[OK] {ep}: {resp.status} ({len(urls)} urls)")
            return 1  # 一个入口成功即停
        except urllib.error.HTTPError as e:
            body = e.fp.read().decode("utf-8", "ignore")[:200] if e.fp else ""
            print(f"[WARN] {ep}: HTTP {e.code} {body}")
        except Exception as e:
            print(f"[WARN] {ep}: {e}")
    return 0


def main():
    try:
        urls = fetch_urls()
    except Exception as e:
        print(f"[FAIL] sitemap fetch: {e}")
        sys.exit(1)
    print(f"sitemap: {len(urls)} urls")
    ok = submit(urls)
    print(f"submitted batches accepted: {ok}")
    if ok == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
