#!/usr/bin/env python3
"""Builds omeora.com's pages from shared parts. Run: python3 build.py <site dir>"""
import html, json, os, re, sys

SITE = sys.argv[1]
BASE = "https://omeora.com"
APP = "https://app.omeora.com/"
DATE = "2026-11-30"

ICONS = {
 "read": '<path d="M2 5.5C4.5 4 8 4 12 6c4-2 7.5-2 10-.5V19c-2.5-1.5-6-1.5-10 .5-4-2-7.5-2-10-.5z"/><path d="M12 6v13.5"/>',
 "hebrew": '<path d="M4 7V5h10v2M9 5v14M6.5 19h5"/><path d="m14 13 3.5 6 3.5-6M15.2 16.5h4.6"/>',
 "askai": '<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
 "methods": '<path d="M9 4h6M12 4v4"/><circle cx="12" cy="14" r="6"/><path d="M12 11v3l2 1.5"/>',
 "studies": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H12v16H6.5A2.5 2.5 0 0 0 4 21.5z"/><path d="M20 5.5A2.5 2.5 0 0 0 17.5 3H12v16h5.5a2.5 2.5 0 0 1 2.5 2.5zM15 7h2.5M15 10h2.5"/>',
 "memory": '<path d="M12 21s-7-4.4-9.2-9A5.2 5.2 0 0 1 12 6.6 5.2 5.2 0 0 1 21.2 12C19 16.6 12 21 12 21z"/>',
 "journal": '<path d="M5 3.5h11a3 3 0 0 1 3 3v14H8a3 3 0 0 1-3-3z"/><path d="M5 17.5a3 3 0 0 1 3-3h11M9 7.5h6M9 10.5h4"/>',
}

def icon(k):
    return ('<div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ICONS[k] + '</svg></div>')

def clip(k, label, lazy=True):
    return (f'<div class="mini"><video class="clip" data-src="/assets/clips/{k}.mp4" poster="/assets/clips/{k}.webp" '
            f'muted loop playsinline preload="none" aria-label="{html.escape(label)}"></video></div>')

PAGES = [
 ("bible-chapter-context", "Bible chapter context", "The world behind every chapter"),
 ("hebrew-greek-word-study", "Hebrew and Greek word study", "The original words, made simple"),
 ("soap-bible-study", "SOAP Bible study", "A guided way to study a passage"),
 ("bible-verse-memorization", "Bible verse memorization", "Hide the Word in your heart"),
]

# Google Analytics with Consent Mode v2. Visitors whose time zone is in Europe are asked first
# (site.js shows the banner) and GA only loads on their yes. Google also defaults analytics to
# denied for EEA, UK and Swiss IPs. Ads storage is always denied.
GA_HEAD = r'''<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
(function(){
var ID="G-17V966FWCZ",EU=["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"];
gtag("consent","default",{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"granted"});
gtag("consent","default",{analytics_storage:"denied",region:EU});
var tz="";try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||""}catch(e){}
var ask=/^(Europe|Arctic)\//.test(tz)||/^Atlantic\/(Reykjavik|Canary|Madeira|Azores|Faroe)$/.test(tz);
var m=document.cookie.match(/(?:^|; )omeora_consent=(granted|denied)/),c=m?m[1]:"";
if(c)gtag("consent","update",{analytics_storage:c});
gtag("js",new Date());gtag("config",ID,{allow_google_signals:false,allow_ad_personalization_signals:false});
var ga=window.omeoraGA={ask:ask,choice:c,load:function(){if(ga.loaded)return;ga.loaded=1;var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id="+ID;document.head.appendChild(s)}};
if(c==="granted"||(!ask&&c!=="denied"))ga.load();
})();
</script>
'''

def head(title, desc, path, extra_ld):
    url = BASE + path
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in extra_ld)
    t, d = html.escape(title), html.escape(desc)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{GA_HEAD}<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#11161F">
<meta name="color-scheme" content="dark">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Omeora">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Omeora lamp logo: Bible study companion">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{BASE}/og-image.png">
<script>document.documentElement.className="js"</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v=6">
{ld}
</head>
<body>
<header id="top">
  <div class="wrap bar">
    <a href="/" aria-label="Omeora home"><img src="/assets/wordmark.svg" alt="omeora, Bible study companion" width="138" height="34"></a>
    <nav aria-label="Main">
      <a class="lnk" href="/#features">Features</a>
      <a class="lnk" href="/#nudges">Nudges</a>
      <a class="lnk" href="/#ai">How the AI works</a>
      <a class="lnk" href="/#faq">FAQ</a>
      <a class="btn btn-gold" href="/#join">Get early access</a>
    </nav>
  </div>
