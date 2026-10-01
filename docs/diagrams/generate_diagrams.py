"""Regenerate repository diagrams as editable SVG and 2x PNG.

Requires Pillow. Both formats are drawn from the same geometry and text layout.
Run from any directory: python docs/diagrams/generate_diagrams.py
No project records or audio files are read.
"""
from __future__ import annotations

from html import escape
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
SCALE = 2
BG = "#F6F8F8"
WHITE = "#FFFFFF"
NAVY = "#17334A"
TEAL = "#007E87"
AMBER = "#B97814"
SLATE = "#536C7A"
BORDER = "#DCE5E8"
TEAL_TINT = "#ECF6F5"
AMBER_TINT = "#FBF3E4"
NAVY_TINT = "#EDF1F5"

def font_path(bold: bool) -> str:
    candidates = [
        Path("C:/Windows/Fonts/seguisb.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    raise RuntimeError("Install Segoe UI or DejaVu Sans to reproduce the diagrams.")

FONT_REGULAR = font_path(False)
FONT_BOLD = font_path(True)

class Diagram:
    def __init__(self, name: str, height: int, title: str, description: str):
        self.name, self.width, self.height = name, 1600, height
        self.title, self.description = title, description
        self.image = Image.new("RGB", (self.width * SCALE, height * SCALE), BG)
        self.draw = ImageDraw.Draw(self.image)
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{height}" viewBox="0 0 {self.width} {height}" role="img" aria-labelledby="title description">',
            f"<title id=\"title\">{escape(title)}</title>",
            f"<desc id=\"description\">{escape(description)}</desc>",
            f'<rect width="{self.width}" height="{height}" fill="{BG}"/>',
        ]
        self.font_cache = {}

    def font(self, size: int, bold: bool = False, scale: int = 1):
        key = (size, bold, scale)
        if key not in self.font_cache:
            self.font_cache[key] = ImageFont.truetype(
                FONT_BOLD if bold else FONT_REGULAR, size * scale
            )
        return self.font_cache[key]

    def rect(self, x, y, w, h, fill=WHITE, stroke=BORDER, radius=18, dashed=False, width=1.5):
        xy = (round(x*SCALE), round(y*SCALE), round((x+w)*SCALE), round((y+h)*SCALE))
        self.draw.rounded_rectangle(xy, radius=round(radius*SCALE), fill=fill,
                                   outline=None if dashed else stroke, width=round(width*SCALE))
        dash = ' stroke-dasharray="8 7"' if dashed else ""
        self.svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{dash}/>'
        )
        if dashed:
            # Match the SVG dashed outline on PNG with a rounded-path approximation.
            pts = []
            r = radius
            for cx, cy, a0 in [(x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)]:
                for j in range(13):
                    a = math.radians(a0 + j*90/12)
                    pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
            pts.append(pts[0])
            self.polyline(pts, stroke, width, dashed=True, svg=False)

    def circle(self, x, y, r, color):
        self.draw.ellipse((round((x-r)*SCALE),round((y-r)*SCALE),
                           round((x+r)*SCALE),round((y+r)*SCALE)), fill=color)
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def polyline(self, points, color=SLATE, width=2.5, dashed=False, svg=True):
        scaled = [(round(x*SCALE),round(y*SCALE)) for x,y in points]
        if not dashed:
            self.draw.line(scaled, fill=color, width=max(1,round(width*SCALE)), joint="curve")
        else:
            travel = 0
            for (x1,y1),(x2,y2) in zip(points,points[1:]):
                length = math.hypot(x2-x1,y2-y1)
                if not length:
                    continue
                pos = 0
                while pos < length:
                    phase = travel % 15
                    on = phase < 8
                    step = min(length-pos, (8-phase) if on else (15-phase))
                    if on:
                        ax=x1+(x2-x1)*pos/length
                        ay=y1+(y2-y1)*pos/length
                        bx=x1+(x2-x1)*(pos+step)/length
                        by=y1+(y2-y1)*(pos+step)/length
                        self.draw.line([(round(ax*SCALE),round(ay*SCALE)),
                                        (round(bx*SCALE),round(by*SCALE))],
                                       fill=color,width=max(1,round(width*SCALE)))
                    pos += step
                    travel += step
        if svg:
            dash = ' stroke-dasharray="8 7"' if dashed else ""
            xy=" ".join(f"{x},{y}" for x,y in points)
            self.svg.append(f'<polyline points="{xy}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{dash}/>')

    def arrow(self, points, color=TEAL, dashed=False):
        self.polyline(points,color,2.6,dashed)
        (x0,y0),(x,y)=points[-2:]
        angle=math.atan2(y-y0,x-x0)
        length,half=11,5
        bx,by=x-length*math.cos(angle),y-length*math.sin(angle)
        vertices=[(x,y),(bx-half*math.sin(angle),by+half*math.cos(angle)),
                  (bx+half*math.sin(angle),by-half*math.cos(angle))]
        self.draw.polygon([(round(a*SCALE),round(b*SCALE)) for a,b in vertices],fill=color)
        xy=" ".join(f"{a:.2f},{b:.2f}" for a,b in vertices)
        self.svg.append(f'<polygon points="{xy}" fill="{color}"/>')

    def wrapped(self,text,size,bold,width):
        font=self.font(size,bold)
        out=[]
        for paragraph in text.split("\n"):
            words=paragraph.split()
            if not words:
                out.append("")
                continue
            line=words[0]
            for word in words[1:]:
                candidate=line+" "+word
                if font.getlength(candidate)<=width:
                    line=candidate
                else:
                    out.append(line)
                    line=word
            out.append(line)
        return out

    def text(self,x,y,text,size=24,color=NAVY,bold=False,width=None,align="left",line_height=None):
        lines=self.wrapped(text,size,bold,width) if width else text.split("\n")
        line_height=line_height or round(size*1.36)
        normal_font=self.font(size,bold)
        scaled_font=self.font(size,bold,SCALE)
        ascent=normal_font.getmetrics()[0]
        for index,line in enumerate(lines):
            yy=y+index*line_height
            xx=x
            if align=="center":
                xx=x-normal_font.getlength(line)/2
            elif align=="right":
                xx=x-normal_font.getlength(line)
            baseline=yy+ascent
            self.draw.text((round(xx*SCALE),round(baseline*SCALE)),line,
                           font=scaled_font,fill=color,anchor="ls")
            weight="600" if bold else "400"
            self.svg.append(
                f'<text x="{xx:.2f}" y="{baseline}" fill="{color}" font-family="Segoe UI, DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}">{escape(line)}</text>'
            )
        return y+len(lines)*line_height

    def header(self, subtitle):
        self.rect(65,55,9,52,TEAL,TEAL,4)
        self.text(95,53,self.title,46,bold=True)
        self.text(65,125,subtitle,24,SLATE,width=1470)
        self.polyline([(65,187),(1535,187)],BORDER,1.5)

    def card(self,x,y,w,h,title,body,accent=TEAL,number=None,foot=None,body_size=24,fill=WHITE):
        self.rect(x,y,w,h,fill,BORDER)
        self.rect(x+22,y+22,42,5,accent,accent,2)
        if number is not None:
            self.circle(x+w-29,y+29,17,accent)
            self.text(x+w-29,y+14,str(number),20,WHITE,True,align="center")
        bottom=self.text(x+23,y+46,title,28,NAVY,True,width=w-46)
        self.text(x+23,bottom+16,body,body_size,SLATE,width=w-46,line_height=round(body_size*1.40))
        if foot:
            self.text(x+23,y+h-58,foot,19,accent,bold=True,width=w-46,line_height=25)

    def save(self):
        self.svg.append("</svg>")
        (OUT/f"{self.name}.svg").write_text("\n".join(self.svg)+"\n",encoding="utf-8")
        self.image.save(OUT/f"{self.name}.png",optimize=True)
        print(f"{self.name}: SVG + {self.image.width}x{self.image.height} PNG")

