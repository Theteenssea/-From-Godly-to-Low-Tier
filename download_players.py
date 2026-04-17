#!/usr/bin/env python3
"""
批量下载现役足球球员头像 v7（稳定版）
只使用验证通过的可靠来源:
  1. Wikipedia (英文词条证件照, 高质量)
  2. 百度百科页面爬取 (HEAD过滤追踪像素)
  3. FBref headshots
无占位图 | 中文简称命名 | 输出 report.json
"""

import os, json, time, re, ssl, urllib.request, urllib.parse

IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images')
os.makedirs(IMAGE_DIR, exist_ok=True)

# ====== (中文简称, 英文搜索名) ======
PLAYERS = [
    ("哈兰德","Erling Haaland"),("德布劳内","Kevin De Bruyne"),("福登","Phil Foden"),
    ("罗德里","Rodri"),("B席","Bernardo Silva"),("斯通斯","John Stones"),
    ("鲁本·迪亚斯","Ruben Dias"),("格瓦迪奥尔","Josko Gvardiol"),("沃克","Kyle Walker"),
    ("埃德森","Ederson"),("格拉利什","Jack Grealish"),("多库","Jeremy Doku"),
    ("萨卡","Bukayo Saka"),("厄德高","Martin Odegaard"),("马丁内利","Gabriel Martinelli"),
    ("加布里埃尔","Gabriel Magalhaes"),("萨利巴","William Saliba"),("赖斯","Declan Rice"),
    ("哈弗茨","Kai Havertz"),("热苏斯","Gabriel Jesus"),("特罗萨德","Leandro Trossard"),
    ("拉亚","David Raya"),("廷贝尔","Jurrien Timber"),
    ("萨拉赫","Mohamed Salah"),("范戴克","Virgil van Dijk"),("阿诺德","Trent Alexander-Arnold"),
    ("迪亚斯","Luis Diaz"),("阿利松","Alisson Becker"),("赫拉芬贝赫","Ryan Gravenberch"),
    ("索博斯洛伊","Dominik Szoboszlai"),("加克波","Cody Gakpo"),("若塔","Diogo Jota"),
    ("努涅斯","Darwin Nunez"),("麦卡利斯特","Alexis Mac Allister"),("科纳特","Ibrahima Konate"),
    ("帕尔默","Cole Palmer"),("恩佐","Enzo Fernandez"),("凯塞多","Moises Caicedo"),
    ("杰克逊","Nicolas Jackson"),("恩昆库","Christopher Nkunku"),("内托","Pedro Neto"),
    ("科尔维尔","Levi Colwill"),("桑乔","Jadon Sancho"),
    ("拉什福德","Marcus Rashford"),("B费","Bruno Fernandes"),("霍伊伦","Rasmus Hojlund"),
    ("奥纳纳","Andre Onana"),("加纳乔","Alejandro Garnacho"),("梅努","Kobbie Mainoo"),
    ("约罗","Leny Yoro"),("德里赫特","Matthijs de Ligt"),("齐尔克泽","Joshua Zirkzee"),
    ("达洛特","Diogo Dalot"),("利马","Lisandro Martinez"),("芒特","Mason Mount"),
    ("孙兴慜","Son Heung-min"),("麦迪逊","James Maddison"),("维卡里奥","Guglielmo Vicario"),
    ("范德文","Micky van de Ven"),("约翰逊","Brennan Johnson"),("索兰克","Dominic Solanke"),
    ("波罗","Pedro Porro"),("理查利森","Richarlison"),("库卢","Dejan Kulusevski"),
    ("伊萨克","Alexander Isak"),("戈登","Anthony Gordon"),("吉马良斯","Bruno Guimaraes"),
    ("沃特金斯","Ollie Watkins"),("卡什","Matty Cash"),("马塔塔","Jean-Philippe Mateta"),
    ("埃泽","Eberechi Eze"),("奥纳纳(埃弗顿)","Amadou Onana"),("罗杰斯","Morgan Rogers"),
    ("鲁滨逊","Antonee Robinson"),
    ("维尼修斯","Vinicius Junior"),("贝林厄姆","Jude Bellingham"),("姆巴佩","Kylian Mbappe"),
    ("罗德里戈","Rodrygo Goes"),("巴尔韦德","Federico Valverde"),("楚阿梅尼","Aurelien Tchouameni"),
    ("亚马尔","Lamine Yamal"),("卡瓦哈尔","Dani Carvajal"),("库尔图瓦","Thibaut Courtois"),
    ("吕迪格","Antonio Rudiger"),("居莱尔","Arda Guler"),("恩德里克","Endrick"),
    ("莱万","Robert Lewandowski"),("佩德里","Pedri"),("加维","Gavi"),("拉菲尼亚","Raphinha"),
    ("费尔明","Fermin Lopez"),("库巴尔西","Pau Cubarsi"),("奥尔莫","Dani Olmo"),
    ("特尔施特根","Marc-Andre ter Stegen"),("孔德","Jules Kounde"),
    ("凯恩","Harry Kane"),("穆西亚拉","Jamal Musiala"),("维尔茨","Florian Wirtz"),
    ("萨内","Leroy Sane"),("基米希","Joshua Kimmich"),("金玟哉","Min-jae Kim"),
    ("于帕梅卡诺","Dayot Upamecano"),("格纳布里","Serge Gnabry"),("穆勒","Thomas Muller"),
    ("诺伊尔","Manuel Neuer"),("戴维斯","Alphonso Davies"),
    ("科贝尔","Gregor Kobel"),("布兰特","Julian Brandt"),("西蒙斯","Xavi Simons"),
    ("劳塔罗","Lautaro Martinez"),("图拉姆","Marcus Thuram"),("巴雷拉","Nicolo Barella"),
    ("恰尔汗奥卢","Hakan Calhanoglu"),("巴斯托尼","Alessandro Bastoni"),("迪马尔科","Federico Dimarco"),
    ("普利西奇","Christian Pulisic"),("莱奥","Rafael Leao"),("特奥","Theo Hernandez"),
    ("迈尼昂","Mike Maignan"),
    ("奥斯梅恩","Victor Osimhen"),("K77","Khvicha Kvaratskhelia"),
    ("弗拉霍维奇","Dusan Vlahovic"),("基耶萨","Federico Chiesa"),("伊尔迪兹","Kenan Yildiz"),
    ("登贝莱","Ousmane Dembele"),("巴尔科拉","Bradley Barcola"),("哈基米","Achraf Hakimi"),
    ("维蒂尼亚","Vitinha"),("扎伊尔-埃梅里","Warren Zaire-Emery"),("多纳鲁马","Gianluigi Donnarumma"),
    ("马尔基尼奥斯","Marquinhos"),("努诺·门德斯","Nuno Mendes"),("拉莫斯","Goncalo Ramos"),
    ("李刚仁","Kang-in Lee"),("若昂·内维斯","Joao Neves"),
    ("C罗","Cristiano Ronaldo"),("梅西","Lionel Messi"),("内马尔","Neymar Jr"),
]

