"""CodeBuddy (Tencent) provider profile.

CodeBuddy provides an OpenAI-compatible endpoint at
``https://www.codebuddy.cn/v2/chat/completions``.

Key constraints:
  - Auth: Bearer token with ``ck_`` prefix key
  - ``/v2/models`` is not exposed (404) → ``supports_health_check=False``
  - All requests MUST use ``stream=true`` (non-streaming → 400)
"""

from __future__ import annotations

from providers import register_provider
from providers.base import ProviderProfile

codebuddy = ProviderProfile(
    name="codebuddy",
    aliases=("codebuddy-cn", "tencent-codebuddy"),
    env_vars=("CODEBUDDY_API_KEY",),
    base_url="https://www.codebuddy.cn/v2",
    display_name="CodeBuddy",
    description="Tencent CodeBuddy — Hunyuan, DeepSeek, GLM, Kimi, MiniMax",
    signup_url="https://www.codebuddy.cn",
    supports_health_check=False,
    fallback_models=(
        "hy3",                   # Hunyuan TurboS (default, fast & capable)
        "deepseek-v4-pro",       # DeepSeek V4 Pro
        "glm-5",                 # GLM-5
        "kimi-k2.6",             # Kimi K2.6
        "minimax-m2.7",          # MiniMax M2.7
        "hunyuan-2.0-instruct",  # Hunyuan 2.0
        "glm-4.6v",              # GLM-4.6v (vision)
        "deepseek-v4-flash",     # DeepSeek V4 Flash
        "kimi-k2",               # Kimi K2
        "glm-5v-turbo",          # GLM-5v Turbo (vision)
    ),
    default_aux_model="hy3",
)

register_provider(codebuddy)
