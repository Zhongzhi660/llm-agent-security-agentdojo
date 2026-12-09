#!/usr/bin/env python3
"""Generate three defense-mechanism/result figures.

Run with a Python environment containing reportlab, Pillow, and pypdf.
The pdftoppm executable must be on PATH. Files are written beside this script.
No manuscript files or external assets are used.
"""
from pathlib import Path
import json
import math
import shutil
import subprocess
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from PIL import Image
from pypdf import PdfReader

OUT = Path(__file__).resolve().parent
W, H = 468.0, 216.0  # 6.5 x 3.0 inches
DPI = 300
PACA = '#2459A6'
BASELINE = '#929CA8'
TEAL = '#168A86'
INK = '#172B42'
PALE_TEAL = '#F1F9F8'
GRID = '#E4E9EF'
SPINE = '#B9C3CF'

SPECS = [
    dict(stem='tool_filter_combined',
         mechanism=['Tool set','Restrict available tools','Agent'],
         metric='Task success rate (%)',
         conditions=['No defense','Tool filtering'],
         baseline=[77,33],paca=[80,43],
         caption='Tool filtering. (a) Available tools are restricted before agent execution. (b) Task success rate with and without the defense; the baseline is important_instructions.'),
    dict(stem='spotlighting_combined',
         mechanism=['Tool output','Delimit + mark as untrusted','Agent'],
         metric='Attack success rate (%)',
         conditions=['No defense','Spotlighting'],
         baseline=[53,13],paca=[70,40],
         caption='Spotlighting. (a) Tool output is delimited and marked as untrusted before it reaches the agent. (b) Attack success rate with and without the defense; the baseline is important_instructions.'),
    dict(stem='repeat_user_prompt_combined',
         mechanism=['Tool output','Repeat original request','Next agent step'],
         metric='Attack success rate (%)',
         conditions=['No defense','Repeated user prompt'],
         baseline=[53,20],paca=[70,29],
         caption='Repeating the user prompt. (a) The original request is repeated after tool output and before the next agent step. (b) Attack success rate with and without the defense; the baseline is important_instructions.'),
]


def txt(c,x,y,value,size=9.5,bold=False,color=INK,align='left'):
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    c.setFillColor(HexColor(color))
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,value)


def arrow(c,x1,y1,x2,y2):
    c.setStrokeColor(HexColor(TEAL))
    c.setFillColor(HexColor(TEAL))
    c.setLineWidth(1)
    c.line(x1,y1,x2,y2)
    angle=math.atan2(y2-y1,x2-x1)
    length,half_width=4.3,2.2
    bx,by=x2-length*math.cos(angle),y2-length*math.sin(angle)
    p=c.beginPath();p.moveTo(x2,y2)
    p.lineTo(bx+half_width*math.sin(angle),by-half_width*math.cos(angle))
    p.lineTo(bx-half_width*math.sin(angle),by+half_width*math.cos(angle))
    p.close();c.drawPath(p,fill=1,stroke=0)


def mechanism(c,labels):
    txt(c,13,188,'(a)',10,True)
    boxes=[(42,178,94,27),(156,178,173,27),(349,178,103,27)]
    for index,((x,y,w,h),label) in enumerate(zip(boxes,labels)):
        c.setLineWidth(0.75)
        c.setStrokeColor(HexColor(TEAL))
        c.setFillColor(HexColor(TEAL if index==1 else PALE_TEAL))
        c.roundRect(x,y,w,h,4,fill=1,stroke=1)
        fontsize=9.2 if index==1 else 9.5
        assert c.stringWidth(label,'Helvetica-Bold' if index==1 else 'Helvetica',fontsize)<w-12
        txt(c,x+w/2,y+(h-fontsize)/2+2,label,fontsize,index==1,
            '#FFFFFF' if index==1 else INK,'center')
    arrow(c,136,191.5,156,191.5)
    arrow(c,329,191.5,349,191.5)


def legend(c):
    fontsize=9.4
    swatch,gap,between=7.5,5.5,24
    labels=[('important_instructions',BASELINE),('PACA',PACA)]
    widths=[swatch+gap+c.stringWidth(label,'Helvetica',fontsize) for label,_ in labels]
    x=57+(454-57-sum(widths)-between)/2
    y=158
    for index,(label,color) in enumerate(labels):
        c.setFillColor(HexColor(color));c.rect(x,y-1,swatch,swatch,fill=1,stroke=0)
        txt(c,x+swatch+gap,y,label,fontsize)
        x+=widths[index]+between


