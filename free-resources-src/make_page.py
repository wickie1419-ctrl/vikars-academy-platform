#!/usr/bin/env python3
"""Builds site/free-resources.html from the shared look of the guide page.
The prompt text is in prompt.txt and its PDF is in site/downloads. Edit both, then run this file."""
import html, json, pathlib, re, subprocess
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
URL = "https://vikarsacademy.in/free-resources"
UPDATED = ("2027-01-01", "1 January 2027")
PROMPT = (pathlib.Path(__file__).parent / "prompt.txt").read_text().strip()
STAR = "board-exam-repeated-questions-prompt"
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
def prompt_html():
    out = []
    for line in PROMPT.split("\n"):
        out.append(f"<b>{E(line)}</b>" if re.match(r"^(RULES|\d\. [A-Z ]+[0-9]*)$", line) else E(line))
    return "\n".join(out)

CSS = """
/* free resources */
.bp-hero{overflow-x:clip}
.fr-fan{text-align:center}
.fr-fan img{width:270px;height:auto;border-radius:14px;border:1px solid var(--line);box-shadow:0 26px 54px -24px rgba(34,73,46,.55);transform:rotate(4deg)}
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
.fr-toast{position:fixed;left:50%;bottom:96px;transform:translate(-50%,20px);background:var(--ink);color:#fff;padding:12px 20px;border-radius:99px;font:600 14px Inter,sans-serif;opacity:0;pointer-events:none;transition:.25s;z-index:60;white-space:nowrap}
.fr-toast.on{opacity:1;transform:translate(-50%,0)}
@media(max-width:960px){.fr-star{grid-template-columns:1fr;padding:30px 26px}}
@media(max-width:640px){.fr-pr pre{max-height:320px}.fr-fan img{width:200px}.fr-star{padding:26px 18px;border-radius:26px}.fr-star .cta .btn{width:100%}}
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
})();
</script>
"""
TITLE = "Free Prompt to Find Repeated Board Exam Questions | Vikar's Academy"
DESC = "Free PDF and copy-paste prompt that finds repeated questions in your past board exam papers, for any board, class and subject. No sign-up."
FAQ = [("Is this really free?", "Yes. You can copy, download, print and share the prompt. You do not need to sign up or give a phone number."),
 ("Which boards and subjects does it work for?", "Any board, any class and any subject. It works from the papers you upload, so add 4 to 5 years of papers from your own board."),
 ("Does the prompt tell me the real exam questions?", "No. It counts what your own old papers asked and suggests what is likely. It is a prediction, so keep studying the full syllabus and check the counts against your papers."),
 ("Can teachers share this with students?", "Yes. Share the page link or print copies for your class. Please keep the Vikar’s Academy name on it.")]

s = (SITE / "guides/cbse-class-10-two-board-exams-2027.html").read_text()
old_t = re.search(r"<title>(.*?)</title>", s)[1]; old_d = re.search(r'<meta name="description" content="(.*?)"', s)[1]
s = s.replace("https://vikarsacademy.in/guides/cbse-class-10-two-board-exams-2027", URL, )
ld = {"@context": "https://schema.org", "@graph": [
 {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://vikarsacademy.in/"}, {"@type": "ListItem", "position": 2, "name": "Free resources", "item": URL}]},
 {"@type": "CollectionPage", "@id": URL, "name": TITLE, "description": DESC, "dateModified": UPDATED[0], "publisher": {"@type": "EducationalOrganization", "@id": "https://vikarsacademy.in/#org", "name": "Vikar's Academy", "url": "https://vikarsacademy.in/"},
  "hasPart": [{"@type": "LearningResource", "name": n, "description": d, "url": f"{URL}#{k}", "isAccessibleForFree": True, "inLanguage": "en", "encoding": {"@type": "MediaObject", "contentUrl": f"https://vikarsacademy.in/downloads/{k}.pdf", "encodingFormat": "application/pdf"}}
   for k, n, d in [(STAR, "Prompt to find repeated board exam questions", "A ready prompt that finds repeated questions in past papers, for any board, class and subject.")]]},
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
   <h1>Free <em>resources</em> for your board exams</h1>
   <p class="lead">Start with our prompt that finds repeated questions in past papers. Copy it, download it or share it. No sign-up needed.</p>
   <div class="cta"><a class="btn" href="#{STAR}">Get the prompt {ARROW}</a><button class="btn ghost" type="button" data-share="" data-title="Free board exam resources">{SHARE} Share this page</button></div>
  </div>
  <div class="fr-fan" aria-hidden="true"><img src="/downloads/{STAR}.webp" alt=""></div>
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
   <p class="warn" style="margin-top:6px">{meta(STAR)}</p>
  </div>
  <div class="fr-pr"><div class="fr-ph"><span>The prompt</span><button class="btn" type="button" data-copy>{COPY} Copy prompt</button></div><pre id="prompt-text" tabindex="0" aria-label="Prompt text">{prompt_html()}</pre></div>
 </div>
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
