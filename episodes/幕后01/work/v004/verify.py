from pathlib import Path
import subprocess as sp,numpy as np,os
os.chdir(Path(__file__).resolve().parents[2])
w=Path('work/v004')
ff='../EP001/work/pilot01/ffmpeg'
out='exports/幕后01-薅羊毛-手机框版-v004.mp4'
old='exports/幕后01-薅羊毛-审阅版-v001.mp4'
# Compare the silver rim and home indicator to a rendered reference across all 2700 frames.
p=sp.Popen([ff,'-loglevel','error','-i',out,'-vf','crop=560:960:80:120,format=gray','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
expected=np.zeros(2700,dtype=bool)
for row in (w/'引用镜头.tsv').read_text().splitlines()[1:]:
 j,x,y,kind,path=row.split('\t')
 expected[int(x):int(y)]=kind=='手机引用'
err=[]
for i in range(2700):
 frame=np.frombuffer(p.stdout.read(560*960),np.uint8).reshape(960,560)
 area=np.hstack([frame[930:934,217:341].ravel(),frame[120:850,25:28].ravel(),frame[120:850,532:535].ravel()]).astype(float)
 if i==0:ref=area
 err.append(abs(area-ref).mean())
assert not p.stdout.read() and p.wait()==0
a=np.array(err)
print('rim difference',a[expected].max(),a[~expected].min(), 'frame mismatches',np.nonzero(expected!=(a<20))[0][:30])
assert np.all((a<20)==expected)
def hashfile(m):
 return sp.check_output([ff,'-v','error','-i',m,'-map','0:a:0','-c','copy','-f','hash','-']).strip()
assert hashfile(out)==hashfile(old)
print('ok',len(a),sum(expected),hashfile(out))

mask=np.frombuffer(sp.check_output([ff,'-v','error','-i',w/'device.png','-vf','alphaextract','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(1280,720)
assert (mask[600]<128).sum()==486 and (mask[:,265]<128).sum()==928
print('486x928 display verified, central source picture 486x864')