</header>
'''

FOOT = f'''
<footer>
  <div class="wrap foot">
    <div>
      <img src="/assets/wordmark.svg" alt="omeora" width="122" height="30" loading="lazy">
      <p>A Bible study app for everyday believers. © 2026 Omeora</p>
    </div>
    <div>
      <h4>Study with Omeora</h4>
      <nav aria-label="Study guides">
        {''.join(f'<a href="/{s}/">{html.escape(n)}</a>' for s, n, _ in PAGES)}
      </nav>
    </div>
    <div>
      <h4>Omeora</h4>
      <nav aria-label="Footer">
        <a href="/#faq">FAQ</a>
        <a href="/#believe">What we believe</a>
        <a href="{APP}">Sign in</a>
        <a href="{APP}privacy">Privacy</a>
        <a href="{APP}terms">Terms</a>
        <button type="button" class="foot-btn" data-cookie-settings>Cookie settings</button>
      </nav>
    </div>
  </div>
</footer>
<script src="/assets/site.js?v=5" defer></script>
</body>
</html>
'''

def strip_tags(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()

def faq_block(items, cls="faq"):
    out = [f'<div class="{cls}">']
    for q, a in items:
        out.append(f'<details><summary>{html.escape(q)}</summary><div class="a">{a}</div></details>')
    out.append("</div>")
    return "\n".join(out)

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(strip_tags(a))}}
        for q, a in items]}

# --------------------------------------------------------------------------- home
FEATURES = [
 dict(k="read", title="Read with the setting", page="bible-chapter-context", more="How chapter context works",
      p="Every chapter of all 66 books opens with a Setting card: who wrote it, when, and what was going on.",
      ticks=["Maps for the Gospels and Acts: tap a place to see what happened there",
             "Go Deeper for background, key themes and questions to live it out",
             "Cross-references and three free translations: BSB, WEB and KJV"],
      label="Opening Genesis 1 and its Setting card"),
 dict(k="hebrew", title="Hebrew and Greek", page="hebrew-greek-word-study", more="How word study works",
      p="Tap any word in any verse to see the Hebrew or Greek behind the English.",
      ticks=["How to say it, and what it means in this verse",
             "Its form, like tense and person, in plain words",
             "Where else the Bible uses it"],
      label="Tapping a word to see the Hebrew behind it"),
 dict(k="askai", title="Ask AI anything", ai=True, href="#ai", more="How the AI stays grounded",
      p="Ask the questions you'd feel awkward asking out loud, about the verse in front of you or anything in Scripture.",
      ticks=["Every verse Ora cites opens in your Bible, so you can check it",
             "Fair on questions Christians disagree about",
             "5 free questions a day"],
      label="Asking a question in Ask AI"),
 dict(k="methods", title="Study methods that slow you down", page="soap-bible-study", more="How SOAP Bible study works",
      p="Walk through a passage one step at a time with SOAP, Prayerful reading or Inductive study.",
      ticks=["Hints that point you back to the text, never the answer",
             "Reflect with AI on what you wrote",
             "Every study saved so you can come back to it"],
      label="Choosing a study method for Mark 10:45"),
 dict(k="studies", title="Guided studies, one day at a time", more=None, wide=True,
      p="13 guided studies, each 5 to 8 days, from Meet Jesus in John to Peace for Anxious Hearts. Every day is a short passage and two questions to sit with.",
      ticks=["Each study has its own illustrated cover",
             "An info page shows what to expect before you start",
             "Save one for later and pick up where you left off"],
      covers=[("meet-jesus-john","Meet Jesus in John"),("psalms-of-comfort","Psalms of Comfort"),
              ("big-story","The Big Story of the Bible"),("peace-anxious-hearts","Peace for Anxious Hearts"),
              ("sermon-on-the-mount","The Sermon on the Mount"),("who-god-says","Who God Says You Are")]),
 dict(k="memory", title="Hide the Word in your heart", page="bible-verse-memorization", more="How verse memorization works",
      p="Memorize verses with reviews timed to come back right before you'd forget.",
      ticks=["Listen, first letters and fill in the blank",
             "Lists, challenges and a memory streak",
             "A daily review reminder, if you want one"],
      label="Practicing John 3:16 with fill in the blanks"),
 dict(k="journal", title="A private journal", more=None,
      p="Write what God is showing you, in one place that's only yours. Come back to a verse and your notes, highlights and Ask AI answers are waiting there, like the margins of a paper Bible.",
      ticks=["Suggest verses that speak to an entry",
             "Your notes, highlights and saved answers together",
             "Saved to your account, so it's there on every device"],
      label="Writing a journal entry and adding suggested verses"),
]

def feature_card(f):
    ticks = "".join(f"<li>{html.escape(t)}</li>" for t in f["ticks"])
    link = ""
    if f.get("page"):
        link = f'<a class="more" href="/{f["page"]}/">{html.escape(f["more"])} <span aria-hidden="true">→</span></a>'
    elif f.get("href"):
        link = f'<a class="more" href="{f["href"]}">{html.escape(f["more"])} <span aria-hidden="true">→</span></a>'
    ai = " ai" if f.get("ai") else ""
    if f.get("wide"):
        ai += " wide"
        media = '<ul class="covers">' + "".join(
            f'<li><img src="/assets/covers/{c}.jpg" width="480" height="270" loading="lazy" alt=""><span>{html.escape(t)}</span></li>'
            for c, t in f["covers"]) + "</ul>"
    else:
        media = clip(f["k"], f["label"])
    return f'''        <article class="show f{ai} reveal">
          <div>
            {icon(f["k"])}
            <h3>{html.escape(f["title"])}</h3>
            <p>{html.escape(f["p"])}</p>
            <ul class="ticks">{ticks}</ul>
            {link}
          </div>
          {media}
        </article>'''

HOME_FAQ = [
 ("What is Omeora?",
  "<p>Omeora is a Bible study app for everyday believers. It shows you the setting behind every chapter, lets you tap any word to see the Hebrew or Greek, answers your questions with Scripture, walks you through guided studies and study methods, maps the places in the Gospels and Acts, helps you memorize verses and keeps a private journal. You can also save a nudge you felt, in your own words. It runs in your web browser on any phone, tablet or computer.</p>"),
 ("Is Omeora free?",
  "<p>Yes. Reading, Setting cards, maps, Hebrew and Greek, guided studies, study methods, memorization and the journal are all free, along with 5 Ask AI questions a day. Omeora Plus, for $4.99 a month or $39.99 a year, will add more Ask AI each day. It isn't available yet.</p>"),
 ("Which Bible translations does Omeora use?",
  "<p>Omeora has three free translations: the Berean Standard Bible (BSB), the World English Bible (WEB) and the King James Version (KJV). The Hebrew and Greek word study follows the BSB.</p>"),
 ("Can I check the verses Ora cites?",
  "<p>Yes. Every verse Ora cites opens right in your Bible, so you can check it for yourself. Ora treats the Bible as the final standard and says plainly when an idea goes beyond the text. On questions faithful Christians disagree about, it lays out the main views and the passages behind each. Ora can still be wrong, so read the verses and talk big questions through with your pastor or church.</p>"),
 ("What is a nudge?",
  "<p>A nudge is a prompting you felt from the Holy Spirit, saved in your own words in one line, with a time you pick to be reminded. Later you mark it Did it, Not yet, or Let it go. There are no streaks and no guilt. That prompting is between you and God. Omeora and Ora never tell you what God is saying.</p>"),
 ("Who is Omeora for?",
  "<p>Everyday Christians, whether you're just starting to read the Bible or have read it for years. You don't need to be a pastor or a scholar. If you've ever finished a chapter and wondered what it meant, Omeora is for you.</p>"),
 ("Does Omeora work on my phone?",
  "<p>Yes. Omeora runs in your phone's web browser, with nothing to download. Add it to your Home Screen and it opens like an app. It works on tablets and computers too, and your progress follows you when you sign in.</p>"),
 ("Is my journal private?",
  "<p>Yes. Your journal, notes and studies are yours. They're saved to your own account so they're there on every device, and only you can see them. The AI only sees a journal entry when you tap Suggest verses on it, and that text isn't kept in our logs.</p>"),
 ("How do I get in?",
  f'<p>Omeora is opening to a small group first. <a href="#join">Leave your email</a> and we\'ll let you know when your spot opens. Already invited? <a href="{APP}">Sign in here</a>.</p>'),
 ("What does Omeora mean?",
  "<p>Omeora comes from two Hebrew words: omeq, meaning depth, and ora, meaning light. It's pronounced oh-may-or-ah, said smoothly with no stress on any one part. The idea is going deeper into God's Word and seeing it more clearly.</p>"),
 ("What does Omeora believe?",
  '<p>Omeora holds to the historic Christian faith summarized in the Apostles\' Creed, with the Bible as the final standard for everything it teaches. You can read <a href="#believe">what we believe</a> in full.</p>'),
]

def build_home():
    ld = [
      {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Omeora",
       "alternateName": "Omeora: Bible study companion", "applicationCategory": "EducationalApplication",
       "applicationSubCategory": "Bible study app", "operatingSystem": "Web, iOS, Android (in the browser)",
       "url": BASE + "/", "image": BASE + "/og-image.png",
       "description": "A Bible study app for everyday believers. Understand Scripture and live out what you believe: the setting behind every chapter, Hebrew and Greek word study, guided studies and study methods, Ask AI with every cited verse opening in your Bible, nudges you save in your own words, verse memorization and a private journal.",
       "offers": [{"@type": "Offer", "name": "Free", "price": "0", "priceCurrency": "USD"}]},
      {"@context": "https://schema.org", "@type": "Organization", "name": "Omeora", "url": BASE + "/",
       "logo": BASE + "/apple-touch-icon.png"},
      {"@context": "https://schema.org", "@type": "WebSite", "name": "Omeora", "url": BASE + "/"},
      faq_ld(HOME_FAQ),
    ]
    out = head("Omeora: The Bible study app for everyday believers",
               "Omeora is a Bible study app for everyday believers. Understand Scripture. Live out what you believe. See the setting behind every chapter, tap any word for the Hebrew and Greek, and open any verse Ora cites so you can check it.",
               "/", ld)
    out += f'''
