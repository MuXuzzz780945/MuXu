#!/usr/bin/env python3
"""
Mimo Omni 图片识别脚本

用法:
    python3 ~/wiki/scripts/mimo-vision.py <图片路径> <提示词>

示例:
    python3 ~/wiki/scripts/mimo-vision.py screenshot.png "这张图片里有什么内容？描述一下"
    python3 ~/wiki/scripts/mimo-vision.py error.jpg "这是什么错误？怎么解决？"
    python3 ~/wiki/scripts/mimo-vision.py photo.png  # 默认问"描述这张图片"
"""

import sys
import base64
import json
import urllib.request
import os

# ── 配置 ──────────────────────────────
API_KEY = os.environ.get("MIMO_API_KEY", "")
API_URL = "https://token-plan-cn.xiaomimimo.com/v1/chat/completions"
MODEL = "mimo-v2-omni"
MAX_TOKENS = 2048
# ───────────────────────────────────────

def image_to_base64(path: str) -> tuple[str, str]:
    """读取图片并转 base64"""
    with open(path, "rb") as f:
        data = f.read()

    # 判断 mime 类型
    ext = os.path.splitext(path)[1].lower()
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    mime = mime_map.get(ext, "image/png")
    return base64.b64encode(data).decode("utf-8"), mime


def call_mimo(image_b64: str, mime: str, prompt: str) -> str:
    """调用 Mimo Omni API 识别图片"""
    payload = {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime};base64,{image_b64}",
                            "detail": "high",
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    }

    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}",
        },
    )

    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode("utf-8"))

    return result["choices"][0]["message"]["content"]


def main():
    if len(sys.argv) < 2:
        print("用法: python3 ~/wiki/scripts/mimo-vision.py <图片路径> [提示词]")
        print("示例: python3 ~/wiki/scripts/mimo-vision.py screenshot.png '这是什么？'")
        sys.exit(1)

    image_path = sys.argv[1]
    prompt = sys.argv[2] if len(sys.argv) > 2 else "请详细描述这张图片的内容"

    if not os.path.exists(image_path):
        print(f"❌ 文件不存在: {image_path}")
        sys.exit(1)

    print(f"📷 读取图片: {image_path}")
    image_b64, mime = image_to_base64(image_path)
    print(f"   大小: {len(image_b64) / 1024:.1f} KB (base64)")

    print(f"🤖 调用模型: {MODEL}")
    print(f"💬 提示词: {prompt}")
    print(f"{'─' * 60}")

    try:
        result = call_mimo(image_b64, mime, prompt)
        print(result)
        print(f"{'─' * 60}")
        print("✅ 完成")
    except Exception as e:
        print(f"❌ 出错: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
