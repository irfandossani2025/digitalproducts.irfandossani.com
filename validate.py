from html.parser import HTMLParser
from pathlib import Path
import re,json
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
root=Path('site')
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.buy=[];self.fig=0;self.data=0;self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        link=a.get('href') if tag in ('a','link') else a.get('src') if tag in ('img','script') else None
        if link:self.links.append(link)
        if tag=='a' and 'buy' in a.get('class','').split():self.buy.append(link)
        if 'data-panel' in a:self.fig+=1
        if 'data-product' in a:self.data+=1
        if 'id' in a:
            assert a['id'] not in self.ids,a['id']
            self.ids.add(a['id'])
count=0;coverage=set()
for f in root.rglob('*.html'):
    p=Page();p.feed(f.read_text())
    for a in p.links:
        if not a.startswith('/'):continue
        u=urlsplit(a); local=u.path.lstrip('/')
        if local=='' or local.endswith('/'):local+='index.html'
        assert (root/local).is_file(),(f,a)
    if f.parts[1]=='products':
        assert p.fig>=2 and len(p.buy)==1,(f,p.fig,p.buy)
        assert re.fullmatch('https://payhip.com/b/[A-Za-z0-9]{5}',p.buy[0]),(f,p.buy)
        coverage.update(p.buy);count+=1
    if str(f)=='site/shop/index.html':assert p.data==60,p.data
assert count==60
assert coverage=={p['url'] for p in json.load(open('catalogue.json'))}
assert len(list((root/'blog').glob('*/index.html')))==5
assert len(list(ET.parse(root/'sitemap.xml').getroot()))==69
print('PASS: 60 distinct products and Payhip links, 60+ previews, 5 guides, links and sitemap')
