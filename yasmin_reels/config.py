W, H = 1080, 1920
CAROUSEL = (1080, 1350)
POSTER = (1080, 1080)
SAFE_TOP, SAFE_BOTTOM, SAFE_RIGHT = 0.14, 0.22, 0.16
HOOK_END = 2.0
INTERRUPT_MIN, INTERRUPT_MAX = 2.5, 3.5
TARGET_LUFS = -14.0
BANNED_TOOLS = {"remotion", "xtts-v2", "flux.2-dev", "fish-audio", "tiny-voca"}
BANNED_WORDS = {"كحول", "قمار", "خمر", "تدخين"}

def check_tool(name: str) -> None:
    if name.strip().lower() in BANNED_TOOLS:
        raise ValueError(f"banned tool: {name}")

def check_text(text: str) -> list[str]:
    return sorted(w for w in BANNED_WORDS if w in text)

def safe_box(w=W, h=H):
    return (40, int(h * SAFE_TOP), int(w * (1 - SAFE_RIGHT)), int(h * (1 - SAFE_BOTTOM)))

# A5 conflict (670 Q664): SFX track exists but disabled until Saleem decides.
ENABLE_SFX = False
SCALING_FROZEN = True  # no new slot before one reel >80 every section
