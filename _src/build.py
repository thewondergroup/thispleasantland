#!/usr/bin/env python3
"""Build the This Pleasant Land site.

The whole site is designed in one file (_src/index.html), where every page is a
section that is shown or hidden. Search engines and AI tools need a real address
for each page, so this script cuts that file into one HTML page per section,
each with its own title, description, share picture and structured data, and
writes sitemap.xml, robots.txt, llms.txt and 404.html.

Usage:  python3 _src/build.py            (run from the repo root)
        python3 build.py SRC.html OUT_DIR
"""
import re, sys, os, json, html, datetime, urllib.parse

SITE = 'https://thispleasantland.co'
NAME = 'This Pleasant Land'
TODAY = datetime.date.today().isoformat()

here = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'index.html')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(here)
s = open(SRC, encoding='utf-8').read()

# ---------------------------------------------------------------- pages
# id of the section in the source -> address, title, description, share picture
P = {}
def page(pid, path, title, desc, image='img/share.jpg', kind='WebPage', **kw):
    P[pid] = dict(path=path, title=title, desc=desc, image=image, kind=kind, **kw)

page('home', '', NAME + ' | Hand-painted homeware, made in England',
     'Hand-painted silk cushions, lampshades, fabric, table linen and wallpaper, made by hand in our family studio in Sussex, England.')
page('english-garden', 'english-garden', 'The English Garden collection | ' + NAME,
     'Roses, leaves and everything that visits them. Hand-painted silk cushions, lampshades and wallpaper from a walled garden in June, made by hand in England.',
     'img/garden-study.jpg', 'CollectionPage')
page('english-coast', 'english-coast', 'The English Coast collection | ' + NAME,
     'Coral, shells and the light off the water. Hand-painted cushions, lampshades, napkins and wallpaper from the English coast, made by hand in our family studio.',
     'img/coast-room.jpg', 'CollectionPage')
page('english-woods', 'english-woods', 'The English Woods collection | ' + NAME,
     'Oak leaves, acorns and the quiet under the trees. Hand-painted cushions, lampshades, napkins and wallpaper from an oak wood in October, made by hand.',
     'img/woods-room.jpg', 'CollectionPage')
page('cushions', 'cushions', 'Hand-painted silk cushions | ' + NAME,
     'Hand-painted silk cushions with hand-cut fringe: the Rose, the Coral and the Oak. Each one is made to order in our family studio in Sussex.',
     'img/rose-cushion.jpg', 'CollectionPage')
page('lighting', 'lighting', 'Hand-painted lampshades | ' + NAME,
     'Hand-painted lampshades that are pictures by day and glow when lit: roses, leaves, coral and oak, each made to order in England.',
     'img/great-rose-lampshade.jpg', 'CollectionPage')
page('fabric', 'fabric', 'Fabric by the metre | ' + NAME,
     'Linen by the metre from our family studio in Sussex: The Rambling Rose, The Coral Sprig and The Hart’s-tongue, for curtains, blinds and cushions of your own.',
     'img/rose-linen-folds.jpg', 'CollectionPage')
page('table-linen', 'table-linen', 'Table linen and napkins | ' + NAME,
     'Napkins for the table in the same designs as our cushions and lampshades: rose, coral, oak and hart’s-tongue fern, with hemstitched borders and scalloped edges.',
     'img/oak-napkin.jpg', 'CollectionPage')
page('wallpaper', 'wallpaper', 'Wallpaper from our English landscapes | ' + NAME,
     'Three painted English landscapes made to cover a wall: The English Garden, The English Coast and The English Woods. Each is made to order.',
     'img/garden-study.jpg', 'CollectionPage')
page('shop', 'shop', 'All pieces | ' + NAME,
     'Everything we make so far: hand-painted silk cushions, lampshades, fabric, table linen and wallpaper from The English Garden, The English Coast and The English Woods.',
     'img/rose-cushion.jpg', 'CollectionPage')
