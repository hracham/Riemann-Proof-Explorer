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

# Prepare the published HTML with the mathematical glossary and proof exposition.
index_path = SITE / "index.html"
html = index_path.read_text(encoding="utf-8")
step_contents = ["<h3>Կառուցում ենք հատուկ վեկտորներ և գնահատում դրանց չափերը</h3>\n<p><strong>Սկզբնական օբյեկտները.</strong> Դիտարկենք երկու վերջավոր չափանի կոմպլեքս վեկտորական տարածություն՝ սկզբնական ավտոմորֆ ձևերի տարածությունը \\(S\\) և նպատակային ավտոմորֆ ձևերի տարածությունը \\(V\\)։ Վերջինս Lean-ում նշանակված է D.targetForms։ Դնենք \\(d_T=\\dim_{\\mathbb C}V\\)։</p>\n<p>Սահմանվում է գծային արտապատկերումների ընտանիք \\(P_g:S\\to V\\), որտեղ \\(g\\)-ն պատկանում է հատուկ վերջավոր խմբի \\(G\\)։ Դրանք նորմավորված Պուանկարեի արտապատկերումներ են։ Նպատակն է ընտրել դրանց պատկերներից այնքան գծորեն անկախ վեկտորներ, որ դրանք ընդգրկեն \\(V\\)-ի գրեթե ամբողջ չափողականությունը։</p>\n<p><strong>Պնդում A (չափ և ինդեքս).</strong> Գոյություն ունի \\(S\\)-ն ծնող ամբողջ ձևերի բազմություն։ Դրանց \\(y=P_g\\varphi\\) պատկերների համար թետա արտապատկերումների շղթայի նորմերի քառակուսիները բոլոր համապատասխան կոմպլեքս զուգորդումների դեպքում բավարարում են հետևյալ գնահատականին՝</p>\n<div class=\"proof-math\">\\[\\|\\Theta_1 y\\|_\\sigma^2\\leq e^{M-mR+E},\\qquad E=fa(\\log b)^4.\\]</div>\n<p>Այստեղ \\(M\\)-ը հիմնական մեծությունն է, \\(R\\)-ը պարզ թվերի գումարների ընդհանուր մնացորդն է, \\(m\\)-ը թետա արտապատկերումների շղթայի երկարությունն է, \\(f\\)-ը թվային դաշտի անվերջ տեղերի քանակն է, իսկ \\(a,b\\)-ն դրական մասշտաբային պարամետրեր են։ Բացի դրանից, վերջավոր \\(T\\subset G\\) խմբային տարրերին համապատասխան պատկերների ընտրված ընտանիքի լոգարիթմական ինդեքսի համար ստացվում է վերին սահման՝</p>\n<div class=\"proof-math\">\\[\\delta\\leq 2|T|\\dim S\\,fa(\\log b)^3.\\]</div>\n<p><strong>Պնդում B (չափողականություն).</strong> Կարելի է ընտրել այնպիսի \\(T\\subset G\\), որ \\(W=\\sum_{g\\in T}P_g(S)\\subseteq V\\) ենթատարածության համար</p>\n<div class=\"proof-math\">\\[\\dim W\\geq (1-4/b^2)d_T,\\qquad |T|\\dim S\\leq 5d_T\\log(1+2b^2).\\]</div>\n<p>Օրինակ՝ եթե \\(b=100\\), \\(d_T=10000\\), ապա \\(W\\)-ի չափողականությունը առնվազն 9996 է։ Սա ուսուցողական օրինակ է, ոչ թե ապացույցի պարամետրերի փաստացի ընտրություն։</p>\n<p class=\"proof-why\"><strong>Ինչ է ստացվում.</strong> Ընտրում ենք \\(W\\)-ի հիմք \\(y_1,\\ldots,y_n\\)՝ A թեորեմի պայմաններին բավարարող պատկերներից։ Այս վեկտորների քանակը գրեթե հավասար է \\(d_T\\)-ին, իսկ դրանց նորմերն ու լոգարիթմական ինդեքսը վերահսկվում են։</p>","<h3>Գրամի որոշիչի և ինդեքսի գումարի ստորին գնահատականը</h3>\n<p><strong>Գնահատվող օբյեկտը.</strong> Վերցնենք առաջին քայլում ընտրված \\(y_1,\\ldots,y_n\\in V\\) գծորեն անկախ վեկտորները և նրանց \\(u_i=\\Theta_1 y_i\\) պատկերները։ Կազմենք Գրամի մատրիցը՝ \\(G_\\sigma=(\\langle u_i,u_j\\rangle_\\sigma)_{i,j=1}^n\\), յուրաքանչյուր կոմպլեքս զուգորդման համար։</p>\n<p>Թող \\(c\\)-ն լինի Գրամի որոշիչների լոգարիթմների ընդհանուր վերին սահմանը, իսկ \\(\\delta\\)-ն՝ ընտրված ընտանիքի լոգարիթմական ինդեքսի վերին սահմանը։ Այսինքն՝ \\(\\det G_\\sigma\\le e^c\\) բոլոր համապատասխան \\(\\sigma\\)-ների համար։</p>\n<p><strong>Պնդում C.</strong> Եթե \\(n\\ge (1-4/b^2)d_T\\), ապա այս երկու սահմանները չեն կարող միաժամանակ չափազանց փոքր լինել. դրանց համար ապացուցվում է</p>\n<div class=\"proof-math\">\\[\\boxed{c+2\\delta\\ge d_T(M-3E)}.\\]</div>\n<p>Այս գնահատականն ստանալու համար ընտրված ընտանիքը լրացվում է մինչև \\(V\\)-ի հիմք։ Բացակայող չափողականության փոքր լինելը թույլ է տալիս վերահսկել այդ լրացման արժեքը։ Ապացույցը կիրառում է բնույթով ոլորումներ, թվաբանական բարձրություններ և տարբեր թետա արտապատկերումների որոշիչների հարաբերություններ։</p>\n<p class=\"proof-why\"><strong>Ինչ է ստացվում.</strong> Ունենք նույն \\(c+2\\delta\\) մեծության ստորին սահմանը։ Առաջին քայլը թույլ է տալիս այն գնահատել նաև վերևից։ C թեորեմն առանձին վերցրած չի պնդում, որ յուրաքանչյուր նորմ կամ ինդեքս պարտադիր մեծ է։</p>","<h3>Երկու գնահատականներից ստացվում է պարզ թվերի մնացորդի սահմանը</h3>\n<p><strong>Պնդում.</strong> Ադամարի անհավասարությունից Գրամի որոշիչը չի գերազանցում վեկտորների նորմերի քառակուսիների արտադրյալը։ Հետևաբար A թեորեմի նորմերի գնահատականից կարելի է վերցնել</p>\n<div class=\"proof-math\">\\[c=n(M-mR+E).\\]</div>\n<p>A և B թեորեմների ինդեքսի ու չափողականության գնահատականները թույլ են տալիս ընտրել</p>\n<div class=\"proof-math\">\\[\\delta=10d_T\\log(1+2b^2)\\,fa(\\log b)^3.\\]</div>\n<p>Այս վերին սահմանները տեղադրելով C թեորեմի անհավասարության մեջ՝ ստանում ենք</p>\n<div class=\"proof-math\">\\[d_T(M-3E)\\le n(M-mR+E)+2\\delta.\\]</div>\n<p>Քանի որ \\(n\\le d_T\\), \\(M\\ge0\\), և \\(n\\)-ը գրեթե հավասար է \\(d_T\\)-ին, հիմնական անդամը՝ \\(M\\)-ը, դուրս է գալիս համեմատությունից։ Ապացույցի պարամետրերի պայմանների և սխալների լրացուցիչ գնահատումներից հետևում է հիմնական անհավասարությունը՝</p>\n<div class=\"proof-math\">\\[\\boxed{mR\\le fa(\\log b)^5}.\\]</div>\n<p>Այստեղ \\(R=\\sum_{\\tau\\in\\Phi_a}(s_{\\mathrm{fin}}(a,\\tau)-s_{\\mathrm{main}})\\)։ Սա հատուկ կշռված թվաբանական գումարների շեղումն է իրենց հիմնական անդամից, ոչ թե պատահական մեծության մաթեմատիկական սպասումից։</p>\n<p class=\"proof-why\"><strong>Ինչ է ստացվում.</strong> Գծային հանրահաշվի և թվաբանական գնահատականների միջոցով վերահսկվում է պարզ թվերի գումարների ընդհանուր մնացորդը։ Հաջորդ քայլում այս անհավասարությունից ստացվում է \\(R_q(x)\\)-ի սահմանը։</p>","<h3>Հատուկ պարզ-թվային գումարի մնացորդի միակողմանի սահմանը</h3>\n<p><strong>Սահմանում.</strong> \\(R_q(x)\\)-ը կշռված պարզ-թվային գումարի մնացորդն է։ Այն սահմանվում է հետևյալ կերպ՝</p>\n<div class=\"proof-math\">\\[R_q(x)=\\sum_{n\\le x}\\lambda(n)\\left(\\frac1n-\\frac1x\\right)-\\frac{\\log x}{\\varphi(q)}-c_q.\\]</div>\n<p>Այստեղ \\(\\varphi(q)\\)-ն Էյլերի ֆունկցիան է, իսկ \\(\\lambda(n)=\\Lambda(n)(1-\\chi_K(n))\\), եթե \\(n\\equiv1\\pmod q\\), և զրո՝ հակառակ դեպքում։ \\(\\Lambda(n)\\)-ը ֆոն Մանգոլդտի ֆունկցիան է, \\(\\chi_K(n)\\)-ը համապատասխան քառակուսային բնույթն է (Լեժանդրի խորհրդանիշ), իսկ \\(c_q\\)-ն հաստատուն է, որի ընտրությամբ \\(R_q(x)\\to0\\)։ Այս սահմանման մեջ օգտագործվում է նաև ապացույցում ընտրված պարզ \\(d\\) պարամետրը։</p>\n<p><strong>Պնդում.</strong> Երրորդ քայլի հիմնական անհավասարությունից, երկու մասշտաբների համեմատությունից և պարզ թվերի թեորեմի գնահատականներից, ապացույցում ընտրված թույլատրելի \\(q=q_0\\) և \\(d\\) պարամետրերի համար յուրաքանչյուր \\(\\varepsilon>0\\)-ի դեպքում բավարար մեծ \\(x\\)-երի համար հետևում է՝</p>\n<div class=\"proof-math\">\\[\\boxed{R_q(x)\\le (128\\varphi(q)+32)x^{-1/2+\\varepsilon}}.\\]</div>\n<p class=\"proof-why\"><strong>Ինչ է ստացվում.</strong> Սա միակողմանի գնահատական է՝ ոչ բացարձակ արժեքի սահման։ Հաջորդ քայլի զրոների բացակայության չափանիշը հենց այս հատուկ մնացորդի գնահատականն է օգտագործում։</p>"]
# Replace each article independently, so a match cannot swallow neighboring steps.
article_pattern = re.compile(r'<article class="step proof-step">.*?</article>', re.S)
def revise_article(match):
    article = match.group(0)
    button = re.search(r'<button type="button" class="secondary" data-index="([0-5])"', article)
    ordinal = re.search(r'ՔԱՅԼ ([1-6]) / 6', article)
    if button is None or ordinal is None or int(button.group(1)) + 1 != int(ordinal.group(1)):
        raise SystemExit("Proof step number and code button do not match")
    number = int(button.group(1))
    if number >= len(step_contents):
        return article
    heading = article.index("<h3>")
    return article[:heading] + step_contents[number] + "\n" + article[button.start():]

html, article_count = article_pattern.subn(revise_article, html)
articles = article_pattern.findall(html)
ordinals = [int(re.search(r'ՔԱՅԼ ([1-6]) / 6', a).group(1)) for a in articles]
buttons = [int(re.search(r'data-index="([0-5])"', a).group(1)) for a in articles]
if article_count != 6 or ordinals != list(range(1, 7)) or buttons != list(range(6)):
    raise SystemExit(f"Invalid proof sequence: {ordinals}, buttons {buttons}")
print("Verified six ordered proof steps and matching code buttons")
html = html.replace("<strong>Պնդումը.</strong>", "<strong>Պնդում.</strong>")
html = html.replace(r"\(L\)-ֆունկցիաների", "L-ֆունկցիաների")
html = re.sub(r'<script src="glossary\.js(?:\?[^"]*)?"></script>', '', html)
tag = '<script src="glossary.js?v=3"></script>'
if "</body>" not in html or not (SITE / "glossary.js").is_file():
    raise SystemExit("Missing glossary module or closing body tag")
html = html.replace("</body>", tag + "</body>", 1)
index_path.write_text(html, encoding="utf-8")
print("Prepared Armenian interactive glossary and proof exposition")
