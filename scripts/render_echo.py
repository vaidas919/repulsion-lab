import numpy as np, cv2, subprocess
o='/mnt/user-data/outputs/repulsion-lab/results/p19'
feed=np.fromfile(o+'/feed.f32',np.float32); fb=feed[:6000].reshape(-1,10).sum(1)
br=np.load(o+'/births_real_3.npy'); bs=np.load(o+'/births_shuffled_3.npy')
sh=np.fromfile(o+'/feed_shuffled.f32',np.float32)[:6000].reshape(-1,10).sum(1)
W,H=1280,720; font=cv2.FONT_HERSHEY_SIMPLEX
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','e.part.mp4'],stdin=subprocess.PIPE)
rows=[('echo of the unstable worlds (real timing)',fb,(255,170,90)),('our world\'s births, fed the real echo',br,(120,200,255)),
      ('the same echo, shuffled in time',sh,(200,140,90)),('our world\'s births, fed the shuffled echo',bs,(120,160,200))]
n=len(fb); x0,x1=60,1220
for f in range(0,n,2):
    img=np.full((H,W,3),(16,14,20),np.uint8)
    cv2.putText(img,'An echo that keeps its rhythm',(40,55),font,1.0,(235,235,240),2,cv2.LINE_AA)
    cv2.putText(img,'Our world has no sparks of its own. Its only sparks are the deaths of other, unstable worlds. Every 10 units of time.',(40,88),font,0.48,(170,170,180),1,cv2.LINE_AA)
    for j,(lab,s,col) in enumerate(rows):
        y0=130+j*140; h=100; m=max(1e-9,s.max())
        cv2.line(img,(x0,y0+h),(x1,y0+h),(55,52,60),1)
        for i in range(f+1):
            xx=x0+int((x1-x0)*i/n); cv2.line(img,(xx,y0+h),(xx,y0+h-int(h*s[i]/m)),col,1)
        cv2.putText(img,lab,(x0,y0-6),font,0.52,(210,210,220),1,cv2.LINE_AA)
    cv2.putText(img,'t %d'%(f*10),(1150,55),font,0.7,(235,235,240),2,cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
for _ in range(45): ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()
