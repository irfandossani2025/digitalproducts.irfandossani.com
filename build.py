from pathlib import Path
from html import escape,unescape
from html.parser import HTMLParser
import re,json,unicodedata,sys
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'site'
DOMAIN='https://digitalproducts.irfandossani.com'
NAME='Swipewire Designs'
SUPPORT='support@irfandossani.com'
CATS={'greetings':'Greetings','planning':'Planners & tools','printables':'Printables','wallpapers':'Wallpapers','3d':'3D print kits'}
shorts=[
'A Courtyard of Joy','The First Lantern','When the Clock Strikes','A Light in the Snow','Make a Wish','Frankincense at Dusk',
'Build Oman: Forts Collection','Nakhal Fort','Riyam Incense Burner Monument','Bahla Fort','Nizwa Fort','Focus Flip','Desk Reset Dock','Marking Station','Classroom Card Stand','Consult Room Nameplate','Clinic Dock','Dune Arch',
'Before You Book: Wedding Venue Kit','Midnight Drop','WhatsApp Event Invite Bundle','Oman Laptop Stickers','Bilingual Classroom Organiser','Oman Family Road Trip Planner','Eid Party Printables','Arabic-English Kids Learning Pack','Small Business Sales & Order Kit','Bilingual Wedding Invitation Suite','Oman Celebration Classroom Pack','Ramadan Kids Activity Pack','Cozy Botanical Sticker Sheet','Retro Tech Sticker Sheet','Oman National Day Sticker Sheet','Tropical Blue Mascot Stickers',
'Christmas Activity Pack for Kids','15-Minute Cleaning Planner','2027 Small Business Planner','Good Things Take Time Wall Art','100 Envelope Savings Tracker','Free Ramadan Tracker','Free Christmas Gift Tags',
'Invoice & Quote Template','Baby Shower Games Bundle','Bridal Shower Games Bundle','Ramadan Good Deeds for Kids','Kids Chore & Reward Chart','2027 Goal Setting Workbook','Savings Challenge Bundle',
'Christmas & Holiday Planner','Printable Christmas Gift Tags','2027 Printable Wall Calendar','Sage Green Wedding Sign Bundle','Retro Wall Art Set','Modern Resume & Cover Letter','Small Business Finance Tracker','Ramadan Planner 2027','Free Focus Starter Kit','Brandable Weekly Planner Notebook','Hyperlinked 2027 Digital Planner','2027 Social Media Content Planner'
]
keys='Gu5wv v5yKG n6KRt dM5Kj Q9a0k m5r4B S1Pdl 6QPBl swx9M GhTiY bc9xF 9Ft5h z3epv hyoBH FuMyI TPIKv tNfQk WQVqj 7Fchn CJmB4 9rUpA lbI7Q z3acM OBqsT 6Jy10 l8s3C Ny5ts FJH0m M75Ae 8xthU xRwhf exiNQ 489mT tWHEU XuNZl zqhYi hySC1 WeOUF L4Cn3 DRlIF sSx4c uQKqt p7VZf 1rYS3 Dj4zA e6JbR q7PaO mKfe2 Zhde2 t1ezj ycpne QDGLK lDE5H 0Z59r 34skW OzZEv 1SxYC 3jFsg KP9Oq bpvWw'.split()
label=dict(zip(keys,shorts,strict=True))
groups={
'greetings':set(keys[:5])|{'9rUpA','FJH0m'},
'wallpapers':{'m5r4B','CJmB4'},
'3d':set(keys[6:18]),
'planning':set('7Fchn OBqsT Ny5ts zqhYi hySC1 L4Cn3 DRlIF uQKqt e6JbR q7PaO mKfe2 Zhde2 ycpne 0Z59r 34skW OzZEv 1SxYC 3jFsg KP9Oq bpvWw'.split())
}
icon_paths={
'greetings':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
'planning':'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 8h8m-8 4h8m-8 4h5"/>',
'printables':'<path d="M6 8V3h12v5M7 16H3V9h18v7h-4M7 14h10v7H7z"/>',
'wallpapers':'<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M10 18h4m-4-11 2 2 3-3"/>',
'3d':'<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3zm0 18v-9m-8-4.5 8 4.5 8-4.5"/>'
}
def e(x):return escape(str(x),quote=True)
def slug(x):return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()).strip('-')
def icon(path):return '<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24">'+path+'</svg>'
def strip_markup(t):
    return unescape(re.sub(r'</?(?:p|br|em|u|strong|b|i)(?:\s[^>]*)?\s*/?>','\n',t,flags=re.I)).strip()
