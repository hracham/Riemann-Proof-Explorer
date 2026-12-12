"""Build a short Armenian conclusion from dated, reviewed source notes.

This is intentionally deterministic: no external AI token, no fabricated claims.
Only vetted items in curated-news.json may alter the editorial conclusion.
Auto-discovered RSS items are displayed separately until reviewed.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

SITE = Path(__file__).resolve().parent / "site"
reviewed = json.loads((SITE / "curated-news.json").read_text(encoding="utf-8"))
articles = [item for item in reviewed.get("items", []) if item.get("summary") and item.get("date")]
articles.sort(key=lambda item: item["date"], reverse=True)

if not articles:
    raise SystemExit("No reviewed articles: refusing to replace the conclusion")

latest = articles[0]


def concise_excerpt(text: str, limit: int = 50) -> str:
    """Keep only complete Armenian sentences; never invent facts from a headline."""
    sentences = [s.strip() for s in re.split(r"(?<=։)\s+", text.strip()) if s.strip()]
    result: list[str] = []
    for sentence in sentences:
        trial = " ".join(result + [sentence])
        if result and len(trial.split()) > limit:
            break
        result.append(sentence)
        if len(trial.split()) >= 34:
            break
    return " ".join(result) or text.strip()

paragraphs = [
    "2026 թվականի նոյեմբերի 20-ին Լևենտ Ալփոգեն Anthropic-ի Claude համակարգի մասնակցությամբ ներկայացրեց Ռիմանի հիպոթեզի և դրա ընդհանրացման ապացույցը՝ Lean ձևական համակարգով։ Հրապարակումն առանձնանում է նրանով, որ մաթեմատիկական պնդումներն ու հիմնավորումները ներկայացված են համակարգչով ստուգելի տեսքով։",
    "Նոյեմբերի 21-ին Lean FRO-ն և Mathlib Initiative-ը հայտարարեցին, որ ստուգել են ինչպես ապացուցվող պնդման ձևակերպումը, այնպես էլ ներկայացված ֆորմալ ապացույցը։ Հետագայում Էնդրյու Սադերլենդը և այլ մասնագետներ հրապարակեցին անկախ տեխնիկական ստուգումներ։ Ներկայացվեց նաև կրճատված Lean տարբերակ։",
    "Սակայն ֆորմալ ստուգումը դեռ նույնը չէ, ինչ ամբողջ ապացույցի մանրամասն մարդկային ըմբռնումը։ G.R.H. Polymath նախաձեռնության և Մայքլ Ռուբինշտեյնի աշխատանքի նպատակն է հասկանալ հիմնական գաղափարները և դրանք ներկայացնել սովորական մաթեմատիկական լեզվով։ Այդ ուսումնասիրությունները դեռ շարունակվում են։",
    concise_excerpt(latest["summary"]),
    "Դեկտեմբերի 4-ին Clay Mathematics Institute-ը կարևորեց զարգացումը, սակայն մրցանակի շնորհում չի հայտարարել։ Clay-ի կանոնները նախատեսում են որակավորված հրապարակում, առնվազն երկու տարվա ժամկետ և միջազգային գիտական հանրության լայն ընդունում։ Այսպիսով, առկա է Ռիմանի հիպոթեզի Lean ապացույցի ուժեղ տեխնիկական հաստատում, իսկ դրա գաղափարների ամբողջական բացատրությունն ու պաշտոնական ճանաչումը դեռ առանձին գործընթացներ են։",
]
count = sum(len(p.split()) for p in paragraphs)
if not 150 <= count <= 240:
    raise SystemExit(f"Unexpected summary length: {count}; refusing to publish")

payload = {
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "reviewed_through": reviewed.get("updated", ""),
    "latest_reviewed_title": latest["title"],
    "latest_reviewed_date": latest["date"],
    "latest_reviewed_url": latest["url"],
    "word_count": count,
    "method": "From source-reviewed Armenian notes; RSS findings do not rewrite scientific claims",
    "paragraphs": paragraphs,
}
(SITE / "summary.json").write_text(
    json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(f"Built Armenian summary: {count} words, last reviewed {payload['reviewed_through']}")