ssl_ctx = ssl.create_default_context()
ssl_ctx.check_hostname = False
ssl_ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
HEADERS = {'User-Agent': UA}

def safe(name): return name.replace('/','_').replace('\\','_')
def exists(cn):
    for e in ['.jpg','.png','.webp','.jpeg']:
        p=os.path.join(IMAGE_DIR,safe(cn)+e)
        if os.path.exists(p) and os.path.getsize(p)>3000: return True
    return False

def dl(url,path,to=20):
    req=urllib.request.Request(url,headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=to, context=ssl_ctx) as r:
            d=r.read()
            ct=r.headers.get('Content-Type','')
            if len(d)<3000: return False
            if 'text/html' in ct and len(d)<50000: return False
            with open(path,'wb') as f: f.write(d); return True
    except: return False

def url_sz(url):
    """HEAD请求获取实际大小，失败返回0"""
    req=urllib.request.Request(url,headers={'User-Agent':UA},method='HEAD')
    try:
        with urllib.request.urlopen(req,timeout=8,context=ssl_ctx) as r:
            return int(r.headers.get('Content-Length',0))
    except:
        try:
            req2=urllib.request.Request(url,headers={'User-Agent':UA,'Range':'bytes=0-0'})
            with urllib.request.urlopen(req2,timeout=8,context=ssl_ctx) as r:
                cr=r.headers.get('Content-Range','')
                m=re.search(r'/(\d+)',cr)
                return int(m.group(1)) if m else 0
        except: return 0