<main>
  <div class="hero">
    <div class="wrap hero-grid">
      <div>
        <p class="eyebrow">For everyday believers</p>
        <h1>Understand Scripture. <em>Live out what you believe.</em></h1>
        <p class="lede">A Bible study app that helps you understand what you read.</p>
        <div class="ctas">
          <a class="btn btn-gold" href="#join">Get early access</a>
          <a class="btn btn-ghost" href="#features">See what's inside</a>
        </div>
        <ul class="facts"><li>Free to start</li><li>All 66 books</li><li>BSB, WEB and KJV</li><li>Any phone, tablet or computer</li></ul>
        <p class="note">Already invited? <a href="{APP}">Sign in</a></p>
      </div>
      <div class="phone">
        <video id="film" src="/assets/omeora-launch.mp4" poster="/assets/omeora-launch-poster.jpg" autoplay muted loop playsinline preload="metadata" aria-label="A 30 second look at Omeora"></video>
        <button class="sound" id="sound" type="button" aria-pressed="false">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4V5z"/><path id="wave" d="m22 9-6 6M16 9l6 6"/></svg>
          <span>Sound on</span>
        </button>
      </div>
    </div>
  </div>

  <section id="features" class="alt">
    <div class="wrap">
      <div class="head reveal">
        <p class="eyebrow">What's inside</p>
        <h2>Everything you need to read, understand and remember.</h2>
        <p>Study tools that go deep, made simple enough to open every morning.</p>
      </div>
      <div class="shows">
{chr(10).join(feature_card(f) for f in FEATURES)}
      </div>
    </div>
  </section>

  <section id="nudges">
    <div class="wrap nudge">
      <div class="nudge-copy reveal">
        <p class="eyebrow">Nudges</p>
        <h2>A nudge you felt.</h2>
        <p>Save a prompting you felt from the Holy Spirit, to do something or to hold back, in one line of your own words. Pick a time to be reminded, then mark it Did it, Not yet, or Let it go, with no streaks and no guilt.</p>
        <p>That prompting is between you and God. Omeora and Ora never tell you what God is saying.</p>
      </div>
      <figure class="nudge-card reveal">
        <p class="nudge-kicker">Example</p>
        <p class="nudge-line">Invite my neighbor to church</p>
        <p class="nudge-when">Saturday morning</p>
        <div class="nudge-actions">
          <span>Did it</span>
          <span>Not yet</span>
          <span>Let it go</span>
        </div>
      </figure>
    </div>
  </section>

  <section id="ai" class="ai-sec">
    <div class="wrap">
      <div class="head reveal">
        <p class="eyebrow">How the AI works</p>
        <h2>An AI study partner that <em>points you back to the Bible.</em></h2>
        <p>Ora, in Ask AI, is there to help you understand Scripture, not to replace it. Here's how it's built to stay grounded.</p>
      </div>
      <div class="grid2">
        <div class="card reveal"><p class="num">01</p><h3>Scripture first</h3><p>Every verse Ora cites opens right in your Bible, so you can check it for yourself.</p></div>
        <div class="card reveal"><p class="num">02</p><h3>The Bible is the final standard</h3><p>When an answer leans on tradition or scholarship beyond the text, it says so plainly. Its baseline is the historic faith of the Apostles' Creed.</p></div>
        <div class="card reveal"><p class="num">03</p><h3>Fair on open questions</h3><p>On things faithful Christians disagree about, like baptism or the end times, it lays out the main views and the passages behind each instead of picking a side.</p></div>
        <div class="card reveal"><p class="num">04</p><h3>It doesn't do the study for you</h3><p>In a study, hints point you to something in the passage so you do the noticing. For big life questions, it encourages you to talk with your pastor and church.</p></div>
      </div>
      <p class="aside reveal">The study content in the app, like Setting cards and Go Deeper, is drafted with AI help and then reviewed by hand before it goes in.</p>
    </div>
  </section>

  <section class="alt">
    <div class="wrap">
      <div class="head reveal">
        <p class="eyebrow">Who it's for</p>
        <h2>Made for everyday believers.</h2>
        <p>You don't need to be a pastor or a professor. Omeora is for you, on a Tuesday morning, with fifteen minutes and an honest question.</p>
      </div>
      <div class="grid2">
        <div class="card reveal"><h3>Just getting started</h3><p>Not sure where to begin, or what a passage even means? Start with a guided reading, ask anything without judgment, and build a habit that sticks.</p></div>
        <div class="card reveal"><h3>Ready to go deeper</h3><p>Been reading for years? Dig into the original words, cross-references and the world behind each chapter, and keep the verses that matter close.</p></div>
      </div>
    </div>
  </section>

  <section id="pricing">
    <div class="wrap">
      <div class="head reveal">
        <p class="eyebrow">Pricing</p>
        <h2>Free to start, and free to keep using.</h2>
        <p>Everything you need to study is free. Plus will add more Ask AI for people who use it every day.</p>
      </div>
      <div class="plans">
        <div class="plan reveal">
          <h3>Free</h3>
          <p class="price">$0</p>
          <p class="sub">Everything you need to study</p>
          <ul class="ticks">
            <li>Every chapter with its Setting card and Go Deeper</li>
            <li>Hebrew and Greek for every verse</li>
            <li>SOAP, Prayerful reading and Inductive studies</li>
            <li>Verse memorization and a private journal</li>
            <li>5 Ask AI questions a day, plus a bonus when you finish a study</li>
          </ul>
        </div>
        <div class="plan plus reveal">
          <h3>Plus <span class="tag">On the way</span></h3>
          <p class="price">$4.99 <small>a month</small></p>
          <p class="sub">or $39.99 a year</p>
          <ul class="ticks">
            <li>Everything in Free</li>
            <li>More Ask AI questions every day</li>
            <li>More study hints and reflections</li>
            <li>Helps keep Omeora free for everyone</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section id="story" class="alt">
    <div class="wrap story-grid">
      <div class="story reveal">
        <p class="eyebrow">Our story</p>
        <h2>Why Omeora exists.</h2>
        <p>For a long time I'd finish a chapter of the Bible and realize I couldn't really tell you what it meant, or why it mattered to the people who first heard it. The tools that could help were mostly made for pastors and professors. The apps made for everyone else tended to stay on the surface.</p>
        <p>Omeora is what I wanted in between: a companion that shows you the world behind each chapter, opens up the original words, welcomes your honest questions, and helps you slow down long enough for the Word to sink in.</p>
        <p class="sig">Josh, founder of Omeora</p>
      </div>
      <div id="believe" class="reveal">
        <p class="eyebrow">What we believe</p>
        <h2>Grounded in the historic faith.</h2>
        <ul class="beliefs">
          <li>The Bible is God's Word and the final standard for everything Omeora teaches.</li>
          <li>There is one God, eternally Father, Son and Holy Spirit.</li>
          <li>Jesus Christ is God the Son made man: a real, historical person, born of the virgin Mary, who lived without sin.</li>
          <li>Jesus died for our sins, rose from the dead and is coming again.</li>
          <li>We are saved by grace through faith in Jesus alone, not by anything we do.</li>
          <li>We're evangelical and non-denominational, aligned with the Apostles' Creed. Where faithful Christians differ, Omeora shows the views fairly instead of taking sides.</li>
        </ul>
      </div>
    </div>
  </section>

  <section id="faq">
    <div class="wrap">
      <div class="head reveal">
        <p class="eyebrow">Questions</p>
        <h2>Frequently asked questions</h2>
      </div>
      {faq_block(HOME_FAQ)}
    </div>
  </section>

  <section class="alt">
    <div class="wrap verse reveal">
      <img src="/assets/mark.svg" alt="" width="52" height="52" loading="lazy">
      <blockquote>“Your word is a lamp to my feet and a light to my path.”</blockquote>
      <cite>Psalm 119:105</cite>
    </div>
  </section>

