from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
base=Path(__file__).resolve().parent
for kind in ['final']:
    pages=sorted((base/f'render_{kind}').glob('page-*.png'))
    for start in range(0,len(pages),4):
        canvas=Image.new('RGB',(1200,1700),'#ddd')
        d=ImageDraw.Draw(canvas)
        for j,p in enumerate(pages[start:start+4]):
            im=Image.open(p).convert('RGB')
            im.thumbnail((580,810))
            x=(j%2)*600+(600-im.width)//2;y=(j//2)*850+25
            canvas.paste(im,(x,y));d.text(((j%2)*600+15,(j//2)*850+5),p.stem,fill='black')
        canvas.save(base/f'contact_{kind}_{start//4+1}.png')
print('contact sheets written')
