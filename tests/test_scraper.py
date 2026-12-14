#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tests/test_scraper.py —— scraper.py / free_llm.py 的离线单元测试。

不触网：用纯函数 extract_text 验证正文清洗；用 monkeypatch 替身验证
chat() 的 fallback 逻辑（全部缺 key → 返回错误清单；第一家有 key → 用第一家）。
依赖 requests / bs4 / openai 未安装时自动跳过（skipUnless）。
"""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

try:
    import scraper
    HAVE_DEPS = True
except Exception:  # ModuleNotFoundError 等
    HAVE_DEPS = False

try:
    import free_llm
except Exception:
    free_llm = None


@unittest.skipUnless(HAVE_DEPS, "requests/bs4/openai 未安装，跳过")
class TestExtractText(unittest.TestCase):

    def test_strips_scripts_styles_and_whitespace(self):
        html = (
            "<html><head><script>var x=1;</script><style>.a{}</style></head>"
            "<body><h1>Title</h1><nav>menu</nav>"
            "<p>  Hello   world  </p><footer>foot</footer></body></html>"
        )
        text = scraper.extract_text(html)
        self.assertIn("Title", text)
        self.assertIn("Hello", text)
        self.assertNotIn("var x=1", text)
        self.assertNotIn(".a{", text)
        self.assertNotIn("menu", text)
        self.assertNotIn("foot", text)

    def test_caps_length(self):
        html = "<p>" + ("a" * 500) + "</p>"
        self.assertLessEqual(len(scraper.extract_text(html, max_len=100)), 100)


@unittest.skipUnless(free_llm is not None, "openai/requests 未安装，跳过")
class TestChatFallback(unittest.TestCase):

    def test_all_missing_keys_returns_errors(self):
        old = dict(os.environ)
        try:
            for k in ("GROQ_API_KEY", "GEMINI_API_KEY"):
                os.environ.pop(k, None)
            for p in free_llm.PROVIDERS.values():
                p["key"] = ""
            res = free_llm.chat("hi")
            self.assertIsNone(res["content"])
            self.assertIsNone(res["provider"])
            self.assertEqual(len(res["errors"]), 2)
            self.assertTrue(all("缺少密钥" in e for e in res["errors"]))
        finally:
            os.environ.clear()
            os.environ.update(old)

    def test_runs_in_requested_provider_order(self):
        seen = []

        def fake_open(prov, messages, max_tokens=1000, temperature=0.2):
            seen.append(prov["name"])
            return "ok-from-" + prov["name"], None

        old = free_llm._openai_chat
        try:
            free_llm._openai_chat = fake_open
            free_llm.PROVIDERS["groq"]["key"] = "k1"
            res = free_llm.chat("hi", providers=["groq"])
            self.assertEqual(res["provider"], "groq")
            self.assertEqual(res["content"], "ok-from-Groq")
            self.assertEqual(seen, ["Groq"])
        finally:
            free_llm._openai_chat = old
            free_llm.PROVIDERS["groq"]["key"] = ""


if __name__ == "__main__":
    unittest.main(verbosity=2)
