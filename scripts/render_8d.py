import numpy as np, cv2, subprocess
S,Dm=4,8; NP=S**Dm; W,H=1280,720
d=np.fromfile('/tmp/c8/w8.bin',np.float32).reshape(-1,NP+1); t=d[:,0]
idx=np.arange(NP); co=np.stack([(idx//S**a)%S for a in range(Dm)],1)   # coordinate per axis
X=co[:,0]+4*co[:,1]+16*co[:,2]; Y=co[:,3]+4*co[:,4]+16*co[:,5]; Z=co[:,6]+4*co[:,7]
F=np.stack([X-31.5,Z*4-30,Y-31.5],1)   # folded, stretched in depth so the 16 layers read
lut=cv2.applyColorMap(np.arange(256,dtype=np.uint8)[:,None],cv2.COLORMAP_INFERNO)[:,0,::-1]
a8=(d[:,1:]>=0).sum(1)
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','e8.part.mp4'],stdin=subprocess.PIPE)
font=cv2.FONT_HERSHEY_SIMPLEX
def rot(p,th,tilt=0.45):
    c,s=np.cos(th),np.sin(th); ct,st=np.cos(tilt),np.sin(tilt)
    x1=c*p[:,0]-s*p[:,2]; z1=s*p[:,0]+c*p[:,2]; y1=ct*p[:,1]-st*z1; z2=st*p[:,1]+ct*z1; return x1,y1,z2
gx,gy,gz=np.mgrid[0:4,0:4,0:4]; G=np.stack([gx.ravel()-1.5,gy.ravel()-1.5,gz.ravel()-1.5],1)
for fi,k in enumerate(range(0,len(d),2)):
    img=np.full((H,W,3),(16,14,20),np.uint8); v=d[k,1:]; al=v>=0; th=fi*0.015
    if al.any():
        x1,y1,z2=rot(F[al],th); o=np.argsort(-z2)
        q=np.clip(np.log(np.maximum(v[al][o],0.05)/0.05)/np.log(100),0,1); cols=lut[(70+185*q).astype(int)]
        px=(330+x1[o]*4.2).astype(int); py=(390-y1[o]*4.2).astype(int)
        for i in range(len(o)): cv2.rectangle(img,(px[i]-1,py[i]-1),(px[i]+2,py[i]+2),cols[i].tolist(),-1)
    share=al.reshape([S]*Dm).mean(axis=(0,1,2,3,4)).reshape(-1)   # 4x4x4, by the three remaining axes
    x1,y1,z2=rot(G,th); o=np.argsort(-z2)
    for i in o:
        sh=share[i]; c=int(40+215*min(1,sh*8))
        if sh>0:
            px,py=int(960+x1[i]*55),int(390-y1[i]*55); cv2.rectangle(img,(px-14,py-14),(px+14,py+14),(c,int(c*0.75),int(c*0.35)),-1)
    cv2.putText(img,'Eight dimensions, seen in three',(40,55),font,1.0,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'One world, 4 places along each of 8 axes (65,536 places), the same unit and rules, 16 neighbours. Open, relief 0.07, seed 3.',(40,90),font,0.48,(170,170,180),1,cv2.LINE_AA)
    cv2.putText(img,'all of it, folded into 3 (axes paired)',(150,650),font,0.55,(200,200,210),1,cv2.LINE_AA)
    cv2.putText(img,'projected onto 3 axes: each cell holds 1,024',(760,650),font,0.55,(200,200,210),1,cv2.LINE_AA)
    cv2.putText(img,'places behind it; brighter = more of them alive',(760,675),font,0.55,(200,200,210),1,cv2.LINE_AA)
    cv2.putText(img,'t %d   living %d of 65,536'%(int(t[k]),a8[k]),(860,55),font,0.6,(235,235,240),1,cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()