{join_section("landing")}
</main>
'''
    out += FOOT
    write("index.html", out)

def join_section(source):
    return f'''  <section class="join" id="join">
    <div class="wrap">
      <div class="join-box reveal">
        <p class="eyebrow">Early access</p>
        <h2>Be among the first in.</h2>
        <p>Omeora is opening to a small group first. Leave your email and we'll let you know as soon as there's a spot for you.</p>
        <form id="join-form" data-source="{source}" novalidate>
          <label for="email" class="hp">Email address</label>
          <input id="email" name="email" type="email" inputmode="email" autocomplete="email" placeholder="you@example.com" required maxlength="254">
          <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
          <button class="btn btn-gold" type="submit">Get early access</button>
        </form>
        <p class="msg" id="msg" role="status" aria-live="polite"></p>
        <p class="note">Already invited? <a href="{APP}">Sign in</a></p>
      </div>
    </div>
  </section>'''

# --------------------------------------------------------------------------- feature pages
def build_page(slug, name, kicker, title, desc, h1, lede, clipk, cliplabel, body, faq):
    path = f"/{slug}/"
    ld = [
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Omeora", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": BASE + path}]},
      {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": BASE + path,
       "isPartOf": {"@type": "WebSite", "name": "Omeora", "url": BASE + "/"}, "dateModified": DATE},
      faq_ld(faq),
    ]
    others = "".join(f'<a href="/{s}/">{html.escape(n)}<span>{html.escape(k)}</span></a>' for s, n, k in PAGES if s != slug)
    out = head(title, desc, path, ld)
    out += f'''
