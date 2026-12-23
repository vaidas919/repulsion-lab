import numpy as np, cv2, subprocess, wave
z=np.load('reality.npz'); X,E,esc=z['X'],z['E'],z['esc']; names=list(z['names'])
g=np.load('/mnt/user-data/outputs/repulsion-lab/results/p15/grid.npz'); beat=g['beat'].reshape(-1,g['beat'].shape[2])
feed=np.fromfile('/mnt/user-data/outputs/repulsion-lab/results/p19/feed.f32',np.float32)[:2000]
pulse=np.convolve(feed,np.ones(30)/30,'same'); pulse=pulse/pulse.max()
E=E-np.median(E,0); E/=np.quantile(np.abs(E),0.97,0)+1e-12
W,H=1280,720; FPS=24; NF=600; font=cv2.FONT_HERSHEY_SIMPLEX
strength=X[:,names.index('beat strength')]; q=(strength-strength.min())/(np.ptp(strength)+1e-12)
hsv=np.zeros((256,1,3),np.uint8); hsv[:,0,0]=np.linspace(120,0,256); hsv[:,0,1]=210; hsv[:,0,2]=255
lut=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB)[:,0]; base=lut[(q*255).astype(int)].astype(float)
size=2+6*(X[:,0]-X[:,0].min())/np.ptp(X[:,0]); bounded=esc<0
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','v.part.mp4'],stdin=subprocess.PIPE)
tt=np.linspace(0,1999,NF); live=np.zeros((NF,len(beat)))
for fi,tu in enumerate(tt):
    rec=min(int(tu/10),beat.shape[1]-1); live[fi]=beat[:,rec]; p=pulse[int(tu)]
    img=np.full((H,W,3),(14,12,18),np.uint8); th=fi*2*np.pi/NF; c,s=np.cos(th),np.sin(th); ct,st=np.cos(0.35),np.sin(0.35)
    x1=c*E[:,0]-s*E[:,2]; z1=s*E[:,0]+c*E[:,2]; y1=ct*E[:,1]-st*z1; z2=st*E[:,1]+ct*z1; o=np.argsort(-z2)
    for i in o:
        b=min(1,0.15+2.2*live[fi,i])*(0.75+0.25*p); col=(base[i]*b).astype(int).tolist()
        px,py,r=int(640+x1[i]*250),int(380-y1[i]*250),int(size[i]*(1+0.35*p))
        if bounded[i]: cv2.circle(img,(px,py),r,col,-1,cv2.LINE_AA)
        else: cv2.rectangle(img,(px-r,py-r),(px+r,py+r),col,-1)
    cv2.putText(img,'1,024 worlds, each one point of 8 numbers, seen in 3',(40,55),font,0.95,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'Place: likeness across the 8. Colour: beat strength. Circle: stays bounded. Square: collapses. Size: how much lives. Brightness: life now.',(40,88),font,0.45,(170,170,180),1,cv2.LINE_AA)
    cv2.putText(img,'Sound: each world\'s restlessness as pitch, louder when alive. Pulse: the cadence of the unstable worlds.',(40,112),font,0.45,(170,170,180),1,cv2.LINE_AA)
    cv2.putText(img,'t %d'%int(tu),(1150,690),font,0.7,(235,235,240),2,cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()
RATE=44100; n=int(NF/FPS*RATE); ts=np.arange(n)/RATE
rest=X[:,names.index('restlessness')]; pitch=110*2**(2*(rest-rest.min())/np.ptp(rest))   # 110 to 440 Hz, two octaves
bins=np.linspace(110,440,33); idx=np.clip(np.digitize(pitch,bins)-1,0,31); hz=(bins[:-1]+bins[1:])/2
fpos=np.arange(n)/RATE*FPS; sig=np.zeros(n)
for b in range(32):
    m=idx==b
    if not m.any(): continue
    amp=np.interp(fpos,np.arange(NF),live[:,m].sum(1))
    sig+=amp*np.sin(2*np.pi*hz[b]*ts)
env=0.7+0.3*np.interp(fpos,np.arange(NF),pulse[tt.astype(int)]); sig*=env
sig*=0.9/np.abs(sig).max()
with wave.open('a.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((sig*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','v.part.mp4','-i','a.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','r.part.mp4'],check=True)