def project_overview():
    d=Diagram("project-overview",1080,"Project overview",
        "Three independent dissertation research tracks: questionnaire analysis, audio and transcript experiments, and an unfinished testimony text track. No cross-modal fusion is implemented.")
    d.header("A notebook-based dissertation project with three parallel research tracks.")
    specs=[
        (65,TEAL,TEAL_TINT,"Questionares/","Questionnaire analysis",
         [("Input","CSV questionnaire datasets"),("Preparation","Cleaning & feature recoding"),("Experiments","Clustering & classifier comparison")],
         "Implemented exploratory analysis"),
        (565,NAVY,NAVY_TINT,"Audio/","Audio & transcript analysis",
         [("Input","Recordings & speaker clips"),("Preparation","Diarization, labels & transcripts"),("Experiments","Word2Vec + BiLSTM text classification")],
         "Manual prerequisites remain"),
        (1065,AMBER,AMBER_TINT,"text/","Testimony text track",
         [("Intended source","APAV victim testimonies"),("Present artifact","clean_data.ipynb: empty cell"),("Current state","No implemented text pipeline")],
         "Unfinished research track"),
    ]
    for x,accent,tint,folder,title,stages,note in specs:
        d.rect(x,235,470,645,WHITE,BORDER)
        d.rect(x+23,258,70,6,accent,accent,3)
        d.text(x+23,283,folder,24,accent,True)
        d.text(x+23,330,title,30,NAVY,True,width=424)
        for index,(label,body) in enumerate(stages):
            yy=430+index*126
            d.rect(x+23,yy,424,102,tint,tint,12)
            d.text(x+40,yy+12,label.upper(),18,accent,True)
            d.text(x+40,yy+40,body,23,NAVY,True,width=390,line_height=29)
            if index<2:
                d.arrow([(x+235,yy+104),(x+235,yy+122)],accent,dashed=accent==AMBER)
        d.text(x+23,832,note,20,accent,True,width=424)
    d.rect(65,932,1470,90,NAVY_TINT,NAVY_TINT,16)
    d.text(95,954,"Parallel tracks; no cross-modal fusion stage is implemented.",28,NAVY,True)
    d.save()