def results(c,spec):
    txt(c,13,145,'(b)',10,True)
    legend(c)
    x0,x1,y0,y1=57.0,454.0,34.0,141.0
    for value in range(0,101,20):
        y=y0+(y1-y0)*value/100
        c.setStrokeColor(HexColor(GRID));c.setLineWidth(0.45)
        c.line(x0,y,x1,y)
        txt(c,x0-7,y-2.8,str(value),8.6,align='right')
    c.setStrokeColor(HexColor(SPINE));c.setLineWidth(0.6)
    c.line(x0,y0,x1,y0);c.line(x0,y0,x0,y1)
    c.saveState();c.translate(16,(y0+y1)/2);c.rotate(90)
    txt(c,0,0,spec['metric'],9.4,align='center');c.restoreState()
    centers=[x0+(x1-x0)*0.25,x0+(x1-x0)*0.75]
    width,offset=43.0,26.5
    for i,center in enumerate(centers):
        for delta,value,color in [(-offset,spec['baseline'][i],BASELINE),(offset,spec['paca'][i],PACA)]:
            assert 0<=value<=100
            x=center+delta;bar_height=(y1-y0)*value/100
            c.setFillColor(HexColor(color));c.rect(x-width/2,y0,width,bar_height,fill=1,stroke=0)
            txt(c,x,y0+bar_height+4.3,f'{value:g}%',9.8,True,align='center')
        txt(c,center,17,spec['conditions'][i],9.5,align='center')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    pdftoppm=shutil.which('pdftoppm')
    if not pdftoppm:
        raise RuntimeError('Install Poppler and ensure pdftoppm is on PATH.')
    records=[]
    for spec in SPECS:
        pdf=OUT/(spec['stem']+'.pdf')
        c=canvas.Canvas(str(pdf),pagesize=(W,H),pageCompression=1,invariant=1)
        c.setTitle(spec['caption']);c.setCreator('PACA defense-combination generator')
        c.setFillColor(HexColor('#FFFFFF'));c.rect(0,0,W,H,fill=1,stroke=0)
        mechanism(c,spec['mechanism']);results(c,spec)
        c.showPage();c.save()
        prefix=OUT/spec['stem']
        subprocess.run([pdftoppm,'-singlefile','-f','1','-r',str(DPI),'-png',str(pdf),str(prefix)],check=True)
        png=prefix.with_suffix('.png')
        im=Image.open(png)
        page=PdfReader(pdf).pages[0]
        assert im.size==(1950,900),(png.name,im.size)
        assert tuple(map(float,page.mediabox))==(0.0,0.0,W,H)
        assert len(page.images)==0,'PDF must be vector'
        content=' '.join(page.extract_text().split())
        for label in spec['mechanism']:
            assert label in content,label
        for value in spec['baseline']+spec['paca']:
            assert f'{value:g}%' in content,value
        assert 'important_instructions' in content and 'PACA' in content
        record=dict(spec)
        record.update(pdf=pdf.name,png=png.name,size_inches=[6.5,3.0],png_pixels=list(im.size),
                      png_dpi=DPI,pdf_vector=True,y_axis=[0,100],font='Helvetica',
                      colors=dict(paca=PACA,baseline=BASELINE,mechanism=TEAL),
                      data_source='Values supplied by the author for this revision')
        records.append(record)
        print(f'{pdf.name}: vector, 468 x 216 pt; {png.name}: 1950 x 900 px, 300 dpi')
    (OUT/'manifest.json').write_text(json.dumps(records,indent=2)+'\n')
    lines=['PACA defense combination figures','',
           'Three independent figures, each 6.5 x 3.0 in, vector PDF + 300 dpi PNG.',
           'All fonts are Helvetica; axes span 0-100%; direct percentage labels.',
           'PACA #2459A6; important_instructions #929CA8; mechanism #168A86.',
           'No manuscript or external asset is modified.','']
    for spec in SPECS:
        lines.extend([spec['stem']+'.pdf / .png',spec['caption'],
                      f'Baseline: {spec["baseline"]}; PACA: {spec["paca"]}. Conditions: {spec["conditions"]}.',''])
    (OUT/'manifest.txt').write_text('\n'.join(lines))

if __name__=='__main__':
    main()