def compact(t,n):
    t=' '.join(t.split())
    if len(t)<=n:return t
    return t[:n-1].rsplit(' ',1)[0]+'…'
def texts(desc,cat):
    desc=strip_markup(desc)
    pars=[s.strip() for s in re.split(r'\n{2,}',desc) if s.strip()]
    first=next((s for s in pars if len(s)>38),' '.join(pars[:2]))
    preferred=next((s for s in pars if re.match(r'(?i)^(?:what you (?:get|receive)|includes\b|(?:instant )?(?:digital )?(?:zip|pdf)\b|format\b|one digital zip|your digital zip)',s) and len(s)>25),None)
    second=preferred or (pars[1] if len(pars)>1 else first)
    if first==second:
        second=next((s for s in pars if s!=first and len(s)>18),first)
    return desc,compact(first,245),compact(second,245)
images=json.loads((ROOT/'images.json').read_text())
products={}
for raw in json.loads((ROOT/'catalogue.json').read_text()):
    k=raw['url'].rsplit('/',1)[-1]; assert re.fullmatch('[A-Za-z0-9]{5}',k)
    assert raw['loadedUrl']==raw['url'] and raw['pageTitle']==raw['title'],(k,raw['loadedUrl'])
    cat=next((x for x,g in groups.items() if k in g),'printables')
    p=products[k]={**raw,'key':k,'name':label.get(k,raw['title']),'category':cat,'images':images[k]}
    assert p['images']
    p['href']='/products/'+slug(p['name'])+'/'
    p['number']=0 if raw['price']=='Free' else int(round(float(raw['price'].lstrip('$'))*100))
    p['desc'],p['summary'],p['spec']=texts(raw['description'],cat)
    if k in keys[:5]:p['format']='Interactive HTML download'
    elif cat=='3d':p['format']='3D print files'
    elif cat=='wallpapers':p['format']='Phone wallpaper'
    elif k=='9rUpA':p['format']='Editable PowerPoint'
    elif k in {'uQKqt','34skW'}:p['format']='Spreadsheet'
    elif k=='0Z59r':p['format']='Editable résumé template'
    elif re.search(r'(?i)\bPDF\b',p['desc']):p['format']='PDF download'
    else:p['format']='Digital download'
assert len(products)==60 and len({p['href'] for p in products.values()})==60
posts=json.loads((ROOT/'posts.json').read_text())
urls=[]
def page(path,title,description,body,section='',image='',schema=None):
    href=DOMAIN+path;urls.append(href)
    links=''.join(f'<a href="{u}"{(" aria-current=\"page\"" if section==n else "")}>{n}</a>' for n,u in [('Shop','/shop/'),('Blog','/blog/'),('Contact','/contact/')])
    search=icon('<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5"/>')
    schema_tag='' if not schema else '<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>'
    share_img=DOMAIN+(image or '/assets/brand/icon.svg')
    markup=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#171630"><title>{e(title)} | {NAME}</title><meta name="description" content="{e(compact(description,158))}"><link rel="canonical" href="{href}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(compact(description,158))}"><meta property="og:url" content="{href}"><meta property="og:image" content="{share_img}"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/assets/brand/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/store.css"><link rel="stylesheet" href="/assets/motion.css"><link rel="stylesheet" href="/assets/colour.css"><script defer src="/assets/store.js"></script><script defer src="/assets/motion.js"></script>{schema_tag}</head>
