"""Self-contained QuizLens report from validated aggregate counts."""

STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f3f5f9;color:#17243d;font:16px/1.5 system-ui,sans-serif}
main{width:min(940px,94%);margin:4vw auto}
header{background:#13213b;color:white;border-radius:22px;padding:clamp(20px,4vw,44px);
background-image:radial-gradient(ellipse at 95% 10%,#303d83,transparent 60%)}
small{font-weight:700;letter-spacing:.14em;color:#abf4d9}
h1{font-size:clamp(28px,5vw,48px);letter-spacing:-.04em;margin:8px 0 24px}
.stats,.line,.legend{display:flex;flex-wrap:wrap;align-items:center;gap:12px 4vw}
.stats div{color:#cbd5ea;font-size:14px}
strong{display:block;font-size:clamp(23px,4vw,34px);color:white}
h2{margin:32px 0 6px;letter-spacing:-.03em}
.legend{font-size:14px;margin:12px 0 20px}
i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px}
.ok{background:#087a69}.miss{background:#ee8963}.skip{background:#c7cfdf}
details{background:white;padding:18px 22px;border-radius:16px;margin:12px 0;
border:1px solid #dae0ed;break-inside:avoid}
summary{cursor:pointer;list-style:none}
summary::-webkit-details-marker{display:none}
.line{justify-content:space-between;gap:6px;font-size:15px}
b{font-size:19px}em{color:#465788;font-style:normal}
.bar{display:flex;height:13px;border-radius:6px;overflow:hidden;margin:12px 0}
.counts{color:#50607a;font-size:14px}
summary:hover b{color:#4e55c8}
p{margin:12px 0 0;border-top:1px solid #ddd;padding-top:12px}
@media print{*{print-color-adjust:exact}main{margin:0}}
"""


def render(key, counts, total):
    """Order by correct responses, retaining question order on ties."""
    hits = [tally[k] for k, tally in zip(key, counts)]
    slots = len(key) * total
    skipped = sum(tally[""] for tally in counts)
    cards = []
    for i in sorted(range(len(key)), key=hits.__getitem__):
        tally = counts[i]
        good, blank = hits[i], tally[""]
        wrong = total - good - blank
        bars = "".join(
            f'<span class="{name}" style="flex:{n}"></span>'
            for name, n in (("ok", good), ("miss", wrong), ("skip", blank))
        )
        options = " &nbsp; · &nbsp; ".join(f"{x} {tally[x]}" for x in "ABCD")
        cards.append(f"""
<details><summary>
<span class="line"><b>Q{i+1} &nbsp; {good/total:.1%}</b><em>Option counts ↕</em></span>
<span class="bar" aria-hidden="true">{bars}</span>
<span class="counts">{good} correct · {wrong} wrong · {blank} skipped</span>
</summary><p>Key {key[i]} &nbsp; | &nbsp; {options}</p></details>""")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QuizLens | Question review</title><style>{STYLE}</style></head>
<body><main><header><small>QUIZLENS &nbsp; / &nbsp; OFFLINE REPORT</small>
<h1>Quiz performance</h1>
<div class="stats"><div><strong>{sum(hits)/slots:.1%}</strong>Accuracy</div>
<div><strong>{total}</strong>Responses</div><div><strong>{len(key)}</strong>Questions</div>
<div><strong>{skipped}/{slots}</strong>Skipped answers</div></div></header>
<h2>Lowest accuracy first</h2>
<div class="legend"><span><i class="ok"></i>Correct</span>
<span><i class="miss"></i>Wrong</span><span><i class="skip"></i>Skipped</span></div>
{''.join(cards)}</main></body></html>"""