PRODUCTS = {  # id: (words after the name in the title, closing sentence of the description, material)
    'rose-cushion': ('hand-painted silk', 'A hand-painted silk cushion, 45 × 45 cm.', 'Silk'),
    'rose-lampshade': ('hand-painted', 'A hand-painted lampshade.', None),
    'great-rose-lampshade': ('hand-painted', 'A hand-painted lampshade.', None),
    'leaf-lampshade': ('hand-painted', 'A hand-painted lampshade.', None),
    'coral-cushion': ('hand-painted silk', 'A hand-painted silk cushion, 45 × 45 cm.', 'Silk'),
    'coral-lampshade': ('hand-painted', 'A hand-painted lampshade.', None),
    'oak-cushion': ('hand-painted silk', 'A hand-painted silk cushion, 45 × 45 cm.', 'Silk'),
    'oak-lampshade': ('hand-painted', 'A hand-painted lampshade.', None),
    'oak-napkin': ('oak leaf and acorns', '', None),
    'harts-tongue-cushion': ('a fern on linen', '', 'Linen'),
    'harts-tongue-lampshade': ('a scalloped shade', '', 'Linen'),
    'harts-tongue-napkin': ('a sprig of fern', '', None),
    'harts-tongue-wallpaper': ('made to order', '', None),
    'rose-napkin': ('a rose, a bud and a bee', '', None),
    'coral-napkin': ('red coral and shells', '', None),
    'garden-wallpaper': ('made to order', 'Painted landscape wallpaper, made to order.', None, 1),
    'coast-wallpaper': ('made to order', 'Painted landscape wallpaper, made to order.', None, 1),
    'woods-wallpaper': ('made to order', 'Painted landscape wallpaper, made to order.', None, 1),
    'oak-wallpaper': ('a pattern of oak and acorns', '', None),
    'rose-linen': ('fabric by the metre', '', 'Linen'),
    'coral-sprig-linen': ('fabric by the metre', '', 'Linen'),
    'harts-tongue-linen': ('fabric by the metre', '', 'Linen'),
    'rose-trail-wallpaper': ('made to order', '', None),
    'rose-wallpaper': ('made to order', '', None),
    'coral-wallpaper': ('made to order', '', None),
    'coral-sprig-wallpaper': ('made to order', '', None),
    'oak-sprig-wallpaper': ('twelve sprigs of oak', '', None),
}
DESC = {  # where the page's own first sentence is too long to use as it stands
    'rose-trail-wallpaper': 'Small pink roses and buds on thin green stems that wander up the wall, with bees and butterflies, on cream. A repeating wallpaper pattern, made to order.',
    'harts-tongue-linen': 'Sprigs of hart’s-tongue fern in lichen green, set out in staggered rows on natural linen. Linen by the metre for curtains, blinds and cushions.',
    'harts-tongue-cushion': 'The hart’s-tongue fern of shady English woods and old walls, in lichen green on natural linen. A linen cushion, 45 × 45 cm, made to order.',
    'harts-tongue-lampshade': 'Hart’s-tongue ferns standing all the way round a linen shade, with a scalloped edge bound in lichen green. Made to order.',
    'harts-tongue-wallpaper': 'Sprigs of hart’s-tongue fern in lichen green, set out in staggered rows. A calm, single-colour wallpaper pattern, made to order.',
    'coral-sprig-linen': 'Small sprigs of red coral, some fanned and some forked, scattered over natural linen. Linen by the metre for curtains, blinds and cushions.',
    'coral-sprig-wallpaper': 'Small sprigs of red coral, some fanned and some forked, set out in staggered rows on cream. A repeating wallpaper pattern, made to order.',
    'coral-wallpaper': 'Branches of red coral on their rocks, with scallops and spiral shells scattered between them, on cream. A repeating wallpaper pattern, made to order.',
    'rose-wallpaper': 'Full-blown roses and tight buds in madder pink on blue-green stems, with bees, a butterfly and a caterpillar. A repeating wallpaper pattern, made to order.',
    'rose-linen': 'Full-blown roses and tight buds in madder pink on blue-green stems, with bees, a butterfly and a caterpillar. Linen by the metre for curtains and blinds.',
    'oak-sprig-wallpaper': 'Twelve oak leaves in green, blue-grey and gold, each with a pair of acorns, scattered on ivory. A repeating wallpaper pattern, made to order.',
    'oak-wallpaper': 'Branches of English oak in green, gold and blue-grey, with acorns, ladybirds and small brown butterflies. A repeating wallpaper pattern, made to order.',
    'coral-cushion': 'A branch of red coral with a scallop and a spiral shell from the tideline, painted in warm reds on cream. A hand-painted silk cushion, 45 × 45 cm.',
    'garden-wallpaper': 'A white house and its walled garden, a pond on the hill, sheep in the field and a church among the trees. Painted landscape wallpaper, made to order.',
}
for pid in PRODUCTS:
    page(pid, pid, '', '', kind='Product')