# ========== 来源1: Wikipedia ==========
def get_wiki(en_name):
    """Wikipedia API → 词条图片"""
    try:
        surl="https://en.wikipedia.org/w/api.php?"+urllib.parse.urlencode({
            'action':'query','list':'search','srsearch':en_name+' footballer',
            'srlimit':1,'format':'json'})
        req=urllib.request.Request(surl,headers={'User-Agent':UA})
        with urllib.request.urlopen(req,timeout=10,context=ssl_ctx) as r:
            result=json.loads(r.read())
        titles=result.get('query',{}).get('search',[])
        if not titles: return None
        iurl="https://en.wikipedia.org/w/api.php?"+urllib.parse.urlencode({
            'action':'query','titles':titles[0]['title'],
            'prop':'pageimages','piprop':'original','format':'json'})
        req2=urllib.request.Request(iurl,headers={'User-Agent':UA})
        with urllib.request.urlopen(req2,timeout=10,context=ssl_ctx) as r:
            ir=json.loads(r.read())
        for pid,pdata in ir.get('query',{}).get('pages',{}).items():
            src=pdata.get('original',{}).get('source','')
            if src and ('.jpg' in src or '.png' in src):
                return re.sub(r'/\d+px-','/400px-',src)
    except: return None


# ========== 来源2: 百度百科（页面爬取，不用API）==========
def get_baike_page(cn_name):
    """爬百度百科页面 → 提取bkimg图片 → HEAD过滤 → 取最大有效图"""
    page_url=f"https://baike.baidu.com/item/{urllib.parse.quote(cn_name)}"
    req=urllib.request.Request(page_url,headers={
        'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9',
        'Referer':'https://baike.baidu.com/',
    })
    try:
        with urllib.request.urlopen(req,timeout=15,context=ssl_ctx) as resp:
            html=resp.read().decode('utf-8',errors='ignore')
    except: return None

    imgs=re.findall(r'src="(https?://bkimg\.cdn\.bcebos\.com/[^"]+)"',html)
    imgs+=['https:'+i for i in re.findall(r'src="(//bkimg\.cdn\.bcebos\.com/[^"]+)"',html)]

    best=(0,None)
    seen=set()
    for u in imgs:
        base=re.sub(r'\?x-bce-process.*$','',u).split('-bkimg-process')[0]
        if base in seen: continue
        seen.add(base)
        sz=url_sz(u)
        if sz>best[0] and sz>15000:
            best=(sz,u)

    return best[1] if best[1] else None


# ========== 来源3: FBref ==========
def get_fbref(en_name):
    slug=en_name.lower().replace(' ','-').replace('.','')
    for tpl in [f"https://fbref.com/req/headshots/{slug}.png",
                 f"https://cdn.fbref.com/static/headshots/{slug}.png"]:
        if url_sz(tpl)>3000: return tpl
    return None


# ========== 主流程 ==========
def main():
    total=len(PLAYERS)
    print(f"🎯 {total} 张 | 来源: Wikipedia > 百度百科页面 > FBref\n")
    have,miss=[],[]
    for i,(cn,en) in enumerate(PLAYERS,1):
        out=os.path.join(IMAGE_DIR,safe(cn)+'.jpg')
        if exists(cn):
            print(f"  [{i}/{total}] ✅ {cn}"); have.append({"cn":cn,"en":en,"status":"exists"}); continue
        print(f"  [{i}/{total}] 🔄 {cn} ...",end=' ',flush=True)
        ok=False; src=""
        # 按优先级尝试
        for label,getter in [("Wiki",lambda:get_wiki(en)),("Baike",lambda:get_baike_page(cn)),("FBref",lambda:get_fbref(en))]:
            if not ok:
                url=getter()
                if url and dl(url,out): ok=True; src=label
        print(f"✅ {src}" if ok else "❌")
        (have if ok else miss).append({"cn":cn,"en":en,"status":src if ok else ""})
        time.sleep(0.25)

    files=sorted([f for f in os.listdir(IMAGE_DIR)
        if f.endswith(('.jpg','.png','.gif','.webp')) and f!='manifest.json'])
    with open(os.path.join(IMAGE_DIR,'manifest.json'),'w') as mf:
        json.dump(files,mf,indent=2,ensure_ascii=False)
    report={"total":total,"have_count":len(have),"miss_count":len(miss),
            "have":have,"miss":miss,"generated_at":time.strftime("%Y-%m-%d %H:%M:%S")}
    rp=os.path.join(os.path.dirname(__file__),'report.json')
    with open(rp,'w',encoding='utf-8') as f: json.dump(report,f,indent=2,ensure_ascii=False)
    print(f"\n{'='*50}\n📊 ✅{len(have)} ❌{len(miss)}/{total}\n📷 {len(files)}张 → images/\n📋 report.json")

if __name__=='__main__':
    main()
