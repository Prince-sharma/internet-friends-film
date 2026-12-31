"""Everything the website needs that comes from the film: original panels, vector cut-outs, storyboard frames, stems, waveform and the live engine.
   .venv/bin/python tools/build_site.py"""
import sys,os,json,subprocess,shutil,cv2,numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'project/story');import storyboard as B
S='site/';S2=cv2.imread('source/internet_friends_2x.png',0);SR=48000;MOV='project/renders/internet_friends_1080p.mp4'
for d in('panels','frames','art','stems','engine/rig','files'):os.makedirs(S+d,exist_ok=True)
def webp(im,f,q=90):cv2.imwrite(f,im,[cv2.IMWRITE_WEBP_QUALITY,q])
# 1. panels exactly as published
for k in('1.1','3.2','4.1','14.2','18.1','27.5','36.3','13.2'):x,y,w,h=B.RECT[k];webp(S2[y:y+h,x:x+w],f'{S}panels/{k}.webp',92)
# 2. cut-outs as vectors
rig=lambda k:json.load(open(f'project/assets/rig/{k}.json'))
def d_(p):
    s='M%.1f %.1f'%tuple(p[:2])
    for i in range(2,len(p)-5,6):s+='C'+' '.join('%.1f'%v for v in p[i:i+6])
    return s+'Z'
def svg(n,subs,pad=4,flip=False):
    a=np.concatenate([np.array(p).reshape(-1,2) for p in subs]);x0,y0=a.min(0)-pad;w,h=a.max(0)-a.min(0)+2*pad;t=f' transform="translate({2*x0+w:.1f} 0) scale(-1 1)"' if flip else ''
    open(f'{S}art/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}"><path{t} fill-rule="evenodd" d="{"".join(map(d_,subs))}"/></svg>')
def cut(n,k,figs=(),props=(),blocks=(),**o):
    r=rig(k);P=[]
    for i in(range(len(r['figs'])) if figs=='all' else figs):P+=r['figs'][i]['p']
    for i in(range(len(r['props'])) if props=='all' else props):P+=r['props'][i]['p']
    for i in blocks:
        for g in r['blocks'][i]['g']:P+=g['p']
    svg(n,P,**o)
cut('wave','14.2',figs=[0]);cut('tumble','13.2',figs=[0]);cut('talk','15d',figs='all');cut('where','4.1',figs='all');cut('desk','9a',figs='all',blocks=[0]);cut('laptop','37.1',figs='all');cut('crash','40.4',figs=[6],props=[17,18,20,22,23,25,26,27,28,29]);cut('ring-a','5.1',props=[0]);cut('ring-b','5.1',props=[6])
cut('chair-a','46.2',props=[1]);cut('chair-b','46.3',props=[1]);cut('bubble-fly','5.1',figs=[1],props=[6]);cut('pair','16.4',figs='all')
A=json.load(open('project/assets/art.json'));desk=A['sprites']['desk']['p']
desk=A['sprites']['desk'];pass
# the last field, large, for the foot of the page
webp(cv2.imdecode(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss','909.2','-i',MOV,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout,'uint8'),0),S+'art/field.webp',80)
webp(cv2.imdecode(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss','20.2','-i',MOV,'-frames:v','1','-vf','scale=1280:-1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout,'uint8'),0),S+'media/poster.webp',85)
# 3. storyboard: one frame and one record per shot
SH=[]
def frame(s):
    t=s['t0']+(s['t1']-s['t0'])*(.8 if not s['path'] else .75);im=cv2.imdecode(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',MOV,'-frames:v','1','-vf','scale=960:-1:flags=lanczos','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout,'uint8'),0);webp(im,f"{S}frames/{s['id']}.webp",62)
if '--frames' in sys.argv or not os.path.exists(S+'frames/11.09.webp'):
    with ThreadPoolExecutor(5) as ex:list(ex.map(frame,B.FILM))