page('book-of-days', 'book-of-days', 'The Book of Days | A guide to the English year | ' + NAME,
     'A guide to the English year, one month at a time. Each month brings a story of folklore, a place to visit, a recipe for the season and a poem.',
     'img/season-winter.jpg', 'CollectionPage')
page('january', 'book-of-days/january', 'January in England: folklore, wassail and Lambswool | The Book of Days',
     'January in the English year: the Apple Tree Man of Somerset, Glastonbury Tor and the Avalon Marshes, a recipe for Lambswool, the wassail cup, and The Darkling Thrush.',
     'img/january-share.jpg', 'Article')
page('our-england', 'our-england', 'Our England | About ' + NAME,
     'A family studio in Sussex, England: Melanie, her daughter Ellie and her son Charlie, making things to make a home by hand. How it began.',
     kind='AboutPage')
page('commissions', 'commissions', 'Commissions | Something made for one room | ' + NAME,
     'Commission a hand-painted cushion, lampshade, wallpaper or table linen made for your house and no other. We send a sketch and a price before anything is made.',
     kind='WebPage')
page('contact', 'contact', 'Contact | ' + NAME,
     'Write to This Pleasant Land with a question about a piece, an order or anything else, and we will write back.',
     kind='ContactPage')

# ---------------------------------------------------------------- source
def text(x):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x))).strip()

def block_end(i):
    d = 0
    for m in re.finditer(r'<div\b|</div>', s[i:]):
        d += 1 if m.group(0) != '</div>' else -1
        if d == 0:
            return i + m.end()
    raise SystemExit('unclosed section')

VIEWS = []
for m in re.finditer(r'<div data-view(?:="home"| id="([^"]+)" hidden)>', s):
    VIEWS.append((m.group(1) or 'home', m.start(), block_end(m.start())))
missing = [n for n, a, b in VIEWS if n not in P]
if missing:
    raise SystemExit('Sections with no page set up in build.py: %s' % missing)
SPAN = {n: (a, b) for n, a, b in VIEWS}
OWNER = {}                      # id of anything inside a section -> that section
for n, a, b in VIEWS:
    for i in re.findall(r'\sid="([^"]+)"', s[a:b]):
        OWNER.setdefault(i, n)

def size(img):
    try:
        from PIL import Image
        return Image.open(os.path.join(os.path.dirname(SRC) if os.path.isdir(os.path.join(os.path.dirname(SRC), 'img')) else OUT, img)).size
    except Exception:
        return None