<main>
  <div class="page-hero">
    <div class="wrap">
      <p class="crumbs"><a href="/">Omeora</a> <span aria-hidden="true">/</span> {html.escape(name)}</p>
      <p class="eyebrow">{html.escape(kicker)}</p>
      <h1>{h1}</h1>
      <p class="lede">{lede}</p>
      <div class="ctas"><a class="btn btn-gold" href="#join">Get early access</a><a class="btn btn-ghost" href="/#features">All features</a></div>
    </div>
  </div>
  <section style="padding-top:24px">
    <div class="wrap page-grid">
      <div class="prose">
{body}
        <h2>Common questions</h2>
        {faq_block(faq)}
        <h2>Keep exploring</h2>
        <div class="related">{others}</div>
      </div>
      {clip(clipk, cliplabel)}
    </div>
  </section>
{join_section(slug[:40])}
</main>
'''
    out += FOOT
    write(f"{slug}/index.html", out)

def write(rel, text):
    p = os.path.join(SITE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as fh:
        fh.write(text)

build_home()

build_page("bible-chapter-context", "Bible chapter context", "Bible chapter context",
  "Bible chapter context: who wrote it, when and why · Omeora",
  "Understand any chapter of the Bible by seeing its setting: who wrote it, when, to whom and what was happening. Omeora gives every chapter of all 66 books a Setting card and Go Deeper notes.",
  "See the context of <em>every chapter</em> in the Bible.",
  "A verse makes more sense when you know who wrote it, who first heard it and what was going on. Omeora opens every chapter of all 66 books with that setting, before you read a word.",
  "read", "Opening Genesis 1 and its Setting card",
  '''        <h2>Why context changes how you read</h2>
        <p>The Bible was written over many centuries, in different places, to real people facing real situations. Paul's letter to the Philippians reads differently once you know he wrote it from prison. The Psalms of lament land differently when you know what David was running from. Reading a chapter in its setting is one of the simplest ways to understand it the way its first readers did.</p>
        <h2>What you get with every chapter</h2>
        <ul>
          <li><strong>A Setting card</strong> that opens the chapter: who wrote it, roughly when, who it was for, and what was happening at the time.</li>
          <li><strong>Go Deeper</strong> for more background, the key themes of the chapter, and a few questions to help you apply it.</li>
          <li><strong>Section headings</strong> that show how the chapter flows, so you can see where one thought ends and the next begins.</li>
          <li><strong>Cross-references</strong> to related passages, so you can let Scripture explain Scripture.</li>
          <li><strong>Three free translations</strong>: the Berean Standard Bible, the World English Bible and the King James Version.</li>
        </ul>
        <h2>How to use it</h2>
        <ol>
          <li>Open any chapter in Read. Its Setting card is at the top.</li>
          <li>Read the card first, then the chapter, with that picture in mind.</li>
          <li>Tap Go Deeper when you want more, or tap a verse to see its cross-references, its Hebrew or Greek, or to ask a question about it.</li>
        </ol>
        <p>The Setting cards and Go Deeper notes are drafted with AI help and reviewed by hand, with the Bible as the final standard.</p>''',
  [("What is the context of a Bible chapter?",
    "<p>A chapter's context is its setting: who wrote it, when and where, who it was written to, and what was happening at the time. Knowing the context helps you understand what the passage meant to its first readers, which is the best starting point for understanding what it means today.</p>"),
   ("Does Omeora have context for every chapter?",
    "<p>Yes. Every chapter of all 66 books, from Genesis to Revelation, has a Setting card and Go Deeper notes.</p>"),
   ("Is it free?",
    "<p>Yes. Setting cards, Go Deeper, cross-references and all three translations are free in Omeora.</p>")])

build_page("hebrew-greek-word-study", "Hebrew and Greek word study", "Hebrew and Greek word study",
  "Hebrew and Greek Bible word study, made simple · Omeora",
  "Tap any word in the Bible to see the Hebrew or Greek behind it: how to say it, what it means in that verse, its form and where else it appears. No seminary degree needed.",
  "Hebrew and Greek word study, <em>without the seminary degree.</em>",
  "The Old Testament was written mostly in Hebrew and the New Testament in Greek. In Omeora you can tap any word in any verse and see the original behind the English, explained in plain words.",
  "hebrew", "Tapping a word to see the Hebrew behind it",
  '''        <h2>Why the original words matter</h2>
        <p>Every English Bible is a translation, and some words carry more than one English word can hold. When Genesis 1:2 says the Spirit of God was hovering over the waters, the Hebrew word behind "hovering" shows up only three times in the Old Testament. Seeing where else it appears adds depth you'd never find in English alone. Word study is how you notice things like that.</p>
        <h2>What you see when you tap a word</h2>
        <ul>
          <li><strong>The original word</strong> in Hebrew, Aramaic or Greek, with how to say it.</li>
          <li><strong>What it means</strong>, and how the Berean Standard Bible translates it here.</li>
          <li><strong>Its form in plain words</strong>, like whether a verb is past or ongoing and who is doing it.</li>
          <li><strong>Where else it shows up</strong>, with a count of how often the Bible uses it.</li>
          <li><strong>Its Strong's number</strong>, if you want to look it up in other tools.</li>
        </ul>
        <h2>How to use it</h2>
        <ol>
          <li>Open any chapter and tap a verse.</li>
          <li>Choose Hebrew (or Greek in the New Testament) and tap any underlined word.</li>
          <li>Read what it means here, then follow it to other places the Bible uses the same word.</li>
        </ol>
        <p>It covers every verse from Genesis to Revelation, built from the Berean Standard Bible's interlinear and STEPBible's lexicons. It all runs right on your device, so it's instant and free.</p>''',
  [("Do I need to know Hebrew or Greek to use this?",
    "<p>No. Omeora explains each word in plain English: what it means, how to say it and what its form tells you. It's made for everyday readers, not language students.</p>"),
   ("Which Bible does the word study follow?",
    "<p>It follows the Berean Standard Bible (BSB), which is tagged word by word to the Hebrew, Aramaic and Greek, so you can see exactly which original word sits behind each English phrase.</p>"),
   ("Does it cover the whole Bible?",
    "<p>Yes. Every verse of the Old and New Testaments is covered, and it's free.</p>")])

