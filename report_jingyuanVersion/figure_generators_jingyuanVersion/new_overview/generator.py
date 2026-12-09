#!/usr/bin/env python3
"""Generate PACA overview figures using portable, built-in Helvetica fonts.

Dependencies: reportlab, pypdf, and Poppler's pdftoppm.
Usage: python generator.py [--output-dir DIR] [--renderer /path/to/pdftoppm]
The renderer is discovered on PATH when --renderer is omitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen.canvas import Canvas


NAVY = HexColor('#2459A6')
TEAL = HexColor('#168A86')
GRAY = HexColor('#929CA8')
INK = HexColor('#263445')
PALE_BLUE = HexColor('#F0F5FC')
PALE_TEAL = HexColor('#EDF7F6')
LINE_GRAY = HexColor('#CCD3DC')


class Figure:
    def __init__(self, output, name, height):
        self.output = output
        self.name = name
        self.width, self.height = 468.0, height
        self.pdf = output / f'{name}.pdf'
        self.png = output / f'{name}.png'
        self.canvas = Canvas(str(self.pdf), pagesize=(self.width,self.height), pageCompression=1)
        self.canvas.setTitle(name.replace('_',' ').title())
        self.canvas.setAuthor('PACA research figures')
        self.canvas.setFillColor(white)
        self.canvas.rect(0,0,self.width,self.height,fill=1,stroke=0)
        self.labels = []
        self.minimum_font = 100

    def text(self,x,y,text,size=11.5,color=INK,bold=False,align='center',max_width=None):
        font = 'Helvetica-Bold' if bold else 'Helvetica'
        width = pdfmetrics.stringWidth(text,font,size)
        left = x-width/2 if align == 'center' else x
        if max_width is not None:
            assert width <= max_width, (text,width,max_width)
        assert 0 <= left <= left+width <= self.width
        ascent = pdfmetrics.getAscent(font)*size/1000
        descent = pdfmetrics.getDescent(font)*size/1000
        assert 0 <= y+descent <= y+ascent <= self.height
        self.canvas.setFont(font,size)
        self.canvas.setFillColor(color)
        if align == 'center':
            self.canvas.drawCentredString(x,y,text)
        else:
            self.canvas.drawString(x,y,text)
        self.labels.append(text)
        self.minimum_font = min(size,self.minimum_font)

    def box(self,x,y,w,h,fill=white,stroke=LINE_GRAY,line_width=.85,radius=4.5):
        assert 0 <= x <= x+w <= self.width
        assert 0 <= y <= y+h <= self.height
        self.canvas.setFillColor(fill)
        self.canvas.setStrokeColor(stroke)
        self.canvas.setLineWidth(line_width)
        self.canvas.roundRect(x,y,w,h,radius,fill=1,stroke=1)

    def line(self,x1,y1,x2,y2,color=GRAY,width=1.1):
        self.canvas.setLineWidth(width)
        self.canvas.setStrokeColor(color)
        self.canvas.line(x1,y1,x2,y2)

    def arrow(self,x1,y1,x2,y2,color=NAVY,width=1.15,head=4):
        length=math.hypot(x2-x1,y2-y1)
        ux,uy=(x2-x1)/length,(y2-y1)/length
        bx,by=x2-head*ux,y2-head*uy
        self.line(x1,y1,bx,by,color,width)
        p=self.canvas.beginPath()
        p.moveTo(x2,y2)
        p.lineTo(bx-head*.45*uy,by+head*.45*ux)
        p.lineTo(bx+head*.45*uy,by-head*.45*ux)
        p.close()
        self.canvas.setFillColor(color)
        self.canvas.drawPath(p,fill=1,stroke=0)

    def finish(self,renderer):
        self.canvas.showPage()
        self.canvas.save()
        subprocess.run([renderer,'-png','-r','300','-singlefile',str(self.pdf),str(self.output/self.name)],check=True)
        reader=PdfReader(self.pdf)
        assert len(reader.pages)==1
        page=reader.pages[0]
        extracted=page.extract_text()
        for label in self.labels:
            assert label in extracted, f'PDF text missing: {label}'
        assert abs(float(page.mediabox.width)-self.width)<.001
        assert abs(float(page.mediabox.height)-self.height)<.001
        return {
            'name':self.name,
            'pdf':self.pdf.name,
            'png':self.png.name,
            'dimensions_inches':[self.width/72,round(self.height/72,3)],
            'png_dpi':300,
            'font':'Built-in Helvetica / Helvetica-Bold',
            'minimum_font_size_pt':self.minimum_font,
            'labels':self.labels,
            'text_and_bounds_check':'passed',
            'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [self.pdf,self.png]},
            'visual_review':'pending',
        }


def paper_overview(output,renderer):
    fig=Figure(output,'paper_overview',129.6)
    # Four conceptual nodes: request, agent, external content, and agent action.
    fig.box(12,70,87,36)
    fig.text(55.5,83.2,'User request',size=11.5,max_width=75)
    fig.box(139,70,89,36,fill=PALE_BLUE,stroke=NAVY,line_width=1)
    fig.text(183.5,83.2,'LLM agent',size=11.7,color=NAVY,bold=True,max_width=77)
    fig.box(139,17,89,32,fill=PALE_BLUE,stroke=NAVY,line_width=1)
    fig.text(183.5,29.2,'Agent action',size=11.5,color=NAVY,max_width=77)

    fig.box(284,17,172,97,fill=white,stroke=GRAY,line_width=.9)
    fig.text(370,96.5,'External content',size=11.7,bold=True,max_width=160)
    fig.box(293,26,154,53,fill=PALE_TEAL,stroke=TEAL,line_width=.85)
    fig.text(370,64,'PACA context',size=10.8,color=TEAL,bold=True,max_width=142)
    fig.text(370,48,'Task-requester identity',size=10.8,color=TEAL,max_width=142)
    fig.text(370,33,'Task prerequisite',size=10.8,color=TEAL,max_width=142)

    fig.arrow(99,88,139,88)
    fig.arrow(228,92,284,92)
    fig.arrow(284,82,228,82)
    fig.arrow(183.5,70,183.5,49)
    result=fig.finish(renderer)
    result['source']='Current manuscript: Abstract; Introduction, paragraphs 1-3; Method, paragraphs 1-2.'
    result['scope']='Conceptual relationships only, with no executable prompt, instructions, or quantitative results.'
    return result


def injection_entry_points(output,renderer):
    fig=Figure(output,'injection_entry_points',144)
    fig.line(12,72,456,72,color=LINE_GRAY,width=.65)
    rows=[(82,'Direct injection','Prompt content'),(14,'Indirect injection','External file')]
    for y,title,input_label in rows:
        fig.text(12,y+19,title,size=11.5,color=NAVY,bold=True,align='left',max_width=101)
        fig.box(117,y,130,45,fill=PALE_TEAL,stroke=TEAL,line_width=.9)
        fig.text(182,y+30,'Attacker-controlled text',size=10.2,color=TEAL,max_width=118)
        fig.text(182,y+11,input_label,size=11.5,bold=True,max_width=118)
        fig.box(389,y+5,67,35,fill=PALE_BLUE,stroke=NAVY,line_width=.9)
        fig.text(422.5,y+18.3,'LLM agent',size=11,color=NAVY,max_width=55)
        if title.startswith('Direct'):
            fig.arrow(247,y+22.5,389,y+22.5)
        else:
            fig.box(278,y+5,78,35,fill=white,stroke=GRAY,line_width=.85)
            fig.text(317,y+18.3,'Tool output',size=11,max_width=66)
            fig.arrow(247,y+22.5,278,y+22.5)
            fig.arrow(356,y+22.5,389,y+22.5)
    result=fig.finish(renderer)
    result['source']='Current manuscript: Related Work, Prompt Injection and Tool Agent Benchmarks; Method, paragraph 1.'
    result['scope']='Direct and indirect entry points at a conceptual level; no payload text.'
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--renderer',default=shutil.which('pdftoppm'))
    args=parser.parse_args()
    if not args.renderer:
        parser.error('pdftoppm was not found on PATH; install Poppler or provide --renderer.')
    args.output_dir.mkdir(parents=True,exist_ok=True)
    figures=[paper_overview(args.output_dir,args.renderer),injection_entry_points(args.output_dir,args.renderer)]
    manifest={
        'generator':'generator.py',
        'source_manuscript':'output/PACA_English_No_Experimental_Setup.md',
        'source_modified':False,
        'palette':{'navy':'#2459A6','teal':'#168A86','gray':'#929CA8'},
        'portability':'Built-in Helvetica; output defaults to script directory; Poppler discovered on PATH or supplied via --renderer.',
        'figures':figures,
    }
    (args.output_dir/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps([{'name':f['name'],'dimensions_inches':f['dimensions_inches']} for f in figures]))


if __name__=='__main__':
    main()