CAM=dict(push='Slow push in',pull='Pull back',hold='Locked, only breathing',drift='Sideways drift',iso='Far away, the figure small in white',path='Travels along a drawn path')
OUT=dict(cut='Cut on the action',pose='Pose cut, same framing',thru='Zoom through a bubble',iris='A bubble opens on the next scene',ink='Ink floods the frame',white='White screen becomes white paper',travel='Keeps travelling',black='Cut to black',hold='Hold, then end')
for s in B.FILM:SH.append(dict(id=s['id'],c=s['ch'],a=round(s['t0'],2),b=round(s['t1'],2),p=[k for k,_ in s['panels']],d=' '.join(d for _,d in s['panels']),cam=CAM[s['cam']],note=s['note'],act=s['act'],out=OUT[s['out']],snd=s['snd']))
m,_=sf.read('project/audio/film_mix.wav',dtype='float32');n=int(SR);L=[float(np.sqrt((m[i:i+n]**2).mean())) for i in range(0,len(m)-n+1,n)];top=max(L)
json.dump(dict(chapters=[dict(id=c['id'],title=c['title'],idea=c['idea'],turn=c['turn'],a=round(c['t0'],2),b=round(c['t1'],2)) for c in B.CHAP.values()],shots=SH,wave=[round(v/top,3) for v in L]),open(S+'files/film.json','w'),ensure_ascii=False,separators=(',',':'))
# 4. sound: the hero's modem, and 24 seconds of the nine stems
def m4a(x,f,k='96k'):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','aac','-b:a',k,f],input=x.astype('float32').tobytes())
a=int(6.2*SR);x=m[a:int(20.2*SR)].copy();x[-SR:]*=np.linspace(1,0,SR)[:,None];m4a(x,S+'media/go-online.m4a','128k')
a,b=int(815.0*SR),int(839.6*SR);mix=0
for k in('music_piano','music_playful','music_organ','music_strings','music_synth_bass','dialogue_pencil','dialogue_voices','sfx_foley','ambience'):
    y=sf.read(f'project/audio/film_stems/{k}.wav',dtype='float32',start=a,stop=b)[0].copy();y[:480]*=np.linspace(0,1,480)[:,None];y[-SR//2:]*=np.linspace(1,0,SR//2)[:,None];mix=mix+y;m4a(y*.8,f'{S}stems/{k}.m4a');print(k,'%.0f dB'%(20*np.log10(np.sqrt((y**2).mean())+1e-9)),end=' | ')
print('peak',np.abs(mix*.8).max())
# 5. the live engine: chapter one, and one shot with its puppets
for f in('engine','poc','film','specials','director'):shutil.copy(f'project/src/{f}.js',S+'engine/')
C=json.load(open('project/assets/crowd.json'));json.dump({**A,**C},open(S+'engine/art.json','w'),separators=(',',':'))
r2=lambda o:round(o,1) if isinstance(o,float) else [r2(v) for v in o] if isinstance(o,list) else {k:r2(v) for k,v in o.items()} if isinstance(o,dict) else o
json.dump(r2(rig('13.2')),open(S+'engine/rig/13.2.json','w'),separators=(',',':'))
D=json.load(open('project/story/storyboard.json'));sh=[s for s in D['shots'] if s['id']=='4.10'];json.dump(dict(bpm=72,chapters=[c for c in D['chapters'] if c['id']=='4'],shots=sh),open(S+'engine/shot.json','w'),separators=(',',':'))
# 6. files to take away
for f in('docs/shot_list.csv','docs/cue_sheet.csv','docs/production_book.html','project/story/storyboard.json'):shutil.copy(f,S+'files/')
print(subprocess.run(['du','-sh']+[S+d for d in('panels','frames','art','stems','engine','files','media')],capture_output=True,text=True).stdout)
# 7. two transitions, frame by frame
os.makedirs(S+'cuts',exist_ok=True)
def grab(n,t):
    im=cv2.imdecode(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',MOV,'-frames:v','1','-vf','scale=640:-1:flags=lanczos','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout,'uint8'),0);webp(im,f'{S}cuts/{n}.webp',70)
if '--cuts' in sys.argv or not os.path.exists(S+'cuts/a4.webp'):
    for i,t in enumerate((139.0,139.75,140.0,140.35,141.2)):grab(f'a{i}',t)
    for i,t in enumerate((13.2,13.75,14.3,15.4,16.7)):grab(f'b{i}',t)

# 8. the outline of each stem, so the mixer has something to show before any sound loads
o={}
for f in sorted(glob.glob(S+'stems/*.m4a')):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,'float32');k=len(a)//150;p=np.abs(a[:150*k]).reshape(150,k).max(1);o[os.path.basename(f)[:-4]]=[round(float(x/max(.02,p.max())),2) for x in p]
json.dump(o,open(S+'stems/peaks.json','w'),separators=(',',':'))
# 9. the picture a shared link shows
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import tempfile
t=TTFont(S+'assets/internet-friends.woff2');t.flavor=None;tf=tempfile.mktemp('.ttf');t.save(tf)
g=cv2.imdecode(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss','13.2','-i','project/renders/poc_1080p.mp4','-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout,'uint8'),0)
ys,xs=np.where(g<128);g=g[ys.min():ys.max()+1,xs.min():xs.max()+1];h=520;g=cv2.resize(g,(int(g.shape[1]*h/g.shape[0]),h),interpolation=cv2.INTER_AREA);g=np.clip(g.astype(int)+4,0,255).astype('uint8')
im=Image.new('L',(1200,630),255);im.paste(Image.fromarray(g),(1200-g.shape[1]-70,55));d=ImageDraw.Draw(im);d.text((70,170),'INTERNET\nFRIENDS',font=ImageFont.truetype(tf,118),fill=0,spacing=16);d.text((74,452),'An animated short\nmade from a comic',font=ImageFont.truetype(tf,38),fill=0,spacing=10);im.save(S+'media/share.png',optimize=True)