def questionnaire_pipeline():
    d=Diagram("questionnaire-pipeline",1080,"Questionnaire processing",
        "Survey CSVs are cleaned and recoded into alternate nine-column normalized and twenty-six-column unnormalized tables. Separate clustering and exploratory classifier-comparison notebooks export tables and figures. Cluster labels are generated targets, not independently validated diagnoses.")
    d.header("Questionares/ notebooks prepare survey features and compare exploratory analysis methods.")
    d.card(65,235,355,220,"Questionnaire CSVs",
           "Source survey datasets\nDataset-specific schemas",number=1)
    d.card(470,235,415,220,"Clean & recode",
           "Dataset-specific cleaning\nFeature recoding\nPrepare analysis tables",number=2)
    d.arrow([(420,345),(470,345)])
    d.arrow([(885,345),(935,345)])
    d.rect(935,235,600,220,WHITE,BORDER)
    d.rect(958,258,42,5,TEAL,TEAL,2)
    d.circle(1506,264,17,TEAL)
    d.text(1506,249,"3",20,WHITE,True,align="center")
    d.text(958,282,"Two processed table variants",28,NAVY,True,width=552)
    d.rect(958,345,264,85,TEAL_TINT,TEAL_TINT,10)
    d.text(972,354,"clean_data",22,NAVY,True)
    d.text(972,389,"9 columns · normalized",20,SLATE)
    d.rect(1243,345,269,85,NAVY_TINT,NAVY_TINT,10)
    d.text(1257,354,"non_normalized_data",21,NAVY,True)
    d.text(1257,389,"26 columns · unnormalized",19,SLATE)
    d.polyline([(1235,455),(1235,499),(415,499)],TEAL,2.6)
    d.arrow([(415,499),(415,555)])
    d.arrow([(1185,499),(1185,555)])
    d.card(65,555,700,210,"Clustering experiments",
           "K-means · DBSCAN · Hierarchical\nSeparate selected/full-data notebook variants",
           number=4)
    d.card(835,555,700,210,"Classifier comparison",
           "Predict generated Cluster labels\nCompare classification approaches",
           accent=NAVY,number=5)
    d.arrow([(765,660),(835,660)])
    d.polyline([(415,765),(415,811),(1185,811),(1185,765)],TEAL,2.6)
    d.arrow([(800,811),(800,852)])
    d.rect(65,852,1470,125,TEAL_TINT,TEAL_TINT,16)
    d.text(94,872,"Analysis artifacts",28,NAVY,True)
    d.text(94,919,"Processed / cluster tables · metric summaries · comparison CSVs · plots",24,SLATE)
    d.text(65,1015,"Cluster labels do not establish an independently validated diagnosis.",22,SLATE)
    d.save()