<body><a class="skip" href="#main">Skip to content</a><header class="top"><div class="shell nav"><a href="/" class="logo" aria-label="Swipewire Designs home"><img src="/assets/brand/logo.svg" width="564" height="141" alt=""></a><nav aria-label="Main navigation">{links}</nav><div class="nav-tools"><a class="search-link" href="/shop/?q=#search">{search} Search</a></div></div></header>
<main id="main" class="shell">{body}</main>
<footer class="footer"><div class="shell"><div class="footer-grid"><a class="logo" href="/" aria-label="Swipewire Designs home"><img src="/assets/brand/logo-dark.svg" width="564" height="141" alt=""></a><div class="footlinks"><a href="/shop/">Shop</a><a href="/blog/">Blog</a><a href="/contact/">Support</a><a href="https://www.pinterest.com/swipewiredesigns/">Pinterest</a></div></div><div class="subfooter">© 2026 Swipewire Designs · Digital downloads · <a href="https://payhip.com/SwipewireDesigns">Checkout and delivery by Payhip</a></div></div></footer></body></html>'''
    target=OUT/(path.strip('/')+'/index.html' if path!='/' else 'index.html')
    target.parent.mkdir(parents=True,exist_ok=True);target.write_text(markup,encoding='utf-8')
def img(p,hero=False,index=0,large=False):
    asset=p['images'][index]
    src=asset['path'] if large else asset['small']
    attrs=' loading="eager" fetchpriority="high"' if hero else ' loading="lazy" decoding="async"'
    return f'<img src="{src}" alt="{e(p["name"]+(" product cover" if index==0 else " product preview "+str(index+1)))}" {attrs}>'
def card(p,idx=10,filterable=False):
    filters=''
    if filterable:
        text=unicodedata.normalize('NFKD',p['title']+' '+p['name']+' '+CATS[p['category']]+' '+p['format']).lower()
        text=re.sub(r'[^\w]+',' ',''.join(c for c in text if not unicodedata.combining(c)))
        filters=f' data-product data-category="{p["category"]}" data-price="{p["number"]}" data-name="{e(p["name"])}" data-search="{e(text)}"'
    return f'<article class="tile" data-tone="{p["category"]}"{filters}><a class="tile-media" href="{p["href"]}" aria-label="{e(p["name"])}">{img(p,idx<1)}</a><div class="tile-info"><span class="tile-cat">{CATS[p["category"]]}</span><h3><a href="{p["href"]}">{e(p["name"])}</a></h3><div class="tile-bottom"><span class="price">{e(p["price"])}</span><span class="tile-label">View product</span></div></div></article>'
def grid(ps,filterable=False):
    return '<div class="grid"'+(' id="product-grid"' if filterable else '')+'>'+''.join(card(p,i,filterable) for i,p in enumerate(ps))+'</div>'
def section(c,h,p='',link=''):
    return f'<div class="section-head"><div><span class="overline">{e(c)}</span><h2>{e(h)}</h2>'+ (f'<p>{e(p)}</p>' if p else '')+f'</div>{link}</div>'
def trail(*crumbs):return '<nav class="trail" aria-label="Breadcrumb">'+''.join(f'<a href="{u}">{e(t)}</a><span aria-hidden="true">/</span>' for t,u in crumbs)+'<span aria-current="page"></span></nav>'
BLOG_TONES={"Greetings":"greetings","Printables":"printables","Wallpapers":"wallpapers","Planning":"planning","3D Printing":"3d"}
def storytile(po,tag="h2"):
    return f'<article class="story-tile" data-tone="{BLOG_TONES.get(po["category"],"planning")}"><span class="tag">{e(po["category"])}</span><{tag}><a href="/blog/{po["slug"]}/">{e(po["title"])}</a></{tag}><p>{e(po["deck"])}</p><a class="plain-link" href="/blog/{po["slug"]}/" aria-label="{e("Read: "+po["title"])}">Read the guide</a></article>'
def featured(p,cls):
    return f'<a class="float {cls}" href="{p["href"]}">{img(p,True)}<span>{e(p["name"])}</span></a>'
hero=f'''<section class="hero" aria-label="Featured collection" data-motion-hero><div class="hero-copy"><span class="overline">Independent digital design studio</span><h1>Made for your <span>everyday.</span></h1><p>Cards worth sending, planners you’ll actually use, and designs to make your screen or desk your own.</p><div class="actions"><a class="button light" href="/shop/">Explore the shop</a><a class="button outline" href="{products["1SxYC"]["href"]}">Try a free planner</a></div><div class="hero-end"><p class="smallnote">Instant downloads · One-time purchases</p><button class="motion-replay" type="button" data-motion-replay hidden><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 11a8 8 0 1 1 2.2 6.7M4 5v6h6"/></svg>Replay motion</button></div></div><div class="hero-art"><i class="hero-twinkle one" aria-hidden="true"></i><i class="hero-twinkle two" aria-hidden="true"></i><i class="hero-twinkle three" aria-hidden="true"></i>{featured(products["m5r4B"],"a")}{featured(products["dM5Kj"],"b")}{featured(products["S1Pdl"],"c")}</div></section>'''
packs=''.join(f'<a class="category" data-tone="{k}" href="/shop/?category={k}">{icon(icon_paths[k])}<span>{e(v)}</span></a>' for k,v in CATS.items())
home=hero+'<section class="section" aria-labelledby="collections">'+section('Find your next project','Shop by collection')+f'<div class="category-grid" id="collections">{packs}</div></section>'
home+='<section class="section">'+section('Spotlight','A few favourites','Pick a gift, a creative project, or a fresh start.','<a class="plain-link" href="/shop/">View the full catalogue</a>')+grid([products[k] for k in ['dM5Kj','Q9a0k','m5r4B','S1Pdl']])+'</section>'
home+='<section class="section"><div class="callout"><div><span class="overline">Start for free</span><h2>Make room for what matters.</h2><p>Try the free Focus Starter Kit: a weekly planner, daily focus page, task list and habit tracker.</p></div><a class="button" href="'+products["1SxYC"]["href"]+'">See the starter kit</a></div></section>'
home+='<section class="section">'+section('The Swipewire journal','Ideas for using your downloads',link='<a class="plain-link" href="/blog/">All guides</a>')+'<div class="blog-grid">'+''.join(storytile(x,'h3') for x in posts[:3])+'</div></section>'
page('/','Digital designs for everyday life','Shop original digital greetings, phone wallpapers, printables, planning tools and 3D print kits from Swipewire Designs.',home,image=products['dM5Kj']['images'][0]['path'])
chips=''.join(f'<button type="button" data-filter="{k}"{(" data-tone=" + k) if k != "all" else ""} aria-pressed="{"true" if k=="all" else "false"}">{e(v)}</button>' for k,v in {'all':'All',**CATS,'free':'Free downloads'}.items())
shop=f'''<div class="lead"><span class="overline">The digital catalogue</span><h1>Find something useful.</h1><p>Browse all {len(products)} downloads, from animated greetings to original 3D print kits.</p></div><form id="shop-filter" aria-label="Find products"><div class="controls" id="search"><div class="control"><label for="query">Search products</label><input id="query" name="q" type="search" placeholder="Try ‘Eid’, ‘wallpaper’ or ‘planner’" autocomplete="off"></div><div class="control"><label for="sort">Sort by</label><select id="sort" name="sort"><option value="new">Newest first</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option><option value="az">Name: A–Z</option></select></div></div><div class="filter-row" aria-label="Filter by collection">{chips}</div></form><p class="result" id="results" aria-live="polite">{len(products)} products</p><div id="empty" class="empty" hidden><p>No products match that search.</p><button class="button outline" type="button" id="clear-filter">Clear filters</button></div>'''+grid(products.values(),True)
page('/shop/','Shop all digital downloads','Explore digital cards, printables, wallpapers, 3D printing kits and more.',shop,'Shop')
for p in products.values():
    ps=p['summary']
    product_key=p['key']
    panels=[];pills=[]
    for i,a in enumerate(p['images']):
        labeli='Cover' if i==0 else 'Preview '+str(i+1)
        panels.append(f'<figure class="preview-stage" data-panel {"hidden" if i else ""}><a target="_blank" rel="noopener" href="{a["path"]}" aria-label="Open full-size {labeli.lower()}">{img(p,i==0,i,True)}</a><figcaption>{labeli} · tap to enlarge</figcaption></figure>')
        pills.append(f'<button type="button" data-slide aria-pressed="{"false" if i else "true"}">{labeli}</button>')
    panels.append(f'<div class="preview-stage" data-panel hidden><div class="spec-preview"><span class="overline">Product at a glance</span><h2>{e(p["name"])}</h2><p>{e(p["spec"])}</p><span>{e(p["format"])}</span></div></div>')
    pills.append('<button type="button" data-slide aria-pressed="false">What’s inside</button>')
    gallery=f'<div class="gallery" data-gallery aria-label="Product previews">{"".join(panels)}<div class="gallery-pills" aria-label="Choose a preview">{"".join(pills)}</div></div>'
    related=[x for x in products.values() if x['category']==p['category'] and x['key']!=product_key][:4]
    desc=''.join(f'<p>{e(s.strip())}</p>' for s in re.split(r'\n{2,}',p['desc']) if s.strip())
    buy='Get it free on Payhip' if not p['number'] else 'Buy now on Payhip'
    usd='' if not p['number'] else ' <small>USD</small>'
    product=trail(('Home','/'),('Shop','/shop/'),(CATS[p['category']],'/shop/?category='+p['category']))+f'''<div class="detail" data-tone="{p["category"]}">{gallery}<div class="product-summary"><div class="product-heading"><span class="overline">{CATS[p["category"]]}</span><h1>{e(p["name"])}</h1><p class="subtitle">{e(ps)}</p></div><div class="product-buy"><p class="price">{e(p["price"])}{usd}</p><a class="button buy" href="{p["url"]}">{buy}</a><p class="fine">You’ll continue to the matching product on Payhip.</p><div class="checkout-note"><strong>{e(p["format"])}</strong><br>Digital product, no physical shipment. Payment and download delivery are handled by Payhip.</div></div></div></div>
<section class="section"><div class="description"><h2>Product details</h2>{desc}<div class="resource-note">Questions about this download? <a class="plain-link" href="/contact/">Contact support</a>.</div></div></section>
<section class="section">{section("Keep exploring","You might also like")}{grid(related)}</section>'''
    schema={'@context':'https://schema.org','@type':'Product','name':p['title'],'description':compact(p['desc'],900),'image':[DOMAIN+a['path'] for a in p['images']],'brand':{'@type':'Brand','name':NAME},'offers':{'@type':'Offer','url':p['url'],'priceCurrency':'USD','price':f'{p["number"]/100:.2f}','availability':'https://schema.org/InStock'}}
    page(p['href'],p['title'],ps,product,'Shop',p['images'][0]['path'],schema)