build_page("soap-bible-study", "SOAP Bible study", "SOAP Bible study",
  "SOAP Bible study method: how to do it, step by step · Omeora",
  "Learn the SOAP Bible study method (Scripture, Observation, Application, Prayer) and do it step by step in Omeora, with gentle hints that point you back to the text. Also try Prayerful reading and Inductive study.",
  "The SOAP Bible study method, <em>one step at a time.</em>",
  "SOAP is a simple way to study a passage so it moves from your head to your heart: Scripture, Observation, Application and Prayer. Omeora walks you through each step and saves what you write.",
  "methods", "Choosing a study method for Mark 10:45",
  '''        <h2>What SOAP stands for</h2>
        <ul>
          <li><strong>Scripture.</strong> Read the passage slowly, and write out the verse or phrase that stands out to you.</li>
          <li><strong>Observation.</strong> Notice what it actually says. Who is speaking, to whom, and why? What words repeat? What does it show about God?</li>
          <li><strong>Application.</strong> Ask what this means for your life this week, starting from the passage's main point.</li>
          <li><strong>Prayer.</strong> Respond to God in your own words, using what you've just read.</li>
        </ul>
        <h2>How Omeora helps you do it</h2>
        <ol>
          <li>Tap a verse and choose Study this passage, then pick SOAP.</li>
          <li>Work through each step in your own words. If you're stuck, ask for a hint. Hints point you to something in the passage to look at, and they never write your answer for you.</li>
          <li>When you finish, tap Reflect with AI to hear back on what you wrote, with a couple of related passages to read next.</li>
          <li>Your study is saved, so you can come back to it anytime.</li>
        </ol>
        <h2>Want to go deeper? Try another method</h2>
        <p><strong>Prayerful reading</strong> (Read, Reflect, Respond, Rest) helps you slow down and pray through a short passage, staying anchored in what the text says. <strong>Inductive study</strong> (Observe, Interpret, Connect, Apply) helps you dig: the who, what, where and when, what it meant to its first readers, and how it connects to the rest of Scripture.</p>''',
  [("What is the SOAP Bible study method?",
    "<p>SOAP is a four-step way to study a Bible passage: Scripture (read it and write down what stands out), Observation (notice what it says), Application (what it means for your life) and Prayer (respond to God). It's simple enough for beginners and works for any passage.</p>"),
   ("How long does a SOAP study take?",
    "<p>Most people take 10 to 20 minutes for a short passage. It's meant to be done slowly, one step at a time.</p>"),
   ("Does the AI write my study for me?",
    "<p>No. Hints point you to something in the passage and ask a question or two, so you do the noticing and applying yourself. Reflect with AI only responds after you've written your own answers.</p>")])

