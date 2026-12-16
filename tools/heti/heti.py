#!/usr/bin/env python3
"""Heti családi összefoglaló (9:16) a Családi terv táblázat soraiból.
Használat: python3 heti.py rows.json out.html [out.png]
rows.json: a hét 7 sora az „Évesterv” lapról, A..N oszlop (listák listája, üres cellák lehetnek rövidebb sorok)."""
import json,re,sys,html,os,datetime
E=html.escape
HERE=os.path.dirname(os.path.abspath(__file__))
UI=os.path.join(HERE,'..','..','naptar','ui.html')
MON=['január','február','március','április','május','június','július','augusztus','szeptember','október','november','december']
MS=['jan.','febr.','márc.','ápr.','máj.','jún.','júl.','aug.','szept.','okt.','nov.','dec.']
DN={'hétfő':'H','kedd':'K','szerda':'Sze','csütörtök':'Cs','péntek':'P','szombat':'Szo','vasárnap':'V'}
P=[('Kristóf',6,'#60A5FA'),('Panna',7,'#FBBF24'),('Oli',8,'#4ADE80'),('Család',9,'#F87171')]
def month_theme(d):
    if (d.month==12 and d.day>=27) or (d.month==1 and d.day==1):return 'szilveszter'
    return ['hoember','farsang','tavasz','husvet','kert','balaton','napraforgo','aug20','szuret','tura','marton','karacsony'][d.month-1]
def theme_bits(tid):
    s=open(UI,encoding='utf-8').read()
    i=s.index('var ART=');art=json.loads(s[i+8:s.index('};',i)+1])
    def vars_of(sel):
        j=s.find(sel)
        if j<0:return {}
        body=s[j+len(sel):s.index('}\n',j)];d={}
        for m in re.finditer(r'(--[a-zA-Z0-9]+):((?:url\("[^"]*"\)|[^;])+)',body):d[m.group(1)]=m.group(2)
        return d
    v=vars_of(f'[data-theme="{tid}"][data-mode="dark"][data-vivid="on"]{{')
    a=art.get(tid)
    return v,a
def clean(t):
    t=re.sub(r'https?://\S+','',t or '')
    return [x.strip() for x in t.split('\n') if x.strip()]
def num(v):
    try:return float(str(v).replace(',','.').strip().rstrip('.'))
    except:return 0
