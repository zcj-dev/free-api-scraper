#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
免费 LLM 统一调用脚本 —— 多平台池化 + 自动 fallback

支持平台（全部无需信用卡）：
  1. Groq             OpenAI 兼容   https://console.groq.com/keys
  2. Google Gemini    OpenAI 兼容   https://aistudio.google.com/app/apikey
  3. Cloudflare Workers AI           https://dash.cloudflare.com

依赖：pip install openai requests

用法：
  # 1) 设置环境变量（推荐）或直接改下面 PROVIDERS 里的 "key" 占位
  # 2) 命令行：
  #     python free_llm.py "你好"
  #     python free_llm.py "总结这段" --system "你是助手"
  # 3) 作为模块：
  #     from free_llm import chat
  #     print(chat("你好"))
"""

import os
import sys
import argparse

import requests
from openai import OpenAI

# ==================== 平台配置 ====================
# key 优先读环境变量，其次读下面的 "key" 字段（二选一即可）
PROVIDERS = {
    "groq": {
        "name": "Groq",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile",   # 免费模型，可换 "moonshotai/kimi-k2-instruct"
        "key_env": "GROQ_API_KEY",
        "key": "",
    },
    "gemini": {
        "name": "Google Gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model": "gemini-2.0-flash",          # 可换 "gemini-2.0-flash-lite"
        "key_env": "GEMINI_API_KEY",
        "key": "",
    },
    # Cloudflare 走独立函数（非 OpenAI 兼容），见 cloudflare_chat
}


# ==================== 核心：OpenAI 兼容调用 ====================
def _openai_chat(provider, messages, max_tokens=1000, temperature=0.2):
    key = os.environ.get(provider["key_env"]) or provider.get("key")
    if not key:
        return None, f"缺少密钥 {provider['key_env']}（到对应平台领 Key 后填入）"
    client = OpenAI(base_url=provider["base_url"], api_key=key)
    resp = client.chat.completions.create(
        model=provider["model"],
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message.content, None


def chat(prompt, system=None, providers=None, max_tokens=1000, temperature=0.2):
    """多平台 fallback 调用：一家失败/缺 Key 自动切下一家。返回 dict。"""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    order = providers or list(PROVIDERS.keys())
    errors = []
    for name in order:
        prov = PROVIDERS[name]
        try:
            content, err = _openai_chat(prov, messages, max_tokens, temperature)
            if err:
                errors.append(f"{name}: {err}")
                continue
            return {"provider": name, "content": content, "errors": errors}
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: {type(e).__name__}: {e}")
    return {"provider": None, "content": None, "errors": errors}


# ==================== Cloudflare Workers AI（独立，REST） ====================
def cloudflare_chat(prompt, account_id=None, token=None,
                    model="@cf/meta/llama-3.3-70b-instruct",
                    max_tokens=1000):
    account_id = account_id or os.environ.get("CF_ACCOUNT_ID")
    token = token or os.environ.get("CF_API_TOKEN")
    if not account_id or not token:
        return {"provider": "cloudflare", "content": None,
                "errors": ["缺少 CF_ACCOUNT_ID / CF_API_TOKEN"]}
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
    resp = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json={"messages": [{"role": "user", "content": prompt}],
              "max_tokens": max_tokens},
        timeout=60,
    )
    data = resp.json()
    if data.get("success"):
        return {"provider": "cloudflare",
                "content": data["result"]["response"], "errors": []}
    return {"provider": "cloudflare", "content": None, "errors": [str(data)]}


# ==================== CLI ====================
def main():
    ap = argparse.ArgumentParser(description="免费 LLM 统一调用")
    ap.add_argument("prompt", help="要发送的问题")
    ap.add_argument("--system", default=None, help="system 提示词")
    ap.add_argument("--provider", default=None, help="指定平台，如 groq/gemini")
    args = ap.parse_args()

    providers = [args.provider] if args.provider else None
    result = chat(args.prompt, system=args.system, providers=providers)

    if result["content"]:
        print(f"[{result['provider']}]")
        print(result["content"])
    else:
        print("❌ 所有平台调用失败：")
        for e in result["errors"]:
            print("  -", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
