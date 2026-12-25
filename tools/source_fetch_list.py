import re, json, html, subprocess, os, sys
cats=['emniyet-asma-kilitler','elektrik-devre-kesiciler','kablo-kilitleme-ekipmanlari','vana-kilitleme-ekipmanlari','kilit-coklandiricilar','elektrik-ve-pnomatik-kilitleme-ekipmanlari','grup-kilit-kutusu','lockout-istasyon-canta','tehlike-uyari-etiketleri','set-urunler']
pat=re.compile(r'<a href="(/tr/urun/[^"]+)">\s*<div class="shop-item">\s*<div class="shop-image">\s*<img src="([^"]+)" alt="([^"]*)">.*?<h3>(.*?)</h3>',re.S)
out={}
for c in cats:
    items=[];seen=set()
    for p in range(1,8):
        url=f'https://www.incloto.com/tr/urunler/eku/{c}'+(f'?page={p}&' if p>1 else '')
        s=subprocess.run(['curl','-sS','-m','30',url],capture_output=True,text=True).stdout
        new=0
        for href,img,alt,h3 in pat.findall(s):
            if href in seen: continue
            seen.add(href);new+=1
            items.append({'href':href,'img':html.unescape(img),'name':html.unescape(re.sub(r'\s+',' ',h3)).strip()})
        if not new: break
    out[c]=items; print(c,len(items),file=sys.stderr)
json.dump(out,open('list.json','w'),ensure_ascii=False,indent=1)