# product facts, read from the page itself
for pid, spec in PRODUCTS.items():
    tail, close, material = spec[:3]; skip = spec[3] if len(spec) > 3 else 0
    a, b = SPAN[pid]; v = s[a:b]
    g = lambda pat: text(re.search(pat, v, re.S).group(1))
    name, latin, desc, price = g(r'<h2>(.*?)</h2>'), g(r'class="latin">(.*?)</p>'), g(r'class="desc">(.*?)</p>'), g(r'class="price">(.*?)</span>')
    crumb = re.findall(r'<a href="#([^"]+)">(.*?)</a>', re.search(r'<p class="wrap crumb cap">(.*?)</p>', v, re.S).group(1))
    main = re.search(r'<(?:img|video)[^>]*class="main[^"]*"[^>]*>', v).group(0)
    img = re.search(r'(?:poster|src)="(img/[^"]+\.jpg)"', main).group(1)
    short = ''
    for sent in re.split(r'(?<=\.)\s+', desc)[skip:]:
        if len(short) + len(sent) + len(close) + 2 > 165:
            break
        short = (short + ' ' + sent).strip()
    facts = [(text(k), text(d)) for k, d in re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', v, re.S)]
    P[pid].update(title='%s, %s | %s' % (name, tail, NAME), desc=DESC.get(pid) or (short + ' ' + close).strip(), image=img, name=name, latin=latin,
                  long=desc, price=price, crumb=crumb, facts=facts, material=material,
                  alt=text(re.search(r'(?:alt|aria-label)="([^"]*)"', main).group(1)))

# ---------------------------------------------------------------- addresses
def url(pid, anchor=''):
    p = P[pid]['path']
    return SITE + '/' + (p + '/' if p else '') + ('#' + anchor if anchor else '')

def rel(frm, to, absolute=False):
    """Address of page `to` as written in a link on page `frm`."""
    t = P[to]['path']
    if absolute:
        return '/' + (t + '/' if t else '')
    up = '../' * (P[frm]['path'].count('/') + 1 if P[frm]['path'] else 0)
    return (up + t + '/') if t else (up or './')

def asset_prefix(frm, absolute=False):
    return '/' if absolute else '../' * (P[frm]['path'].count('/') + 1 if P[frm]['path'] else 0)

# ---------------------------------------------------------------- structured data
ORG = {'@type': 'Organization', '@id': SITE + '/#studio', 'name': NAME, 'url': SITE + '/',
       'sameAs': ['https://www.instagram.com/thispleasantland/'],
       'logo': SITE + '/img/logo-vine-ink.webp', 'image': SITE + '/img/share.jpg', 'slogan': 'Of England, made by hand.',
       'address': {'@type': 'PostalAddress', 'addressRegion': 'East Sussex', 'addressCountry': 'GB'},
       'numberOfEmployees': {'@type': 'QuantitativeValue', 'value': 3},
       'founder': [{'@type': 'Person', 'name': n} for n in ('Melanie', 'Ellie', 'Charlie')],
       'description': 'A family studio of three people in East Sussex, England (Melanie, her daughter Ellie and her son Charlie), making hand-painted silk cushions, lampshades, fabric, table linen and wallpaper. '
                      'Every design begins with something English: its gardens, its coast and its woods.'}
ORG_REF = {'@id': SITE + '/#studio'}

def crumbs(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}

def products_on(pid):
    a, b = SPAN[pid]
    seen = []
    for i in re.findall(r'href="#([^"]+)"', s[a:b]):
        if i in PRODUCTS and i not in seen:
            seen.append(i)
    return seen

def recipe():
    a, b = SPAN['january']; v = s[a:b]
    r = v[v.index('id="january-recipe"'):]; r = r[:r.index('</section>')]
    return {'@type': 'Recipe', 'name': 'Lambswool', 'alternateName': 'The wassail cup',
            'description': text(re.search(r'<p class="first">(.*?)</p>', r, re.S).group(1)),
            'image': [SITE + '/img/lambswool.jpg'], 'author': ORG_REF, 'datePublished': '2026-12-27',
            'recipeYield': '6 servings', 'recipeCategory': 'Drink', 'recipeCuisine': 'English',
            'keywords': 'wassail, lambswool, January, cider, Bramley apples, Twelfth Night',
            'cookTime': 'PT1H', 'totalTime': 'PT1H15M',
            'recipeIngredient': [text(x) for x in re.findall(r'<li>(.*?)</li>', r[r.index('<ul>'):r.index('</ul>')], re.S)],
            'recipeInstructions': [{'@type': 'HowToStep', 'text': text(x)} for x in re.findall(r'<li>(.*?)</li>', r[r.index('<ol>'):r.index('</ol>')], re.S)]}

def schema(pid):
    p = P[pid]; home = (NAME, SITE + '/'); g = []
    web = {'@type': p['kind'] if p['kind'] in ('CollectionPage', 'AboutPage', 'ContactPage', 'WebPage') else 'WebPage',
           '@id': url(pid) + '#page', 'url': url(pid), 'name': p['title'], 'description': p['desc'], 'inLanguage': 'en-GB',
           'isPartOf': {'@id': SITE + '/#site'}, 'primaryImageOfPage': SITE + '/' + p['image']}
    if pid == 'home':
        g += [ORG, {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': NAME, 'inLanguage': 'en-GB', 'publisher': ORG_REF,
                    'description': P['home']['desc']}, dict(web, about=ORG_REF)]
        return g
    g.append({'@type': 'Organization', '@id': SITE + '/#studio', 'name': NAME, 'url': SITE + '/'})
    g.append({'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': NAME, 'publisher': ORG_REF})
    if p['kind'] == 'Product':
        coll, typ = p['crumb'][0], p['crumb'][1]
        prod = {'@type': 'Product', '@id': url(pid) + '#product', 'name': p['name'], 'description': p['latin'] + '. ' + p['long'],
                'image': [SITE + '/' + p['image']], 'url': url(pid), 'brand': {'@type': 'Brand', 'name': NAME},
                'manufacturer': ORG_REF, 'category': typ[1],
                'countryOfOrigin': {'@type': 'Country', 'name': 'United Kingdom'},
                'additionalProperty': [{'@type': 'PropertyValue', 'name': k, 'value': v} for k, v in p['facts'] if v != 'To be confirmed']}
        if p['material']:
            prod['material'] = p['material']
        g += [dict(web, mainEntity={'@id': url(pid) + '#product'}), prod,
              crumbs([home, (coll[1], url(coll[0])), (p['name'], url(pid))])]
    elif pid == 'january':
        g += [web, {'@type': 'Article', '@id': url(pid) + '#article', 'headline': 'January: the Apple Tree Man, the Isle of Apples, Lambswool and The Darkling Thrush',
                    'description': p['desc'], 'image': [SITE + '/' + p['image']], 'datePublished': '2026-12-27', 'dateModified': TODAY,
                    'author': ORG_REF, 'publisher': ORG_REF, 'inLanguage': 'en-GB', 'mainEntityOfPage': url(pid),
                    'isPartOf': {'@type': 'CreativeWorkSeries', 'name': 'The Book of Days', 'url': url('book-of-days')},
                    'about': ['English folklore', 'Wassailing', 'Glastonbury Tor', 'January', 'Seasonal cooking']},
              recipe(), crumbs([home, ('The Book of Days', url('book-of-days')), ('January', url(pid))])]
    else:
        items = products_on(pid)
        if p['kind'] == 'CollectionPage' and items:
            web['mainEntity'] = {'@type': 'ItemList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'name': P[x]['name'], 'url': url(x)} for i, x in enumerate(items)]}
        if pid == 'our-england':
            web['about'] = ORG_REF
        label = text(re.search(r'<h2[^>]*>(.*?)</h2>', s[SPAN[pid][0]:SPAN[pid][1]], re.S).group(1)) if pid != 'our-england' else 'Our England'
        if pid in ('commissions', 'contact'):
            label = pid.capitalize()
        g += [web, crumbs([home, (label, url(pid))])]
    return g

# ---------------------------------------------------------------- one page
H2 = re.compile(r'(?<![\w.#-])h2(?![\w-])')

def build(pid, custom=None, absolute=False, noindex=False):
    p = P[pid]
    out, pos = [], 0
    for n, a, b in VIEWS:
        out.append(s[pos:a]); pos = b
        v = s[a:b]
        if n == pid:
            if custom is not None:
                v = custom
            elif n != 'home':
                v = v.replace(' hidden>', '>', 1)
                if n == 'our-england':
                    v = v.replace('<span class="cap">Our England</span>', '<h1 class="cap">Our England</h1>', 1)
                else:
                    v = re.sub(r'<h2(\b[^>]*)>(.*?)</h2>', r'<h1\1>\2</h1>', v, count=1, flags=re.S)
            out.append(v)
        elif n == 'home':
            out.append(''.join(re.findall(r'<style>.*?</style>', v, re.S)))   # home carries styles other pages use
    out.append(s[pos:])
    d = ''.join(out)

    if pid != 'home' or custom is not None:   # the page heading is an h1 here, so let h2 styles reach it
        d = re.sub(r'(<style>)(.*?)(</style>)', lambda m: m.group(1) + H2.sub(':is(h1,h2)', m.group(2)) + m.group(3), d, flags=re.S)

    # links
    def ask(m):
        tag = m.group(0)
        kind = re.search(r'data-kind="([^"]*)"', tag); what = re.search(r'data-ask="([^"]*)"', tag)
        q = urllib.parse.urlencode({'kind': kind.group(1) if kind else '', 'ask': html.unescape(what.group(1)) if what else ''}, quote_via=urllib.parse.quote)
        return tag.replace('href="#enquiry"', 'href="%s?%s#enquiry"' % (rel(pid, 'commissions', absolute), html.escape(q)))
    if pid != 'commissions':
        d = re.sub(r'<a\b[^>]*data-ask="[^"]*"[^>]*>', ask, d)
    def link(m):
        i = m.group(1)
        if i == 'srim':
            return m.group(0)
        if i == 'top-of-page':
            return m.group(0) if (pid == 'home' and not absolute) else 'href="%s"' % rel(pid, 'home', absolute)
        if i in P:
            return 'href="%s"' % rel(pid, i, absolute)
        own = OWNER.get(i)
        if own and (own != pid or custom is not None):
            return 'href="%s#%s"' % (rel(pid, own, absolute), i)
        return m.group(0)
    d = re.sub(r'href="#([^"]*)"', link, d)

    # pictures, films and icons
    pre = asset_prefix(pid, absolute)
    if pre:
        d = re.sub(r'((?:src|poster|href)="|url\()img/', lambda m: m.group(1) + pre + 'img/', d)

    # head
    title, desc, canon, img = p['title'], p['desc'], url(pid), SITE + '/' + p['image']
    og_title = 'This Pleasant Land | Of England, made by hand' if pid == 'home' else title
    og_desc = 'Things to make a home, painted, crafted and built by hand in our family studio in the heart of the English countryside.' if pid == 'home' else desc
    e = lambda x: html.escape(x, quote=True)
    d = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(title), d, count=1, flags=re.S)
    def meta(attr, key, val):
        nonlocal d
        pat = r'<meta %s="%s" content="[^"]*">' % (attr, re.escape(key))
        assert re.search(pat, d), key
        d = re.sub(pat, lambda m: '<meta %s="%s" content="%s">' % (attr, key, e(val)), d, count=1)
    meta('name', 'description', desc)
    meta('property', 'og:title', og_title); meta('property', 'og:description', og_desc); meta('property', 'og:url', canon); meta('property', 'og:image', img)
    meta('name', 'twitter:title', og_title); meta('name', 'twitter:description', og_desc); meta('name', 'twitter:image', img)
    if p['kind'] in ('Article',):
        meta('property', 'og:type', 'article')
    if p['image'] != 'img/share.jpg':
        wh = size(p['image'])
        if wh:
            meta('property', 'og:image:width', str(wh[0])); meta('property', 'og:image:height', str(wh[1]))
        else:
            d = re.sub(r'<meta property="og:image:(?:width|height)" content="[^"]*">\n', '', d)
        meta('property', 'og:image:alt', p.get('alt') or title.split(' | ')[0])
    d = re.sub(r'<meta name="claude:search"[^>]*>\n', '', d)
    d = re.sub(r'<script type="module">.*?</script>\n?', '', d, flags=re.S)
    extra = ['<link rel="canonical" href="%s">' % canon,
             '<meta name="robots" content="%s">' % ('noindex' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1')]
    if not noindex:
        extra.append('<script type="application/ld+json">%s</script>' % json.dumps({'@context': 'https://schema.org', '@graph': schema(pid)}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    if pid == 'home' and custom is None:
        # links shared before each page had its own address looked like /#rose-cushion; send them on
        old = {n: rel('home', n) for n in P if n != 'home'}
        for i, own in OWNER.items():
            if i not in P and own != 'home' and (re.search(r'href="#%s"' % re.escape(i), s) or i == 'limited-edition'):
                old[i] = rel('home', own) + '#' + i
        extra.append('<script>(function(){var m=%s,h=location.hash.slice(1);if(h&&m[h])location.replace(m[h])})();</script>' % json.dumps(old, separators=(',', ':')))
    d = d.replace('<meta property="og:type"', '\n'.join(extra[:2]) + '\n<meta property="og:type"', 1)
    d = d.replace('</head>', '\n'.join(extra[2:]) + '\n</head>', 1)
    return d

def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full) or '.', exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)

for pid, p in P.items():
    write(os.path.join(p['path'], 'index.html'), build(pid))

# 404, served by GitHub Pages for any address that does not exist (so its links start from the root)
lost = '''<div data-view id="contact">
  <section class="wrap lost">
    <span class="cap">Page not found</span>
    <h1>This path leads nowhere</h1>
    <p>The page you were looking for is not here. It may have moved, or the address may be mistyped.</p>
    <p class="go"><a class="btn" href="#top-of-page">Go to the homepage</a><a class="link" href="#collections">See the collections</a><a class="link" href="#book-of-days">Read the Book of Days</a></p>
  </section>
  <style>.lost{padding-block:clamp(64px,10vw,150px);text-align:center}.lost .cap{display:block;color:var(--rose)}.lost h1{font-size:clamp(2.4rem,6vw,4.4rem);line-height:1.04;margin-top:12px}.lost p{max-width:30em;margin:18px auto 0}.lost .go{display:flex;flex-wrap:wrap;gap:16px 28px;justify-content:center;align-items:center;margin-top:30px}</style>
</div>'''
P['contact'].update(_t=P['contact']['title'], _d=P['contact']['desc'])
P['contact'].update(title='Page not found | ' + NAME, desc='This page could not be found.')
write('404.html', build('contact', custom=lost, absolute=True, noindex=True).replace('<link rel="canonical" href="%s">\n' % url('contact'), ''))
P['contact'].update(title=P['contact']['_t'], desc=P['contact']['_d'])

# sitemap, robots, llms.txt
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (url(pid), TODAY) for pid in P) + '</urlset>\n')
write('robots.txt', '# Everyone is welcome, search engines and AI assistants alike.\nUser-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % SITE)

def line(pid, label=None, note=None):
    return '- [%s](%s): %s' % (label or P[pid].get('name') or P[pid]['title'].split(' | ')[0], url(pid), note or P[pid]['desc'])
L = ['# ' + NAME, '',
     '> This Pleasant Land is a family studio of three people in East Sussex, England: Melanie, her daughter Ellie and her son Charlie. We make things to make a home, painted, crafted and built by hand: '
     'hand-painted silk cushions, lampshades, fabric, table linen and wallpaper. Every design begins with something English: its gardens, its coast and its woods.', '',
     'Our line is "Of England, made by hand." The first pieces are being made now. Nothing can be ordered on the site yet; visitors can join the list '
     'to be told when the pieces are ready. We also write The Book of Days, a guide to the English year, one month at a time.', '',
     'How it began: Melanie has made things all her life (paintings, drawings, stories, games, costumes) that only her family ever saw. '
     'Her son Charlie and daughter Ellie started This Pleasant Land with her so that more people could see her work.', '',
     'The studio sits in a valley in East Sussex, with old chalk carvings on the hills, woods of ancient yew and oak, and a river that runs down to the sea and the white cliffs. '
     'That landscape is the source of the three collections: The English Garden, The English Coast and The English Woods.', '',
     '## Collections', '']
L += [line(x) for x in ('english-garden', 'english-coast', 'english-woods')]
L += ['', '## Pieces', '']
L += [line(x, note='%s. %s Price shown on the site: %s.' % (P[x]['latin'], P[x]['long'], P[x]['price'])) for x in PRODUCTS]
L += ['', '## By type', ''] + [line(x) for x in ('cushions', 'lighting', 'fabric', 'table-linen', 'wallpaper', 'shop')]
L += ['', '## The Book of Days', '', line('book-of-days', 'The Book of Days'), line('january', 'January'),
      '', '## The studio', '', line('our-england', 'Our England'), line('commissions', 'Commissions'), line('contact', 'Contact'),
      '- Instagram: https://www.instagram.com/thispleasantland/ (@thispleasantland)', '']
write('llms.txt', '\n'.join(L))
print('built %d pages into %s' % (len(P), OUT))
