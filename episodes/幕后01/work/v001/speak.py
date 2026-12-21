from pathlib import Path
import subprocess as sp
w=Path(__file__).resolve().parent
for n,l in enumerate((w/'dialogue.tsv').read_text().splitlines()):
 a,b,c,e=l.split('|')
 if float(a) in (3,4.55,11.96,15.9,60,61.76,63.13,69):continue
 c=c.replace('AI',' A I ').replace('「','').replace('」','').replace('……','，')
 sp.run(['say','-v','Tingting','-r','213','-o',str(w/f't{n}.aiff'),c],check=True)
