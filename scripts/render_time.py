import numpy as np, cv2, subprocess, warnings
warnings.filterwarnings('ignore')
from sklearn.manifold import SpectralEmbedding
from sklearn.neighbors import NearestNeighbors
S,Dm=4,8; NP=S**Dm; W,H=1280,720
lay=[]
for g in ('0.1','0.5','1.5'):
    d=np.fromfile('w_%s.bin'%g,np.float32).reshape(-1,NP+1); V=d[:,1:].T; keep=(V>=0).mean(1)>=0.2
    X=np.where(V>=0,V,0)[keep].astype(float); X=(X-X.mean(1,keepdims=True))/(X.std(1,keepdims=True)+1e-12)
    A=NearestNeighbors(n_neighbors=15,metric='correlation').fit(X).kneighbors_graph(X,mode='distance'); A.data=np.maximum(0,1-A.data); A=0.5*(A+A.T)
    E=SpectralEmbedding(n_components=3,affinity='precomputed',random_state=0).fit_transform(A)
    E=E-np.median(E,0); E/=np.quantile(np.abs(E),0.95,0)+1e-12
    birth=np.argmax(V[keep]>=0,axis=1); lay.append((g,E,birth/birth.max(),keep.sum()))
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','t.part.mp4'],stdin=subprocess.PIPE)
font=cv2.FONT_HERSHEY_SIMPLEX
hsv=np.zeros((256,1,3),np.uint8); hsv[:,0,0]=np.linspace(130,0,256); hsv[:,0,1]=200; hsv[:,0,2]=255
lut=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB)[:,0]
for fi in range(240):
    img=np.full((H,W,3),(16,14,20),np.uint8); th=fi*2*np.pi/240
    c,s=np.cos(th),np.sin(th); ct,st=np.cos(0.4),np.sin(0.4)
    for j,(g,E,b,n) in enumerate(lay):
        cx=W*(j+0.5)/3
        x1=c*E[:,0]-s*E[:,2]; z1=s*E[:,0]+c*E[:,2]; y1=ct*E[:,1]-st*z1; z2=st*E[:,1]+ct*z1
        o=np.argsort(-z2); px=np.clip(cx+x1[o]*95,0,W-1).astype(int); py=np.clip(380-y1[o]*95,0,H-1).astype(int)
        cols=lut[(b[o]*255).astype(int)]
        for i in range(len(o)): cv2.circle(img,(px[i],py[i]),2,cols[i].tolist(),-1,cv2.LINE_AA)
        cv2.putText(img,'fluctuation %s'%g,(int(cx)-90,640),font,0.7,(225,225,232),2,cv2.LINE_AA)
        cv2.putText(img,'%d places'%n,(int(cx)-50,670),font,0.5,(170,170,180),1,cv2.LINE_AA)
    cv2.putText(img,'Time from fluctuation',(40,55),font,1.0,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'The 8D world laid out by who beats with whom. Colour: when each place came alive, blue first, red last. With none, no world forms.',(40,90),font,0.47,(170,170,180),1,cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()