def audio_pipeline():
    d=Diagram("audio-pipeline",1300,"Audio and transcript workflow",
        "Original MP3 recordings and manually prepared matching WAVs feed pyannote diarization and RTTM timelines, then consecutive speaker-turn grouping. Manually labeled victim/non-victim clips are transcribed in Portuguese using Whisper or Google, and transcript text is modeled using Word2Vec and a bidirectional LSTM. A separate optional signal-cleaning branch exports cleaned WAVs and mel-spectrogram images.")
    d.header("Speaker turns become manually labeled Portuguese transcripts for text experiments.")
    xs=[65,455,845,1235]
    top=245
    lower=565
    h=245
    d.card(xs[0],top,300,h,"Prepare inputs",
           "Original MP3\nMatching WAV",
           accent=AMBER,number=1,foot="WAV preparation is manual",body_size=23)
    d.card(xs[1],top,300,h,"Diarize speakers",
           "pyannote model 3.1\nEstimate speaker turns",
           number=2,foot="Model access required",body_size=23)
    d.card(xs[2],top,300,h,"Save timeline",
           "RTTM speaker timing\ndata/edited/",
           number=3,foot="Start · duration · speaker",body_size=23)
    d.card(xs[3],top,300,h,"Group turns",
           "Consecutive same-speaker blocks\nExport WAV segments",
           number=4,body_size=23)
    for left,right in zip(xs,xs[1:]):
        d.arrow([(left+300,top+h/2),(right,top+h/2)])
    d.arrow([(1385,top+h),(1385,lower)])
    d.card(xs[3],lower,300,h,"Label clips",
           "vitima / nao_vitima\nOrganize class folders",
           accent=AMBER,number=5,foot="Manual prerequisite",body_size=23)
    d.card(xs[2],lower,300,h,"Transcribe",
           "Whisper: Portuguese\nOR Google: pt-PT",
           number=6,foot="UTF-8 transcript files",body_size=23)
    d.card(xs[1],lower,300,h,"Classify text",
           "Word2Vec (100D)\nBidirectional LSTM",
           accent=NAVY,number=7,foot="Experimental class labels",body_size=23)
    d.card(xs[0],lower,300,h,"Review outputs",
           "Prediction / metric CSVs\nReports & plots",
           accent=NAVY,number=8,foot="No saved trained-model artifact",body_size=23)
    for left,right in zip(reversed(xs[1:]),reversed(xs[:-1])):
        d.arrow([(left,lower+h/2),(right+300,lower+h/2)])
    d.rect(65,894,1470,290,WHITE,AMBER,18,dashed=True)
    d.text(90,914,"Separate optional branch · selected WAV clips",26,AMBER,True)
    d.card(90,974,420,172,"Prepare signal",
           "Mono 16 kHz · peak normalize\nTrim leading / trailing silence",
           accent=AMBER,body_size=22,fill=AMBER_TINT)
    d.card(590,974,420,172,"Clean signal",
           "Noise reduction\n300–3400 Hz bandpass",
           accent=AMBER,body_size=22,fill=AMBER_TINT)
    d.card(1090,974,420,172,"Inspect features",
           "Cleaned WAV audio\n128-bin mel-spectrogram PNGs",
           accent=AMBER,body_size=22,fill=AMBER_TINT)
    d.arrow([(510,1060),(590,1060)],AMBER)
    d.arrow([(1010,1060),(1090,1060)],AMBER)
    d.text(65,1230,"Diarization locates speakers over time; it does not isolate overlapping voices.",22,SLATE)
    d.save()

if __name__=="__main__":
    project_overview()
    questionnaire_pipeline()
    audio_pipeline()
