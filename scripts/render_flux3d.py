import numpy as np, cv2, subprocess
N=24; W,H=1280,720
d=np.fromfile('/tmp/w3/open_fine.bin',np.float32).reshape(-1,N**3+1)
t=d[:,0]; i0=np.searchsorted(t,14700); i1=np.searchsorted(t,17300)
alive_all=(d[:,1:]>=0).sum(1)
z,y,x=np.mgrid[0:N,0:N,0:N]; P=np.stack([x.ravel()-N/2+.5,y.ravel()-N/2+.5,z.ravel()-N/2+.5],1)
lut=cv2.applyColorMap(np.arange(256,dtype=np.uint8)[:,None],cv2.COLORMAP_INFERNO)[:,0,::-1]
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','flux.part.mp4'],stdin=subprocess.PIPE)
font=cv2.FONT_HERSHEY_SIMPLEX
for fi,k in enumerate(range(i0,i1)):
    img=np.full((H,W,3),(16,14,20),np.uint8)
    v=d[k,1:]; th=fi*0.012; c,s=np.cos(th),np.sin(th); ct,st=np.cos(0.45),np.sin(0.45)
    cx,cy=420,380
    for mask,sz,inert in ((v==-2,3,True),(v>=0,7,False)):
        if not mask.any(): continue
        p=P[mask]; x1=c*p[:,0]-s*p[:,2]; z1=s*p[:,0]+c*p[:,2]; y1=ct*p[:,1]-st*z1; z2=st*p[:,1]+ct*z1
        o=np.argsort(-z2); px=(cx+x1[o]*13).astype(int); py=(cy-y1[o]*13).astype(int)
        if inert: cols=np.tile([60,60,72],(len(o),1)).astype(float)
        else:
            q=np.clip(np.log(np.maximum(v[mask][o],0.05)/0.05)/np.log(100),0,1); cols=lut[(60+195*q).astype(int)].astype(float)
        cols=(cols*(0.45+0.55*(1-(z2[o]+20)/40)).clip(0.3,1)[:,None]).astype(np.uint8)
        for i in range(len(o)): cv2.rectangle(img,(px[i]-sz//2,py[i]-sz//2),(px[i]+sz//2,py[i]+sz//2),cols[i].tolist(),-1)
    gx,gy,gw,gh=820,200,420,240
    cv2.rectangle(img,(gx,gy),(gx+gw,gy+gh),(60,58,66),1)
    seg=alive_all[i0:i1]; mx=seg.max()
    pts=np.array([[gx+int(gw*j/(i1-i0)),gy+gh-int(gh*seg[j]/mx)] for j in range(k-i0+1)],np.int32)
    if len(pts)>1: cv2.polylines(img,[pts],False,(255,170,90),2,cv2.LINE_AA)
    cv2.putText(img,'Stable flux in three dimensions',(40,55),font,1.0,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'An open world, 24 x 24 x 24, void relief 0.07, seed 3. The same unit and rules as the flat worlds, six neighbours.',(40,90),font,0.5,(170,170,180),1,cv2.LINE_AA)
    cv2.putText(img,'living places over time',(gx,gy-12),font,0.55,(200,200,210),1,cv2.LINE_AA)
    cv2.putText(img,'living  %d'%alive_all[k],(gx,490),font,0.7,(255,170,90),2,cv2.LINE_AA)
    cv2.putText(img,'The skin of the world always touches the void and never dies.',(gx,535),font,0.5,(190,190,200),1,cv2.LINE_AA)
    cv2.putText(img,'The inside fills, collapses, rests as inert matter (grey),',(gx,560),font,0.5,(190,190,200),1,cv2.LINE_AA)
    cv2.putText(img,'dissolves and fills again: every 1,090 units.',(gx,585),font,0.5,(190,190,200),1,cv2.LINE_AA)
    cv2.putText(img,'Bright: pressure near escape.  t %d'%int(t[k]),(40,690),font,0.55,(170,170,180),1,cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()
