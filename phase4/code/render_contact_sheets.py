"""PDF visual QA contact sheets from Poppler page renders."""
from pathlib import Path
from PIL import Image, ImageDraw
p4=Path(__file__).resolve().parents[1]
for name in ['evidence','research']:
    pages=sorted((p4/'qa'/name).glob('page-*.png'))
    for k in range(0,len(pages),4):
        chosen=pages[k:k+4]
        w,h=Image.open(chosen[0]).size
        canvas=Image.new('RGB',(2*(w+10),2*(h+32)), '#dddddd')
        draw=ImageDraw.Draw(canvas)
        for j,page in enumerate(chosen):
            x,y=(j%2)*(w+10),(j//2)*(h+32)
            canvas.paste(Image.open(page),(x,y+24))
            draw.text((x+10,y+5),f'{name} / {page.stem}',fill='black')
        canvas.save(p4/'qa'/name/f'contact-{k//4+1}.png')
    print(name,len(pages),'pages')