journal='<div class="lead"><span class="overline">The Swipewire journal</span><h1>Get more from your downloads.</h1><p>Short guides for sending a more personal card, printing at the right size, organising a week and making good use of your digital files.</p></div><div class="blog-grid">'+''.join(storytile(x) for x in posts)+'</div>'
page('/blog/','Journal','Practical guides on greetings, printables, wallpapers, planning, and 3D print kits.',journal,'Blog')
for po in posts:
    links=[products[k] for k in po['products']]
    article=trail(('Home','/'),('Blog','/blog/'))+f'<article class="story" data-tone="{BLOG_TONES.get(po["category"],"planning")}"><span class="overline">{e(po["category"])}</span><h1>{e(po["title"])}</h1><p class="deck">{e(po["deck"])}</p>'+''.join('<section><h2>'+e(h)+'</h2><p>'+e(p)+'</p></section>' for h,p in po['body'])+'</article><section class="section">'+section('Try it yourself','Products in this guide')+grid(links)+'</section>'
    page('/blog/'+po['slug']+'/',po['title'],po['deck'],article,'Blog',links[0]['images'][0]['path'])
contact=f'''<div class="pagehead"><span class="overline">We’re here to help</span><h1>Contact us.</h1><p>Need help picking a download, opening a file, or finding your purchase?</p></div><div class="support-grid"><section class="support"><h2>Write to Swipewire</h2><p>You can email <a class="email" href="mailto:{SUPPORT}">{SUPPORT}</a> or compose a message below.</p><form id="contact-form" data-mode="email" action="/contact/send.php" method="post"><div class="support-field"><label for="name">Your name</label><input id="name" name="name" autocomplete="name" required maxlength="120"></div><div class="support-field"><label for="email">Your email</label><input id="email" name="email" type="email" autocomplete="email" required maxlength="254"></div><div class="support-field"><label for="topic">Subject <span class="fine">(optional)</span></label><input id="topic" name="topic" maxlength="100"></div><div class="support-field"><label for="message">Message</label><textarea id="message" name="message" rows="5" required maxlength="2600"></textarea></div><div class="website-field" aria-hidden="true"><label for="website">Website</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div><div class="actions"><button class="button" type="submit" disabled>Open email app</button></div><p class="fine" id="contact-note">You’ll review and send the message from your email app. Please don’t include passwords or card details.</p><p class="formstatus" id="form-status" role="status"></p><noscript><p>Without JavaScript, please use the email address above.</p></noscript></form></section><aside class="support"><span class="overline">Quick answers</span><h2>Before you write</h2><div class="faq"><details><summary>Where is my download?</summary><p>Look for the download page after Payhip checkout or the receipt in your inbox. Check the spam folder and the email address used at checkout.</p></details><details><summary>Will anything be shipped?</summary><p>No. All products shown here are digital. Check the product detail for what’s inside and which app or device you’ll need.</p></details><details><summary>What should I include?</summary><p>Tell us the product name and what happened. For a purchase, include the Payhip order reference if you have it. Never include payment details.</p></details></div></aside></div>'''
page('/contact/','Contact Swipewire','Email Swipewire Designs about digital downloads, product questions or your Payhip purchase.',contact,'Contact')
notfound='<div class="lead"><span class="overline">Page not found</span><h1>Let’s get you back.</h1><p>This page may have moved. Explore the shop or get help finding a product.</p><div class="actions"><a class="button" href="/shop/">Browse the shop</a><a class="button outline" href="/contact/">Get help</a></div></div>'
page('/not-found/','Page not found','Return to the Swipewire Designs catalogue.',notfound)
(OUT/'404.html').write_text((OUT/'not-found/index.html').read_text())
urls.remove(DOMAIN+'/not-found/')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+e(u)+'</loc></url>' for u in urls)+'</urlset>')
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+DOMAIN+'/sitemap.xml\n')
print(f'Built {len(products)} product pages, {len(posts)} articles, {len(urls)} canonical routes')
