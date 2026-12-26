import json,html,re,asyncio,sys,os
from PIL import Image
esc=html.escape
P={k:v for f in ('o','x','h') for k,v in json.load(open(f'm/{f}.json')).items() if f!='x' or k.startswith('rg')}
DOC=[]
def shot(n,cap='',nums=None): return dict(n=n,cap=cap,nums=nums if nums is not None else list(range(1,len(P[n]['m'])+1)))
def steps(L): return [('s',L)]
def tbl(L): return [('t',L)]
def warn(t): return [('w',t)]
def tip(t,own=0): return [('o' if own else 'p',t)]
def part(no,t,sub): DOC.append(dict(no=no,t=t,sub=sub))
def page(t,figs,body,lead=''): DOC.append(dict(t=t,figs=figs,body=body,lead=lead))
def rich(t): return re.sub(r'「([^」]+)」',r'<b>「\1」</b>',esc(t))
def marks(f):
  d=P[f['n']];W,H=d['vw'];return [[k,*[round(v,1) for v in (b[0]/W*100,b[1]/H*100,b[2]/W*100,b[3]/H*100)]] for k,b in zip(f['nums'],d['m']) if b and k]
def fig(f):
  W,H=P[f['n']]['vw'];Image.open(f"m/{f['n']}.png").convert('RGB').save(f"m/{f['n']}.jpg",quality=88,subsampling=0)
  o=''.join(f'<i class="bx" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%"></i><i class="no" style="left:{max(3.5,min(96.5,x))}%;top:{max(2,y)}%">{k}</i>' for k,x,y,w,h in marks(f))
  return f'<figure class="{"pad" if W>700 else ""}"><div class="s"><img src="m/{f["n"]}.jpg">{o}</div>'+(f"<figcaption>{esc(f['cap'])}</figcaption>" if f['cap'] else '')+'</figure>'
def body(L):
  R=[]
  for k,v in L:
    R.append('<ol class="st">'+''.join(f'<li>{rich(x)}</li>' for x in v)+'</ol>' if k=='s' else '<table>'+''.join(f'<tr><th>{esc(a)}</th><td>{rich(b)}</td></tr>' for a,b in v)+'</table>' if k=='t' else f'<p class="{"wn" if k=="w" else "tp"}">{rich(v)}</p>')
  return ''.join(R)
