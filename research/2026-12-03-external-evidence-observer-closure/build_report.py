"""Render the integrated research report; scientific evidence remains in source JSON/code."""
from pathlib import Path
import re
import html
import json
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'INTEGRATED_REPORT.md'
if not SOURCE.exists():
    SOURCE=ROOT/'REPORT.md'
OUT=ROOT/'deliverables'
OUT.mkdir(exist_ok=True)
PDF=OUT/'TORUS_TLD_Outside_Evidence_Pass_2026-12-03.pdf'
fonts=Path('/usr/share/fonts/truetype/dejavu')
for name,filename in [('DVS','DejaVuSans.ttf'),('DVS-Bold','DejaVuSans-Bold.ttf'),('DVS-Italic','DejaVuSans-Oblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts/filename)))
pdfmetrics.registerFontFamily('DVS',normal='DVS',bold='DVS-Bold',italic='DVS-Italic',boldItalic='DVS-Bold')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyResearch',fontName='DVS',fontSize=9.5,leading=13.4,spaceAfter=7.5,textColor=colors.HexColor('#182235'),splitLongWords=True))
styles.add(ParagraphStyle(name='TitleResearch',fontName='DVS-Bold',fontSize=21,leading=25,spaceAfter=14,textColor=colors.HexColor('#102f49')))
styles.add(ParagraphStyle(name='H1Research',fontName='DVS-Bold',fontSize=14.4,leading=18,spaceBefore=17,spaceAfter=9,keepWithNext=True,textColor=colors.HexColor('#123d59')))
styles.add(ParagraphStyle(name='H2Research',fontName='DVS-Bold',fontSize=11,leading=15,spaceBefore=10,spaceAfter=7,keepWithNext=True,textColor=colors.HexColor('#174d64')))
styles.add(ParagraphStyle(name='Cell',fontName='DVS',fontSize=8.0,leading=10.6,textColor=colors.HexColor('#172335')))
styles.add(ParagraphStyle(name='CellHead',fontName='DVS-Bold',fontSize=8.0,leading=10.6,textColor=colors.white))
styles.add(ParagraphStyle(name='BulletResearch',parent=styles['BodyResearch'],leftIndent=11,firstLineIndent=-8,spaceAfter=5))
styles.add(ParagraphStyle(name='ReferenceResearch',parent=styles['BodyResearch'],fontSize=8.6,leading=11.4,spaceAfter=6))

def inline(s):
    s=s.replace('\u2011','-').replace('\u2013','-').replace('\u2014','-')
    s=html.escape(s,quote=False)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`([^`]+)`',r'<font color="#174d64">\1</font>',s)
    s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<i>\1</i>',s)
    return s

def footer(c,doc):
    c.saveState()
    w,h=doc.pagesize
    c.setStrokeColor(colors.HexColor('#c8d4df'));c.line(44,39,w-44,39)
    c.setFont('DVS',7.3);c.setFillColor(colors.HexColor('#526176'))
    c.drawString(44,26,'TORUS / TLD / ControllerGate | bounded research assessment | 3 Dec 2026 UTC / 2 Dec Las Vegas')
    c.drawRightString(w-44,26,str(doc.page))
    if doc.page>1:
        c.setFont('DVS',7.5);c.drawString(44,h-31,'OUTSIDE EVIDENCE PASS  |  Observer closure and functional dynamics')
    c.restoreState()

lines=SOURCE.read_text().splitlines()
story=[];i=0;table_count=0
while i<len(lines):
    line=lines[i].strip()
    if not line:
        i+=1;continue
    if line.startswith('!['):
        match=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line)
        if not match:raise ValueError(line)
        image_path=ROOT/match.group(2)
        if image_path.suffix=='.svg':image_path=image_path.with_suffix('.png')
        img=Image(str(image_path),width=524,height=209.6)
        story.append(KeepTogether([Spacer(1,5),img,Spacer(1,8)]))
        i+=1;continue
    if line.startswith('|'):
        table=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r'[:\- ]+',c) for c in cells):table.append(cells)
            i+=1
        n=len(table[0]);widths=([144]+[76]*5) if n==6 else ([170,354] if n==2 else [524/n]*n)
        data=[[Paragraph(inline(c),styles['CellHead'] if j==0 else styles['Cell']) for c in row] for j,row in enumerate(table)]
        t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173d59')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f0f5f9'),colors.white]),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#173d59')),('LINEBELOW',(0,1),(-1,-1),.35,colors.HexColor('#d7e1e8'))]))
        story.extend([Spacer(1,4),t,Spacer(1,9)]);table_count+=1;continue
    if line.startswith('# '):
        story.append(Paragraph(inline(line[2:]),styles['TitleResearch']));i+=1;continue
    if line.startswith('## '):
        story.append(Paragraph(inline(line[3:]),styles['H1Research']));i+=1;continue
    if line.startswith('### '):
        story.append(Paragraph(inline(line[4:]),styles['H2Research']));i+=1;continue
    if line.startswith('- '):
        story.append(Paragraph('• '+inline(line[2:]),styles['BulletResearch']));i+=1;continue
    paragraph=[line];i+=1
    while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','- ')):
        paragraph.append(lines[i].strip());i+=1
    style=styles['ReferenceResearch'] if re.match(r'^\*\*P[1-8]\.',paragraph[0]) else styles['BodyResearch']
    story.append(Paragraph(inline(' '.join(paragraph)),style))

doc=SimpleDocTemplate(str(PDF),pagesize=(612,792),leftMargin=44,rightMargin=44,topMargin=49,bottomMargin=51,title='TORUS, TLD and ControllerGate: Outside Evidence and Observer Closure',author='Prepared for Brad by Halcyon',subject='Conditional methods results, source recovery, repairs and scientific limits')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
r=PdfReader(str(PDF));texts=[p.extract_text() or '' for p in r.pages]
needles=['4,096','88 distinct','0.24478208','0.03915410','0.961538','Publication decision','Selected primary references']
missing=[s for s in needles if s not in '\n'.join(texts)]
if missing:raise RuntimeError(missing)
receipt={'pages':len(r.pages),'bytes':PDF.stat().st_size,'source_words':len(SOURCE.read_text().split()),'tables':table_count,'required_content_present':True,'visual_review':'PENDING','file':PDF.name}
(OUT/'PDF_CHECKS.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
