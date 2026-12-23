import numpy as np, cv2, subprocess, colorsys
from scipy import ndimage
N=64; L=32; STEP=5; SC=9
d=np.fromfile('w.bin',np.float32).reshape(-1,N*N+1)
W,H=1280,720
rng=np.random.default_rng(1)
pal={}
def col(f):
    if f not in pal:
        h=rng.random(); r,g,b=colorsys.hsv_to_rgb(h,0.65,0.95); pal[f]=(int(r*255),int(g*255),int(b*255))
    return pal[f]
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','20','-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','tree.part.mp4'],stdin=subprocess.PIPE)
state=[dict(lab=None,found=None) for _ in (0,1)]
nid=[0]; founders=0; splits=0; joins=0; hist=[]
font=cv2.FONT_HERSHEY_SIMPLEX
last=None
for k in range(0,len(d),STEP):
    v=d[k,1:].reshape(N,N)
    img=np.full((H,W,3),(18,16,22),np.uint8)
    lines=set()
    for layer in (0,1):
        sub=v[:,layer*L:(layer+1)*L]
        lab,n=ndimage.label(sub>=0)
        found=np.zeros(n+1,np.int64)
        st=state[layer]
        if st['lab'] is None:
            for i in range(1,n+1): found[i]=nid[0]; nid[0]+=1
            founders+=n
        else:
            pl=st['lab']; both=(lab>0)&(pl>0)
            pair=pl[both].astype(np.int64)*(n+1)+lab[both]
            u,c=np.unique(pair,return_counts=True); pa,ch=u//(n+1),u%(n+1)
            splits+=int((np.bincount(pa,minlength=pl.max()+1)>=2).sum()); joins+=int((np.bincount(ch,minlength=n+1)>=2).sum())
            best={}
            for p_,c_,cnt in zip(pa,ch,c):
                if c_ not in best or cnt>best[c_][1]: best[c_]=(p_,cnt)
            for i in range(1,n+1):
                if i in best: found[i]=st['found'][best[i][0]]
                else: found[i]=nid[0]; nid[0]+=1; founders+=1
        st['lab'],st['found']=lab,found
        rgb=np.zeros((N,L,3),np.uint8)
        for i in range(1,n+1):
            rgb[lab==i]=col((layer,found[i])); lines.add((layer,found[i]))
        big=cv2.resize(rgb,(L*SC,N*SC),interpolation=cv2.INTER_NEAREST)
        x0=60+layer*(L*SC+20); img[60:60+N*SC,x0:x0+L*SC]=big
    hist.append((len(lines),joins,splits))
    gx,gy,gw,gh=760,140,470,300
    cv2.rectangle(img,(gx,gy),(gx+gw,gy+gh),(60,58,66),1)
    mx=max(1,max(h[0] for h in hist)); mj=max(1,max(h[1] for h in hist))
    tot=len(range(0,len(d),STEP))
    for idx,colr,scale in ((0,(120,200,255),mx),(1,(255,170,90),mj),(2,(120,255,140),mj)):
        pts=np.array([[gx+int(gw*i/tot),gy+gh-int(gh*h[idx]/scale)] for i,h in enumerate(hist)],np.int32)
        if len(pts)>1: cv2.polylines(img,[pts],False,colr,2,cv2.LINE_AA)
    cv2.putText(img,'A tree that grows from its roots',(760,70),font,0.9,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'Each colour is one founding piece and every shape on its line.',(760,105),font,0.5,(180,180,190),1,cv2.LINE_AA)
    cv2.putText(img,'lines alive  %d'%len(lines),(760,480),font,0.65,(120,200,255),2,cv2.LINE_AA)
    cv2.putText(img,'joins so far  %d'%joins,(760,515),font,0.65,(255,170,90),2,cv2.LINE_AA)
    cv2.putText(img,'splits so far  %d'%splits,(760,550),font,0.65,(120,255,140),2,cv2.LINE_AA)
    cv2.putText(img,'founders so far  %d'%founders,(760,585),font,0.65,(200,200,210),1,cv2.LINE_AA)
    cv2.putText(img,'t %4d'%int(d[k,0]),(1130,620),font,0.8,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'Two coupled layers, 64 x 64, seed 7. When lines join, one colour takes over the joined shape.',(60,680),font,0.5,(150,150,160),1,cv2.LINE_AA)
    last=img; ff.stdin.write(img.tobytes())
for _ in range(40): ff.stdin.write(last.tobytes())
ff.stdin.close(); ff.wait()
print('founders',founders,'joins',joins,'splits',splits)