build_page("bible-verse-memorization", "Bible verse memorization", "Bible verse memorization",
  "Bible verse memorization app with smart reviews · Omeora",
  "Memorize Bible verses with reviews timed to come back right before you'd forget, plus listening, first letters and fill in the blank. Free in Omeora.",
  "Memorize Bible verses <em>and keep them.</em>",
  "Learning a verse is the easy part. Keeping it is harder. Omeora brings each verse back for review right before you'd forget it, and mixes up how you practice so it sticks.",
  "memory", "Practicing John 3:16 with fill in the blanks",
  '''        <h2>How it works</h2>
        <p>Omeora uses spaced repetition, the same idea behind good flashcards. A new verse comes back often at first. Each time you get it right, it waits a little longer before the next review, so your time goes to the verses you're about to lose, not the ones you already know.</p>
        <h2>Ways to practice</h2>
        <ul>
          <li><strong>Listen</strong> to the verse read aloud.</li>
          <li><strong>First letters</strong>: see just the first letter of each word and say the rest.</li>
          <li><strong>Fill in the blank</strong>: fill in the missing words.</li>
        </ul>
        <h2>Stay with it</h2>
        <ul>
          <li><strong>Lists</strong> to group verses, like a passage you're learning or verses for hard days.</li>
          <li><strong>Challenges</strong> and a memory streak to keep you coming back.</li>
          <li><strong>A daily reminder</strong> when reviews are due, if you want one.</li>
        </ul>
        <h2>How to start</h2>
        <ol>
          <li>Tap any verse while you read and choose Memorize.</li>
          <li>Practice it a few ways the first day.</li>
          <li>Open Memory each day for the reviews that are due. Most days it takes a few minutes.</li>
        </ol>''',
  [("What's the best way to memorize Bible verses?",
    "<p>Short daily practice beats long cramming. Learn a verse a few different ways, then review it on a widening schedule, often at first and then less as it sticks. That's what spaced repetition does for you in Omeora.</p>"),
   ("How many verses should I learn at once?",
    "<p>Start with one or two. Omeora limits how many new verses it adds each day so your reviews stay manageable.</p>"),
   ("Is it free?",
    "<p>Yes. Verse memorization, reviews, lists and reminders are all free in Omeora.</p>")])

# sitemap
urls = ["/"] + [f"/{s}/" for s, _, _ in PAGES]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f"  <url><loc>{BASE}{u}</loc><lastmod>{DATE}</lastmod></url>" for u in urls]
sm.append("</urlset>\n")
write("sitemap.xml", "\n".join(sm))
print("built", len(urls), "pages")
