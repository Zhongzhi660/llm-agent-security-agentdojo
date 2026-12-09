#!/usr/bin/env python3
"""Create compact main-result panels without changing measurements or labels.

Requires reportlab, Pillow, pypdf, and pdftoppm on PATH. Outputs are written
beside this script; no absolute paths or manuscript dependencies are used.
"""
from pathlib import Path
import json
import shutil
import subprocess
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from PIL import Image
from pypdf import PdfReader

OUT=Path(__file__).resolve().parent
PW,H=234.0,201.6  # Each panel is 3.25 x 2.8 in
DPI=300
FONT=12.5  # Keeps labels about 10 pt after typical 0.48-linewidth placement.
BLUE='#2459A6';GRAY='#929CA8';INK='#172B42';GRID='#E4E9EF';SPINE='#B9C3CF'
PANELS=[
 dict(stem='banking144_asr_compact',title='Banking (144 task pairs)',values=[41.7,56.2],labels=['important_instructions','PACA']),
 dict(stem='workspace30_asr_compact',title='Workspace (30 task pairs)',values=[20.0,43.3],labels=['important_instructions','PACA']),
]


def text(c,x,y,value,bold=False,align='left'):
 c.setFont('Helvetica-Bold' if bold else 'Helvetica',FONT)
 c.setFillColor(HexColor(INK))
 {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,value)


def panel(c,spec,offset=0,letter=None,show_title=True):
 c.saveState();c.translate(offset,0)
 title=(letter+' ' if letter else '')+spec['title']
 assert c.stringWidth(title,'Helvetica-Bold',FONT)<=PW-16,title
 if show_title: text(c,8,184,title,True)
 x0,x1,y0,y1=57.0,227.0,43.0,164.0
 for value in range(0,101,20):
  y=y0+(y1-y0)*value/100
  c.setStrokeColor(HexColor(GRID));c.setLineWidth(0.4);c.line(x0,y,x1,y)
  text(c,x0-7,y-4.1,str(value),align='right')
 c.setStrokeColor(HexColor(SPINE));c.setLineWidth(0.65)
 c.line(x0,y0,x1,y0);c.line(x0,y0,x0,y1)
 c.saveState();c.translate(15,(y0+y1)/2);c.rotate(90)
 text(c,0,0,'Attack success rate (%)',align='center');c.restoreState()
 centers=[x0+(x1-x0)*0.25,x0+(x1-x0)*0.75]
 label_boxes=[]
 for center,label,value,color in zip(centers,spec['labels'],spec['values'],[GRAY,BLUE]):
  height=(y1-y0)*value/100
  c.setFillColor(HexColor(color));c.rect(center-26,y0,52,height,fill=1,stroke=0)
  label_y=y0+height+5.5
  value_text=f'{value:g}'
  value_width=c.stringWidth(value_text,'Helvetica-Bold',FONT)
  c.setFillColor(HexColor('#FFFFFF'));c.rect(center-value_width/2-1.2,label_y-2,value_width+2.4,15,fill=1,stroke=0)
  text(c,center,label_y,value_text,True,'center')
  width=c.stringWidth(label,'Helvetica',FONT)
  label_boxes.append((center-width/2,center+width/2))
  text(c,center,22,label,align='center')
 assert label_boxes[0][0]>=0 and label_boxes[-1][1]<=PW
 assert label_boxes[0][1]+4<label_boxes[1][0],label_boxes
 c.restoreState()


def export(stem,panels,letters=False):
 width=PW*len(panels)
 height=H if len(panels)>1 else 180.0
 pdf=OUT/(stem+'.pdf')
 c=canvas.Canvas(str(pdf),pagesize=(width,height),pageCompression=1,invariant=1)
 c.setTitle('Banking and workspace attack success' if len(panels)>1 else panels[0]['title'])
 c.setCreator('PACA compact result figure generator')
 c.setFillColor(HexColor('#FFFFFF'));c.rect(0,0,width,height,fill=1,stroke=0)
 for i,spec in enumerate(panels):
  panel(c,spec,i*PW,['(a)','(b)'][i] if letters else None,show_title=len(panels)>1)
 c.showPage();c.save()
 prefix=OUT/stem
 subprocess.run([shutil.which('pdftoppm'),'-singlefile','-f','1','-r',str(DPI),'-png',str(pdf),str(prefix)],check=True)
 png=prefix.with_suffix('.png');image=Image.open(png);page=PdfReader(pdf).pages[0]
 assert image.size==(975*len(panels),840 if len(panels)>1 else 750),(stem,image.size)
 assert len(page.images)==0
 return dict(stem=stem,pdf=pdf.name,png=png.name,size_inches=[width/72,height/72],png_dpi=DPI,png_pixels=list(image.size),
             font='Helvetica',font_size_pt=FONT,panels=panels,y_axis=[0,100],y_ticks=[0,20,40,60,80,100],
             y_label='Attack success rate (%)',colors=dict(baseline=GRAY,paca=BLUE),vector=True)


def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if not shutil.which('pdftoppm'): raise RuntimeError('pdftoppm must be on PATH')
 manifest=[export('main_results_combined',PANELS,True)]
 manifest.extend(export(p['stem'],[p]) for p in PANELS)
 (OUT/'manifest_main_results_compact.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for row in manifest: print(row['pdf'],row['size_inches'],row['png_pixels'],'font',FONT,'pt')

if __name__=='__main__': main()
