#!/usr/bin/env python3
"""Builds site/free-resources.html from the shared look of the guide page.
Add a resource: put the PDF + .webp cover in site/downloads, add a row to ITEMS, run this file."""
import html, json, pathlib, re, subprocess
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
URL = "https://vikarsacademy.in/free-resources"
UPDATED = ("2027-01-01", "1 January 2027")
PROMPT = (pathlib.Path(__file__).parent / "prompt.txt").read_text().strip()
STAR = "board-exam-repeated-questions-prompt"
# slug, title, text, class tag, filter keys
ITEMS = [
 ("class-10-maths-formula-sheet", "Class 10 Maths formula sheet", "Every key formula, chapter by chapter, with the slips to watch for.", "Class 10 · CBSE", "c10"),
 ("class-10-science-quick-revision", "Class 10 Science quick revision", "Reactions, light, electricity and biology facts on two pages.", "Class 10 · CBSE", "c10"),
 ("class-10-maths-practice-paper", "Class 10 Maths practice paper", "20 questions for 40 marks, with every answer worked out.", "Class 10 · CBSE", "c10"),
 ("class-6-to-8-maths-skills-check", "Class 6 to 8 Maths skills check", "21 questions in three levels that show which older skill needs work.", "Class 6–8 · All boards", "c68"),
 ("student-study-planner", "Student study planner", "Weekly timetable, 6-week exam countdown and a mistake log to print.", "All classes", "all"),
 ("parents-exam-season-guide", "Parents’ exam season guide", "What to say, what to skip, and 10 questions to ask the teacher.", "For parents", "par"),
]
def pages(slug):
    o = subprocess.run(["pdfinfo", SITE / f"downloads/{slug}.pdf"], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", o)[1])
def meta(slug):
    n = pages(slug); return f"PDF · {n} page{'s' if n > 1 else ''} · {round((SITE / f'downloads/{slug}.pdf').stat().st_size / 1024)} KB"
I = lambda d: f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
DOWN, SHARE, COPY = I("M12 4v11M7 11l5 5 5-5M5 20h14"), I("M12 15V4M8 8l4-4 4 4M5 13v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5"), I("M9 9h10v11H9zM5 15V4h10")
E = html.escape
def dl(slug, label, cls="btn"): return f'<a class="{cls}" href="/downloads/{slug}.pdf" download="vikars-academy-{slug}.pdf" aria-label="{E(label)}">{DOWN} Download PDF</a>'
def share(slug, title): return f'<button class="btn ghost" type="button" data-share="{slug}" data-title="{E(title)}" aria-label="Share {E(title)}">{SHARE} Share</button>'
def card(s, t, d, tag, f):
    return f'''<article class="fr-card" id="{s}" data-f="{f}">
  <a class="fr-cov" href="/downloads/{s}.pdf" target="_blank" rel="noopener" aria-label="Preview {E(t)}"><img src="/downloads/{s}.webp" alt="First page of {E(t)}" width="662" height="936" loading="lazy"></a>
  <div class="fr-b"><span class="fr-tag">{tag}</span><h3>{t}</h3><p>{d}</p><small>{meta(s)}</small><div class="fr-act">{dl(s, "Download " + t)}{share(s, t)}</div></div>
 </article>'''
def prompt_html():
    out = []
    for line in PROMPT.split("\n"):
        out.append(f"<b>{E(line)}</b>" if re.match(r"^(RULES|\d\. [A-Z ]+[0-9]*)$", line) else E(line))
    return "\n".join(out)

CSS = """
/* free resources */
.bp-hero{overflow-x:clip}
.fr-fan{position:relative;height:400px;max-width:480px;margin:0 auto;width:100%}
.fr-fan img{position:absolute;top:36px;left:50%;width:234px;height:auto;border-radius:12px;border:1px solid var(--line);box-shadow:0 24px 50px -24px rgba(34,73,46,.55);background:#fff}
.fr-fan img:nth-child(1){transform:translateX(-96%) rotate(-9deg)}.fr-fan img:nth-child(2){transform:translateX(-4%) rotate(9deg)}.fr-fan img:nth-child(3){transform:translateX(-50%) translateY(-14px)}
.fr-star{background:radial-gradient(120% 90% at 0% 0%,#2f5b3c 0,#22492E 55%,#1b3b25 100%);color:var(--c);border-radius:32px;padding:40px;display:grid;grid-template-columns:1fr 1.05fr;gap:40px;align-items:start}
.fr-star h2{color:var(--c);font-size:clamp(30px,4vw,44px);margin-top:10px}.fr-star h2 em{color:var(--gold)}
.fr-star .k{font:600 12px Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--gold)}
.fr-star .d{color:#d3dccf;margin-top:14px;font-size:17px}
.fr-star ol{list-style:none;margin:24px 0;padding:0;display:grid;gap:14px;counter-reset:n}
.fr-star li{counter-increment:n;display:grid;grid-template-columns:34px 1fr;gap:12px;font-size:15px;color:#dfe6db}
.fr-star li::before{content:counter(n);width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:var(--gold);color:var(--g);font:800 15px 'Inter Tight',sans-serif}
.fr-star li b{display:block;color:var(--c)}
.fr-star .btn{background:var(--gold);color:var(--g)}.fr-star .btn:hover{background:#e2c37f}
.fr-star .btn.ghost{background:transparent;color:var(--c);border:1px solid rgba(251,243,225,.35)}.fr-star .btn.ghost:hover{background:rgba(251,243,225,.1)}
.fr-star .warn{font-size:13px;color:#c9d3c5;margin-top:16px}
.fr-pr{background:var(--c);color:var(--ink);border-radius:22px;overflow:hidden}
.fr-ph{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 12px 12px 20px;border-bottom:1px solid var(--line);font:600 14px Inter,sans-serif;color:var(--g)}
.fr-star .fr-ph .btn{min-height:44px;padding:0 18px;background:var(--g);color:var(--c)}
.fr-pr pre{margin:0;padding:18px 20px 22px;max-height:440px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;font:13.5px/1.6 Inter,sans-serif}
.fr-pr pre b{color:var(--g)}
.fr-tabs{display:flex;justify-content:center;gap:8px;flex-wrap:wrap;margin-bottom:28px}
.fr-tabs button{min-height:46px;padding:0 20px;border-radius:99px;border:1px solid var(--line);background:var(--w);color:var(--g);font:600 14px Inter,sans-serif;cursor:pointer}
.fr-tabs button[aria-pressed=true]{background:var(--g);border-color:var(--g);color:var(--c)}
.fr-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.fr-card{background:var(--w);border:1px solid var(--line);border-radius:26px;overflow:hidden;display:flex;flex-direction:column;scroll-margin-top:90px}
.fr-card[hidden]{display:none}.fr-card:target{border-color:var(--gold);box-shadow:0 0 0 3px var(--gold)}
.fr-cov{display:block;height:230px;overflow:hidden;background:var(--c2);padding:24px 34px 0}
.fr-cov img{width:100%;height:auto;display:block;border-radius:10px 10px 0 0;box-shadow:0 14px 34px -14px rgba(34,73,46,.5);transition:transform .35s}
.fr-cov:hover img{transform:translateY(-8px)}
.fr-b{padding:20px 22px 22px;display:flex;flex-direction:column;flex:1}
.fr-tag{align-self:flex-start;font:600 12px Inter,sans-serif;background:#e4ebe1;color:var(--g);border-radius:99px;padding:5px 11px}
.fr-b h3{font-size:21px;line-height:1.15;margin:12px 0 6px}.fr-b p{color:var(--mut);font-size:15px;flex:1}
.fr-b small{color:var(--mut);margin-top:12px;font-size:13px}
.fr-act{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}.fr-act .btn{flex:1 1 auto;padding:0 16px;font-size:14px}
.fr-toast{position:fixed;left:50%;bottom:96px;transform:translate(-50%,20px);background:var(--ink);color:#fff;padding:12px 20px;border-radius:99px;font:600 14px Inter,sans-serif;opacity:0;pointer-events:none;transition:.25s;z-index:60;white-space:nowrap}
.fr-toast.on{opacity:1;transform:translate(-50%,0)}
@media(prefers-reduced-motion:reduce){.fr-cov:hover img{transform:none}}
@media(max-width:960px){.fr-star{grid-template-columns:1fr;padding:30px 26px}.fr-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){.fr-pr pre{max-height:320px}.fr-fan{height:290px}.fr-fan img{width:168px;top:26px}.fr-star{padding:26px 18px;border-radius:26px}.fr-grid{grid-template-columns:1fr}.fr-cov{height:200px}.fr-star .cta .btn{width:100%}}
"""
JS = """<script>
(function(){
 var t=document.querySelector('.fr-toast'),h;
 function say(m){t.textContent=m;t.classList.add('on');clearTimeout(h);h=setTimeout(function(){t.classList.remove('on')},2400)}
 function old(s){var a=document.createElement('textarea');a.value=s;a.setAttribute('readonly','');a.style.cssText='position:fixed;top:0;opacity:0';document.body.appendChild(a);a.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();return ok}
 function copy(s,m){function f(){say(old(s)?m:'Could not copy. Please select and copy it.')}
  if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(s).then(function(){say(m)},f);else f()}
 document.querySelectorAll('[data-share]').forEach(function(b){b.addEventListener('click',function(){
  var s=b.dataset.share,u=location.origin+'/free-resources'+(s?'#'+s:''),d={title:b.dataset.title,text:b.dataset.title+' (free from Vikar\\'s Academy)',url:u};
  if(navigator.share&&matchMedia('(pointer:coarse)').matches)navigator.share(d).catch(function(e){if(e.name!=='AbortError')copy(u,'Link copied')});else copy(u,'Link copied')})});
 document.querySelector('[data-copy]').addEventListener('click',function(){copy(document.getElementById('prompt-text').textContent,'Prompt copied. Now paste it in ChatGPT.')});
 var tabs=document.querySelectorAll('.fr-tabs button'),cards=document.querySelectorAll('.fr-card');
 tabs.forEach(function(b){b.addEventListener('click',function(){var f=b.dataset.f;
  tabs.forEach(function(x){x.setAttribute('aria-pressed',x===b)});
  cards.forEach(function(c){c.hidden=!(f==='*'||c.dataset.f===f||(c.dataset.f==='all'&&f!=='par'))})})});
})();
</script>
"""
TITLE = "Free Study Resources: Board Exam Prompt, Notes and Worksheets"
DESC = "Free PDFs for Classes 6 to 12: a prompt that finds repeated board exam questions, Class 10 Maths and Science sheets, practice papers and a study planner. No sign-up."
FAQ = [("Are these resources really free?", "Yes. Every PDF is free to download, print and share. You do not need to sign up or give a phone number."),
 ("Which boards are they for?", "The repeated-questions prompt, the study planner and the Class 6 to 8 skills check work for any board. The Class 10 Maths and Science sheets follow the CBSE 2026–27 syllabus. ICSE and State Board students can use them too, but should check the chapters against their own syllabus."),
 ("Does the prompt tell me the real exam questions?", "No. It counts what your own old papers asked and suggests what is likely. It is a prediction, so keep studying the full syllabus and check the counts against your papers."),
 ("Can teachers share these with students?", "Yes. Share the page link or print copies for your class. Please keep the Vikar’s Academy name on them.")]

s = (SITE / "guides/cbse-class-10-two-board-exams-2027.html").read_text()
old_t = re.search(r"<title>(.*?)</title>", s)[1]; old_d = re.search(r'<meta name="description" content="(.*?)"', s)[1]
s = s.replace("https://vikarsacademy.in/guides/cbse-class-10-two-board-exams-2027", URL, )
ld = {"@context": "https://schema.org", "@graph": [
 {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://vikarsacademy.in/"}, {"@type": "ListItem", "position": 2, "name": "Free resources", "item": URL}]},
 {"@type": "CollectionPage", "@id": URL, "name": TITLE, "description": DESC, "dateModified": UPDATED[0], "publisher": {"@type": "EducationalOrganization", "@id": "https://vikarsacademy.in/#org", "name": "Vikar's Academy", "url": "https://vikarsacademy.in/"},
  "hasPart": [{"@type": "LearningResource", "name": n, "description": d, "url": f"{URL}#{k}", "isAccessibleForFree": True, "inLanguage": "en", "encoding": {"@type": "MediaObject", "contentUrl": f"https://vikarsacademy.in/downloads/{k}.pdf", "encodingFormat": "application/pdf"}}
   for k, n, d in [(STAR, "Prompt to find repeated board exam questions", "A ready prompt that finds repeated questions in past papers, for any board, class and subject.")] + [(i[0], i[1], i[2]) for i in ITEMS]]},
 {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}
s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", s, flags=re.S)
s = s.replace(old_t, TITLE).replace(old_d, DESC).replace('content="article"', 'content="website"')
s = s.replace('<meta property="og:image" content="https://vikarsacademy.in/images/hero.webp">', '<meta property="og:image" content="https://vikarsacademy.in/images/free-resources-share.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')
s = s.replace("\n</style>", CSS + "\n</style>", 1)
ARROW = '<svg class="i" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
main = f'''<main>
<section class="bp-hero"><div class="wrap">
 <div class="bp-crumb" role="navigation" aria-label="Breadcrumb"><a href="/">Home</a> / Free resources</div>
 <div class="hgrid">
  <div>
   <span class="kick">Free downloads</span>
   <h1>Free <em>study resources</em> for Classes 6 to 12</h1>
   <p class="lead">Exam prompts, formula sheets, practice papers and planners. Download, print and share. No sign-up needed.</p>
   <div class="cta"><a class="btn" href="#all">See all resources {ARROW}</a><button class="btn ghost" type="button" data-share="" data-title="Free study resources">{SHARE} Share this page</button></div>
  </div>
  <div class="fr-fan" aria-hidden="true"><img src="/downloads/class-10-maths-formula-sheet.webp" alt=""><img src="/downloads/class-10-science-quick-revision.webp" alt=""><img src="/downloads/{STAR}.webp" alt=""></div>
 </div>
</div></section>
<section style="padding-top:20px"><div class="wrap">
 <div class="fr-star" id="{STAR}">
  <div>
   <span class="k">Most useful before boards</span>
   <h2>Find the <em>repeated questions</em> in board exams</h2>
   <p class="d">A ready prompt that reads your past papers and lists what comes up again and again. It works for any board, class and subject.</p>
   <ol><li><span><b>Collect</b>Download the last 4 to 5 years of question papers, and the sample paper if you have it.</span></li><li><span><b>Upload</b>Open a new ChatGPT chat and attach all the papers. Use clear PDFs, not blurry scans.</span></li><li><span><b>Paste and send</b>Copy the prompt, fill in your board, class and subject, and send it.</span></li></ol>
   <div class="cta">{dl(STAR, "Download the repeated questions prompt")}{share(STAR, "Find repeated board exam questions")}</div>
   <p class="warn">This is a prediction from old papers, not the real paper. Keep studying the full syllabus.</p>
  </div>
  <div class="fr-pr"><div class="fr-ph"><span>The prompt</span><button class="btn" type="button" data-copy>{COPY} Copy prompt</button></div><pre id="prompt-text" tabindex="0" aria-label="Prompt text">{prompt_html()}</pre></div>
 </div>
</div></section>
<section id="all" style="padding-top:10px"><div class="wrap">
 <div class="sh"><h2>Sheets, papers and <em>planners</em></h2><p>Pick a class, then download or share any PDF.</p></div>
 <div class="fr-tabs" role="group" aria-label="Filter resources"><button type="button" data-f="*" aria-pressed="true">All</button><button type="button" data-f="c68" aria-pressed="false">Class 6–8</button><button type="button" data-f="c10" aria-pressed="false">Class 10</button><button type="button" data-f="par" aria-pressed="false">For parents</button></div>
 <div class="fr-grid">{"".join(card(*i) for i in ITEMS)}</div>
 <p class="src" style="text-align:center;margin-top:24px">Class 10 sheets follow the <a href="https://cbseacademic.nic.in/curriculum_2027.html" target="_blank" rel="noopener">CBSE 2026–27 syllabus</a>. Last updated {UPDATED[1]}.</p>
</div></section>
<section style="padding-top:10px"><div class="wrap">
 <div class="sh"><h2>Good to <em>know</em></h2></div>
 <div class="faq">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)}</div>
</div></section>
<section style="padding-top:10px"><div class="wrap">
 <div class="bp-cta"><div><h2>Stuck on a chapter?</h2><p>Bring it to a free live class with a teacher who knows your board.</p></div><a class="btn gold" href="/#demo">Book a free demo {ARROW}</a></div>
</div></section>
<div class="word g3" aria-hidden="true"><span class="wt">VIKAR’S ACADEMY</span></div>
</main>'''
s = re.sub(r"<main>.*?</main>", lambda m: main, s, flags=re.S)
s = s.replace("</body>", '<div class="fr-toast" role="status" aria-live="polite"></div>\n' + JS + "</body>")
(SITE / "free-resources.html").write_text(s)
