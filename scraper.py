#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页抓取 + 免费 LLM 结构化解析

流程：抓网页 → 提取正文 → 用免费 LLM 抽取结构化数据 → 存 JSON

依赖：pip install requests openai beautifulsoup4

用法：
  python scraper.py https://example.com/article
  python scraper.py https://example.com --instruction "提取标题和所有价格"
  python scraper.py https://example.com --out output.json
"""

import sys
import json
import argparse
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from free_llm import chat

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def fetch_html(url):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    # 按响应头猜测编码，避免中文乱码
    if r.encoding and r.encoding.lower() == "iso-8859-1":
        r.encoding = r.apparent_encoding
    return r.text


def extract_text(html, max_len=12000):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "aside"]):
        tag.decompose()
    text = soup.get_text(separator="\n", strip=True)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines)[:max_len]


def parse(url, instruction, system=None, max_len=12000):
    html = fetch_html(url)
    text = extract_text(html, max_len)
    prompt = (
        f"网页 URL：{url}\n\n"
        f"以下是抓取到的正文（可能含噪声）：\n---\n{text}\n---\n\n"
        f"请完成任务：{instruction}\n"
        f"只输出 JSON（不要解释），字段自拟。"
    )
    result = chat(prompt, system=system, temperature=0.1)
    return result, len(text)


def main():
    ap = argparse.ArgumentParser(description="抓取网页并用免费 LLM 解析")
    ap.add_argument("url")
    ap.add_argument("--instruction", default="提取页面标题、正文要点，输出 JSON",
                    help="告诉 LLM 抽什么、输出什么格式")
    ap.add_argument("--out", default=None, help="输出 JSON 文件路径")
    args = ap.parse_args()

    print(f"抓取 {args.url} ...")
    result, text_len = parse(args.url, args.instruction)

    if not result["content"]:
        print("❌ 解析失败：", result["errors"])
        sys.exit(1)

    print(f"✅ 使用平台 [{result['provider']}]，正文 {text_len} 字符")
    print(result["content"])

    if args.out:
        data = {
            "url": args.url,
            "provider": result["provider"],
            "time": datetime.now().isoformat(),
            "result": result["content"],
        }
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"已保存 → {args.out}")


if __name__ == "__main__":
    main()
