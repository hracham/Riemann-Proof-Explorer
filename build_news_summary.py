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
    "2026 թվականի նոյեմբերի 20-ին մաթեմատիկոս Լևենտ Ալփոգեն Anthropic-ի Claude համակարգի մասնակցությամբ հրապարակեց Ռիմանի հիպոթեզի և Դիրիխլեի L-ֆունկցիաների համար դրա ընդհանրացման հնարավոր ապացույցը՝ Lean լեզվով։ Գլխավոր նորությունն այն է, որ ներկայացվել է ոչ միայն մաթեմատիկական տեքստ, այլև համակարգչով ստուգվող ֆորմալ կառուցվածք։",
    "Նոյեմբերի 21-ին Lean FRO-ն և Mathlib Initiative-ը հայտարարեցին, որ ստուգել են ինչպես ապացուցվող պնդման ձևակերպումը, այնպես էլ Lean ապացույցի վավերությունը։ Էնդրյու Սադերլենդի հրապարակած անկախ տեխնիկական ստուգումները լրացուցիչ հաստատումներ տվեցին, իսկ նոյեմբերի 25-ին ներկայացվեց նաև ավելի կարճ Lean տարբերակ։ Այս արդյունքները կարևոր են, քանի որ ստուգվել են ոչ միայն ծրագրի աշխատանքը, այլև կիրառված ենթադրությունները։",
    "Սակայն ֆորմալ ստուգումը դեռ չի նշանակում, որ ապացույցի բոլոր գաղափարները մանրամասն բացատրված են մարդկային լեզվով։ Տերենս Տաոյի բլոգում ներկայացված G.R.H. Polymath նախաձեռնությունը և Մայքլ Ռուբինշտեյնի ուղեցույցները հենց այդ նպատակն ունեն։ Ռուբինշտեյնի բացատրություններում որոշ առանցքային քայլերի հիմնավորումները դեռ հղվում են Lean կոդին։ Գիտական քննարկումն ու անկախ մաթեմատիկական ուսումնասիրությունը շարունակվում են։",
    concise_excerpt(latest["summary"], limit=40),
    "Դեկտեմբերի 4-ին Clay Mathematics Institute-ը կարևորեց զարգացումը, սակայն մրցանակ չշնորհեց։ Կանոնները պահանջում են որակավորված հրապարակում, առնվազն երկու տարի և միջազգային գիտական հանրության լայն ընդունում։",
    "Ընդհանուր եզրակացություն. Ռիմանի հիպոթեզի համար առկա են Lean-ով ստուգված ապացույց և անկախ տեխնիկական հաստատումներ։ Հաջորդ կարևոր քայլերն են մաթեմատիկական գաղափարների ամբողջական բացատրությունն ու գիտական հանրության գնահատականը։ Clay-ի պաշտոնական ճանաչումը դեռ առանձին գործընթաց է։",
]
count = sum(len(p.split()) for p in paragraphs)
if not 200 <= count <= 260:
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

# Prepare the published HTML with the separate Armenian glossary module.
# The repository's large original HTML is left untouched by the connector.
index_path = SITE / "index.html"
html = index_path.read_text(encoding="utf-8")
old = "Հնարավոր է ընտրել հատուկ մաթեմատիկական ձևեր, որոնք միասին ընդգրկում են անհրաժեշտ տարածության գրեթե ամբողջը։ Միաժամանակ վերահսկվում են դրանց չափերն ու համապատասխան ցանցի ինդեքսը։"
new = "Կառուցվում են բավարար թվով գծորեն անկախ ավտոմորֆ ձևեր, որոնց գծային թաղանթի չափողականությունը մոտ է անհրաժեշտ տարածության չափողականությանը։ Միաժամանակ վերահսկվում են դրանց թետա արտապատկերումների հետ կապված նորմերը և համապատասխան ցանցի ինդեքսը։"
html = html.replace(old, new)
html = html.replace(r"\(L\)-ֆունկցիաների", "L-ֆունկցիաների")
tag = '<script src="glossary.js"></script>'
if tag not in html:
    if "</body>" not in html:
        raise SystemExit("Missing closing body tag")
    html = html.replace("</body>", tag + "</body>", 1)
if not (SITE / "glossary.js").is_file():
    raise SystemExit("Missing glossary module")
index_path.write_text(html, encoding="utf-8")
print("Prepared Armenian interactive glossary")
