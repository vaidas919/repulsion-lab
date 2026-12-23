import numpy as np, cv2, subprocess
S,Dm=4,8; NP=S**Dm; W,H=1280,720
d=np.fromfile('/tmp/c8/w8.bin',np.float32).reshape(-1,NP+1); t=d[:,0]
keep=np.load('keep.npy'); V=d[:,1:][:,keep]
E=np.load('emb.npy'); C=np.load('emb_ctrl.npy')
def norm(M):
    M=M-np.median(M,0); s=np.quantile(np.abs(M),0.95,0); return M/(s+1e-12)
E,C=norm(E),norm(C)
lut=cv2.applyColorMap(np.arange(256,dtype=np.uint8)[:,None],cv2.COLORMAP_INFERNO)[:,0,::-1]
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','emb.part.mp4'],stdin=subprocess.PIPE)
font=cv2.FONT_HERSHEY_SIMPLEX
for fi,k in enumerate(range(100,len(d),2)):
    img=np.full((H,W,3),(16,14,20),np.uint8); v=V[k]; th=fi*0.015
    c,s=np.cos(th),np.sin(th); ct,st=np.cos(0.4),np.sin(0.4)
    for M,cx in ((E,330),(C,960)):
        x1=c*M[:,0]-s*M[:,2]; z1=s*M[:,0]+c*M[:,2]; y1=ct*M[:,1]-st*z1; z2=st*M[:,1]+ct*z1
        o=np.argsort(-z2); al=v[o]>=0
        q=np.where(al,np.clip(np.log(np.maximum(v[o],0.05)/0.05)/np.log(100),0,1),0)
        cols=np.where(al[:,None],lut[(70+185*q).astype(int)],np.array([[45,45,55]]))
        px=np.clip(cx+x1[o]*120,0,W-1).astype(int); py=np.clip(380-y1[o]*120,0,H-1).astype(int)
        for i in range(len(o)): cv2.circle(img,(px[i],py[i]),3,cols[i].tolist(),-1,cv2.LINE_AA)
    cv2.putText(img,"Placed by the world, not by our axes",(40,55),font,1.0,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'The 8D world\'s living places (3,221), each put near the places it beats with. Lit: alive, by pressure. Grey: not alive now.',(40,90),font,0.47,(170,170,180),1,cv2.LINE_AA)
    cv2.putText(img,'the world\'s own layout',(220,670),font,0.6,(210,210,220),1,cv2.LINE_AA)
    cv2.putText(img,'control: same places, beats shuffled in time',(780,670),font,0.6,(210,210,220),1,cv2.LINE_AA)
    cv2.putText(img,'t %d'%int(t[k]),(1150,55),font,0.7,(235,235,240),2,cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()