def app(keys,targets):
  """アプリの中のマニュアルを書きかえる"""
  M=[];os.makedirs('man',exist_ok=True)
  for d in DOC:
    if 'no' in d: M.append(dict(c=d['no'],t=d['t'],p=[]));continue
    ks=keys[d['t']].split();q=dict(t=d['t'],k=[k for k in ks if k not in('s','gx')])
    if d['lead']:q['l']=d['lead']
    if 's' in ks:q['s']=1
    if 'gx' in ks:q['g']=1
    q['f']=[]
    for f in d['figs']:
      W=P[f['n']]['vw'][0];pad=W>700;q['f'].append([f['n'],f['cap'],marks(f),*([1] if pad else [])])
      i=Image.open(f"m/{f['n']}.png").convert('RGB');w=1600 if pad else 780;i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).save(f"man/{f['n']}.webp",quality=82,method=6)
    q['b']=d['body'];M[-1]['p'].append(q)
  j='const MANUAL='+json.dumps(M,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';'
  for t in targets:
    s=open(t).read();s,n=re.subn(r'/\*MANUAL>\*/.*?/\*<MANUAL\*/',lambda m:'/*MANUAL>*/'+j+'/*<MANUAL*/',s,flags=re.S);assert n==1,(t,n);open(t,'w').write(s)
  print('app',len(j),'字　画像',len(os.listdir('man')),'枚')
CSS='''
@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'IBM Plex Sans JP';color:#313131;font-size:10.8pt;line-height:1.7;-webkit-print-color-adjust:exact}
.pg{width:210mm;height:297mm;padding:17mm 18mm 20mm;position:relative;break-after:page;overflow:hidden;background:#fff}
h1,h2{font-family:'Kaisei Tokumin';font-weight:500}h2{font-size:23pt;line-height:1.3}.lead{margin-top:2.5mm}
.figs{display:flex;gap:9mm;margin:7mm 0 7mm;align-items:flex-start}figure{flex:none}.n1 figure:not(.pad){width:66mm}.n2 figure{width:74mm}.n3 figure{width:52mm}.n3{gap:9mm}figure.pad{width:174mm}
.s{position:relative;border-radius:3.6mm;outline:.35mm solid #c9cacb}.s img{display:block;width:100%;border-radius:3.6mm}.pad .s,.pad .s img{border-radius:3mm}
figcaption{font-size:9.5pt;color:#666;margin-top:1.8mm;line-height:1.4}
.bx{position:absolute;border:.55mm solid #EE5512;border-radius:1.8mm;margin:-.6mm;padding:.6mm;box-sizing:content-box}
.no{position:absolute;width:5.4mm;height:5.4mm;margin:-2.9mm 0 0 -2.9mm;border-radius:50%;background:#DB4506;color:#fff;font:600 9pt/5.4mm Outfit;text-align:center;font-style:normal;box-shadow:0 0 0 .4mm #fff}
ol.st{list-style:none;counter-reset:n}ol.st li{counter-increment:n;position:relative;padding-left:9mm;margin-bottom:1.7mm}ol.st li::before{content:counter(n);position:absolute;left:0;top:.7mm;width:5.4mm;height:5.4mm;border-radius:50%;background:#DB4506;color:#fff;font:600 9pt/5.4mm Outfit;text-align:center}
b{font-weight:600}table{width:100%;border-collapse:collapse;margin-top:3mm}th{width:47mm;text-align:left;vertical-align:top;font-weight:600;padding:1.8mm 4mm 1.8mm 0;border-top:.25mm solid #d5d5d4}td{padding:1.8mm 0;border-top:.25mm solid #d5d5d4}
.tp{margin-top:3mm;color:#555}.wn{margin-top:3mm;padding:2.6mm 4mm;background:#FBE9E0;border-radius:2mm;color:#7A2A08}
.pg:not(.cv):not(.part)::after{content:attr(data-n);position:absolute;right:18mm;bottom:10mm;font:500 10pt Outfit;color:#777}.pg .rn{position:absolute;left:18mm;bottom:10mm;font-size:9pt;color:#777}
.part{background:#232324;color:#EDEBE6;padding-top:150mm}.part span{font:300 74pt/1 Outfit;color:#FF6B2C;display:block}.part h1{font-size:38pt;line-height:1.35;margin-top:7mm}.part p{font-size:13pt;margin-top:3mm;color:#cfccc6}
.cv{background:#F3F3F2;padding:0}.cv svg{position:absolute;left:15mm;top:30mm;width:34mm;height:34mm;fill:none;stroke:#313131;stroke-width:1.25;stroke-linecap:round;stroke-linejoin:round}.cv .nm{position:absolute;left:51mm;top:38.500mm;font:400 58pt/1 Outfit;letter-spacing:-.025em;color:#DB4506}.cv h1{position:absolute;left:18mm;top:76mm;font-size:36pt;line-height:1.3}.cv .v{position:absolute;left:18mm;top:97mm;font-size:12pt;color:#555;line-height:1.8}.cv figure{position:absolute}.cv .c1{left:18mm;top:128mm;width:142mm}.cv .c2{left:136mm;top:158mm;width:56mm}.cv .s{outline:1.6mm solid #232324;border-radius:5mm}.cv .s img{border-radius:4.6mm}
.toc h3{font:500 13pt 'Kaisei Tokumin';margin:6mm 0 1.5mm;display:flex;gap:4mm;align-items:baseline}.toc h3 i{font:400 17pt Outfit;color:#DB4506;font-style:normal;width:7mm}.toc a{display:flex;justify-content:space-between;color:inherit;text-decoration:none;padding:1mm 0 1mm 11mm;line-height:1.5}.toc a span:last-child{font-family:Outfit}
.toc .cols{columns:2;column-gap:14mm}.toc .g{break-inside:avoid}
'''
LK=''.join(f'<link rel="stylesheet" href="{x}">' for x in ['node_modules/@fontsource/kaisei-tokumin/500.css']+[f'../fonts2/node_modules/@fontsource/{a}.css' for a in('ibm-plex-sans-jp/400','ibm-plex-sans-jp/500','ibm-plex-sans-jp/600','outfit/300','outfit/400','outfit/500','outfit/600')])
SVG='<svg viewBox="0 0 24 24"><path d="M20 20.5H4.2V10.2L12 3.4l7.8 6.8v5.1a2.1 2.1 0 0 1-4.2 0v-4.6"/><circle cx="12.4" cy="13.4" r="3.1"/></svg>'
def pdf(out,ver):
 cover=f'<section class="pg cv">{SVG}<div class="nm">@Home</div><h1>家計簿 マニュアル</h1><p class="v">{ver}<br>画面の金額と名前は見本です</p>{fig(shot("tab","",[])).replace("<figure","<figure data-c",1).replace("class=\"pad\"","class=\"c1\"")}{fig(shot("ov1","",[])).replace("class=\"\"","class=\"c2\"")}</section>'
 n=2;g='';cur='';np=[]
 for d in DOC:
   n+=1;a=d.get('no');t=d['t']
   p=f'<section class="pg part"><span>{a}</span><h1>{esc(t)}</h1><p>{esc(d["sub"])}</p></section>' if a else f'<section class="pg"><h2>{esc(t)}</h2>'+(f'<p class=lead>{rich(d["lead"])}</p>' if d['lead'] else '')+f'<div class="figs n{len(d["figs"])}">{"".join(map(fig,d["figs"]))}</div><div class="bd">{body(d["body"])}</div></section>'
   np.append(p.replace('<section class="pg','<section id="p%d" data-n="%d" class="pg'%(n,n),1))
   if 'pg part' in p:
     g+=('</div>' if g else '')+f'<div class="g"><h3><i>{a}</i>{esc(t)}</h3>'
   else:g+=f'<a href="#p{n}"><span>{esc(t)}</span><span>{n}</span></a>'
 toc=f'<section class="pg toc" data-n="2"><h2>もくじ</h2><p class="lead">オーナーは1から順に読むと、開店の準備から月末まで進められます。スタッフに見せるのは5だけで大丈夫です。</p><div class="cols" style="margin-top:4mm">{g}</div></div></section>'
 open('man.html','w').write(f'<!doctype html><html lang="ja"><meta charset="utf-8"><title>@Home 家計簿 マニュアル</title>{LK}<style>{CSS}</style><body>{cover}{toc}{"".join(np)}</body></html>')

 async def m():
  from playwright.async_api import async_playwright
  async with async_playwright() as p:
   b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']);g=await b.new_page();await g.goto('file:///home/claude/media/man.html');await g.evaluate('document.fonts.ready')
   print(await g.evaluate("""()=>[...document.querySelectorAll('.pg')].map((s,i)=>{const r=s.getBoundingClientRect(),m=Math.max(0,...[...s.querySelectorAll('.bd>*,.g')].map(e=>e.getBoundingClientRect().bottom-r.top));return[i+1,Math.round(m/r.height*297)]}).filter(x=>x[1]>279)"""))
   await g.pdf(path=out,prefer_css_page_size=True,print_background=True,outline=True,tagged=True);await b.close()
 asyncio.run(m())
 
