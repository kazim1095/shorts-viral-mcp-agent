import json
from datetime import datetime, timezone
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("shorts-viral-tester")
LOG_FILE = Path(__file__).parent / "shorts_tests.json"


def _load_logs() -> list[dict]:
    if not LOG_FILE.exists():
        return []
    try:
        data = json.loads(LOG_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_logs(entries: list[dict]) -> None:
    LOG_FILE.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")


@mcp.tool()
def score_short_idea(
    title: str,
    hook_3s: str,
    duration_sec: int = 35,
    niche: str = "general",
    has_visual_payoff: bool = True,
) -> str:
    """Score a YouTube Short idea for viral potential and suggest stronger hook variants."""
    score = 50
    notes: list[str] = []

    hook_len = len(hook_3s.strip())
    if 25 <= hook_len <= 95:
        score += 12
        notes.append("Hook length 3-second voiceover ke liye balanced hai.")
    elif hook_len < 25:
        score -= 8
        notes.append("Hook bohot short hai; curiosity gap ya specific outcome add karo.")
    else:
        score -= 10
        notes.append("Hook lambi hai; pehle 3 seconds mein cut ho sakti hai.")

    if 18 <= duration_sec <= 45:
        score += 10
        notes.append("Duration testing ke liye sweet spot mein hai.")
    elif duration_sec > 60:
        score -= 10
        notes.append("60s se upar retention girne ka risk zyada hota hai.")

    lower_hook = hook_3s.lower()
    if any(w in lower_hook for w in ["stop", "mistake", "nobody", "why", "before", "secret", "proof", "vs"]):
        score += 10
        notes.append("Strong curiosity/contrast trigger मौजूद hai.")

    if any(ch.isdigit() for ch in title + hook_3s):
        score += 6
        notes.append("Numbers/specificity scannability barhati hai.")

    if has_visual_payoff:
        score += 8
        notes.append("Visual payoff on — re-watch/completion chances behtar hain.")
    else:
        score -= 12
        notes.append("Visual payoff missing hai; b-roll ya split-screen proof add karo.")

    score = max(0, min(100, score))

    variants = [
        f"Curiosity: {title} — lekin jo part koi nahi dikhata wo yeh hai.",
        f"Mistake: 90% log {niche} mein yeh ghalti karte hain (aur fix 10 sec mein).",
        f"Proof: Maine {title} test kiya — result dekho.",
    ]

    return json.dumps(
        {
            "viral_score": score,
            "niche": niche,
            "duration_sec": duration_sec,
            "feedback": notes,
            "hook_variants_to_ab_test": variants,
        },
        indent=2,
        ensure_ascii=False,
    )


@mcp.tool()
def generate_test_matrix(topic: str, target_audience: str = "creators") -> str:
    """Create a 3-variant A/B testing matrix and retention checklist for a YouTube Short."""
    matrix = [
        {
            "variant": "A - Cold Open / Pattern Interrupt",
            "opening_line": f"Agar tum {topic} kar rahe ho, pehle yeh 3 seconds dekho.",
            "visual_cue": "Zoomed-in result ya abrupt motion cut at 0:00",
        },
        {
            "variant": "B - Contrarian / Myth Bust",
            "opening_line": f"{topic} ka sabse common advice actually kaam nahi karta.",
            "visual_cue": "Red X overlay -> side-by-side comparison",
        },
        {
            "variant": "C - Speedrun / Payoff First",
            "opening_line": f"Final {topic} output yeh hai — ab 20 sec mein breakdown.",
            "visual_cue": "Show final frame first, then rewind",
        },
    ]
    checklist = [
        "Pehle 3s mein silent-view readable captions (center-safe, Shorts UI se door).",
        "Har 4-6s mein camera angle, zoom ya B-roll change.",
        "Ending ko loop-friendly rakho (sentence cut directly into frame 1).",
    ]
    return json.dumps(
        {
            "topic": topic,
            "target_audience": target_audience,
            "variants": matrix,
            "retention_checklist": checklist,
        },
        indent=2,
        ensure_ascii=False,
    )


@mcp.tool()
def log_short_result(
    variant_label: str,
    views: int,
    avg_view_pct: float,
    stayed_to_watch_pct: float,
) -> str:
    """Save actual Short performance metrics to local JSON and return a quick verdict."""
    entries = _load_logs()
    verdict = "KILL / REWORK"
    if stayed_to_watch_pct >= 70 and avg_view_pct >= 80:
        verdict = "SCALE / DOUBLE DOWN"
    elif stayed_to_watch_pct >= 60 or avg_view_pct >= 65:
        verdict = "ITERATE HOOK"

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "variant": variant_label,
        "views": views,
        "avg_view_pct": avg_view_pct,
        "stayed_to_watch_pct": stayed_to_watch_pct,
        "verdict": verdict,
    }
    entries.append(record)
    _save_logs(entries)

    avg_views = round(sum(e["views"] for e in entries) / len(entries), 1)
    return json.dumps(
        {
            "saved": record,
            "total_tests_logged": len(entries),
            "avg_views_across_tests": avg_views,
        },
        indent=2,
        ensure_ascii=False,
    )


if __name__ == "__main__":
    mcp.run()