def build(rows,daystyle='full'):
    rows=[r+['']*(14-len(r)) for r in rows]
    d0=datetime.datetime.strptime(rows[0][0],'%Y.%m.%d').date();d1=datetime.datetime.strptime(rows[-1][0],'%Y.%m.%d').date()
    wk=rows[0][2];tid=month_theme(d0+datetime.timedelta(days=3));v,a=theme_bits(tid)
    yr=d0.year if d0.month<11 else d0.year+1
    rng=f'{d0.year}. {MON[d0.month-1]} {d0.day}. – '+(f'{d1.day}.' if d1.month==d0.month else f'{MON[d1.month-1]} {d1.day}.')
    cards=''
    for r in rows:
        d=datetime.datetime.strptime(r[0],'%Y.%m.%d').date();dn=DN.get(r[3],r[3][:3]);we=r[3] in('szombat','vasárnap')
        tags=[]
        if r[4].strip():tags.append(('hol',r[4].strip()))
        if r[5].strip():tags.append(('sch',r[5].strip()))
        if r[12].strip():tags.append(('hot','📞 Robi hotline'))
        if num(r[10]):tags.append(('t','🌴 Robi szabi'))
        if num(r[11]):tags.append(('t','🌴 Krisz szabi'))
        items=''
        for nm,ci,col in P:
            for ln in clean(r[ci]):
                items+=f'<div class="it"><i style="background:{col}"></i><span><b style="color:{col}">{nm}:</b> {E(ln)}</span></div>'
        for ln in clean(r[13]):items+=f'<div class="it nt"><span>📝 {E(ln)}</span></div>'
        if not items and not tags:items='<div class="it mut"><span>Nincs program</span></div>'
        tg=''.join(f'<span class="tag {c}">{E(x)}</span>' for c,x in tags)
        if r[3]=='szombat':cards+='<div class="sep"><span>hétvége</span></div>'
        lab=r[3] if daystyle=='full' else dn.lower()
        cards+=f'<div class="card{" we" if we else ""}"><div class="dc {daystyle}"><span>{E(lab)}</span><b>{d.day}</b></div><div class="bd">{("<div class=tags>"+tg+"</div>") if tg else ""}{items}</div></div>'
    hdr=v.get('--vhdr','linear-gradient(180deg,#0B1430,#1E2A5C 65%,#2E4180)');gr=v.get('--vgr','none');gh=v.get('--gh','16px')
    artsvg=''
    if a and not a[3]:
        artsvg=f'<svg class="art" viewBox="0 0 {a[1]} {a[2]}">'+a[0].replace('__Y__',str(yr))+'</svg>'
    leg=''.join(f'<span><i style="background:{c}"></i>{n}</span>' for n,_,c in P)
    return f'''<!doctype html><html lang="hu"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Családi terv – {wk}. hét</title><style>
*{{box-sizing:border-box}}html,body{{margin:0;height:100%;background:#0A110D;overscroll-behavior:none}}
body{{display:flex;align-items:center;justify-content:center;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;color:#F3EEE8}}
.pg{{width:min(100vw,calc(100vh*9/16));width:min(100vw,calc(100dvh*9/16));aspect-ratio:9/16;container-type:inline-size;background:#0F1D16;overflow:hidden;display:flex;flex-direction:column;position:relative}}
.in{{--u:calc(100cqw/360*var(--k,1));display:flex;flex-direction:column;flex:1;min-height:0}}
.hd{{position:relative;padding:calc(var(--u)*16) calc(var(--u)*16) calc(var(--u)*24);background:{hdr};border-radius:0 0 calc(var(--u)*20) calc(var(--u)*20);overflow:hidden;flex:none}}
.hd .gr{{position:absolute;left:0;right:0;bottom:0;height:calc({gh}*var(--u)/1px*0 + var(--u)*14);background:{gr}}}
.hd small{{color:#FFD43B;font-weight:800;font-size:calc(var(--u)*12)}}.hd h1{{margin:calc(var(--u)*2) 0 0;font-size:calc(var(--u)*25);color:#fff;letter-spacing:-.02em;line-height:1.05}}.hd p{{margin:calc(var(--u)*3) 0 0;color:#DCE6F5;font-size:calc(var(--u)*12.5);font-weight:650}}
.hd .art{{position:absolute;right:calc(var(--u)*6);bottom:calc(var(--u)*9);height:calc(var(--u)*64);width:auto;overflow:visible}}
.hd .art *{{animation:none!important}}.hd .art .day{{display:none}}.hd .art .a-snow,.hd .art .a-leaf,.hd .art .a-throw,.hd .art .a-puff,.hd .art .a-spark,.hd .art .a-shoot,.hd .art .a-rain{{display:none}}
.lg{{display:flex;flex-wrap:wrap;gap:calc(var(--u)*4);margin:calc(var(--u)*9) calc(var(--u)*12) calc(var(--u)*2)}}.lg span{{display:flex;align-items:center;gap:calc(var(--u)*4);font-size:calc(var(--u)*10.5);font-weight:700;background:#17291F;border:1px solid #27412F;border-radius:999px;padding:calc(var(--u)*2.5) calc(var(--u)*8)}}.lg i{{width:calc(var(--u)*7);height:calc(var(--u)*7);border-radius:50%}}
.days{{flex:1;min-height:0;display:flex;flex-direction:column;gap:calc(var(--u)*5);padding:calc(var(--u)*5) calc(var(--u)*12) 0}}
.card{{display:flex;gap:calc(var(--u)*8);background:#16261D;border:1px solid #25402F;border-radius:calc(var(--u)*12);padding:calc(var(--u)*6) calc(var(--u)*9) calc(var(--u)*6) calc(var(--u)*4)}}.card.we{{background:#1C2C23}}
.dc{{width:calc(var(--u)*40);flex:none;display:flex;flex-direction:column;align-items:center}}.dc span{{font-size:calc(var(--u)*8.5);font-weight:650;color:#A9BDAF;letter-spacing:.01em}}.dc.short span{{font-size:calc(var(--u)*9.5)}}
.sep{{display:flex;align-items:center;gap:calc(var(--u)*6);margin:calc(var(--u)*1) calc(var(--u)*4);color:#7F9587;font-size:calc(var(--u)*8.5);font-weight:700}}.sep:before,.sep:after{{content:"";flex:1;border-top:1.5px dashed #3E5A48}}.dc b{{font-size:calc(var(--u)*18);line-height:1.05}}
.bd{{flex:1;min-width:0;display:flex;flex-direction:column;gap:calc(var(--u)*3);padding-top:calc(var(--u)*1)}}
.it{{display:flex;gap:calc(var(--u)*6);font-size:calc(var(--u)*11.5);line-height:1.3}}.it i{{width:calc(var(--u)*6);height:calc(var(--u)*6);border-radius:50%;margin-top:calc(var(--u)*4.5);flex:none}}.it.mut{{color:#8FA597}}.it.nt{{color:#EAD9B5}}
.tags{{display:flex;flex-wrap:wrap;gap:calc(var(--u)*4)}}.tag{{font-size:calc(var(--u)*9.5);font-weight:750;padding:calc(var(--u)*1.5) calc(var(--u)*7);border-radius:999px;background:#24382C;color:#CFE3D4}}.tag.sch{{background:#3A2A10;color:#FFD08A}}.tag.hol{{background:#3A1420;color:#FFB0C0}}.tag.hot{{background:#2A1F44;color:#D6C4FF}}
.ft{{flex:none;text-align:center;color:#7F9587;font-size:calc(var(--u)*9);padding:calc(var(--u)*6) 0 calc(var(--u)*8)}}
</style></head><body><div class="pg"><div class="in" id="in">
<div class="hd"><div class="gr"></div><small>Családi terv · a hét programjai</small><h1>{wk}. hét</h1><p>{rng}</p>{artsvg}</div>
<div class="lg">{leg}</div><div class="days" id="days">{cards}</div>
<div class="ft">Készült: {datetime.date.today().strftime('%Y.%m.%d.')} · a Családi terv táblázatából</div>
</div></div>
<script>(function(){{var i=document.getElementById('in'),d=document.getElementById('days'),k=1;function f(){{k=1;i.style.setProperty('--k',k);for(var n=0;n<40&&d.scrollHeight>d.clientHeight+1;n++){{k-=.02;i.style.setProperty('--k',k)}}}}f();addEventListener('resize',f)}})()</script>
</body></html>'''
if __name__=='__main__':
    rows=json.load(open(sys.argv[1],encoding='utf-8'))
    out=build(rows,os.environ.get('DAYSTYLE','full'));open(sys.argv[2],'w',encoding='utf-8').write(out)
    if len(sys.argv)>3:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                b=p.chromium.launch();pg=b.new_page(viewport={'width':360,'height':640},device_scale_factor=3)
                pg.goto('file://'+os.path.abspath(sys.argv[2]));pg.wait_for_timeout(300);pg.screenshot(path=sys.argv[3]);b.close()
        except Exception as e:print('PNG nem készült:',e)
