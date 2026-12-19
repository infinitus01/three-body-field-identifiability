"""Data-driven R5 film, no simulator access. Python, NumPy, Pillow, ffmpeg/libx264.
python -B film.py results/movie.json ../ThreeBody_R5.mp4
python -B film.py results/movie.json --preview ../qa
"""
from pathlib import Path
from functools import lru_cache
import os,sys,math,subprocess,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1600,900,24
N=23*FPS
s0,s1,s2,s3,s4,s5=12,150,216,339,372,511
inks=['#65E3CF','#FFBF78']
WHITE='#eff4fc';SLATE='#A7BBCF';mute='#7690a9';line='#29405a';bg='#061122'
PINK='#FF8AAE';BLUE='#86BDFF'
@lru_cache(None)
def font(n,kind='reg'):
    if kind=='mono':
        return ImageFont.truetype(os.getenv('MONO','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'),n)
    bold=kind=='bold';name='CJK_B' if bold else 'CJK'
    p='/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc'
    return ImageFont.truetype(os.getenv(name,p),n,index=3)
def txt(d,x,y,s,n,c=WHITE,k='reg',a='lm'):
    d.text((x,y),s,font=font(n,k),anchor=a,fill=c)
def dot(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def rgb(c):return tuple(bytes.fromhex(c[1:]))
def energy(c):
    y,x=np.mgrid[-51:52,-51:52]
    r=np.hypot(x,y)
    alpha=.17*np.exp(-(r/25)**2)+.53*np.exp(-(r/12)**2)+.95*np.exp(-(r/7.5)**4)
    col=np.asarray(c)+(255-np.asarray(c))*np.exp(-(r/5.4)**2)[:,:,None]
    return Image.fromarray(np.dstack((col,np.minimum(alpha,1)*255)).astype('uint8'))
sprites=[energy(rgb(c)) for c in inks]
cards=[44,812];size=788;top=185;height=545
def stars():
    w=size-2
    y,x=np.mgrid[:height,:w];r=np.hypot((x-w/2)*.8,(y-height/2))
    a=np.exp(-(r/220)**2)
    o=Image.fromarray(np.stack([7+8*a,15+18*a,29+27*a],2).astype('uint8'))
    d=ImageDraw.Draw(o)
    rg=np.random.default_rng(376)
    for dx in np.arange(-385,386,55):
        u=w//2+dx
        d.line((u,0,u,height),fill='#152d41',width=1)
    for dy in np.arange(-240,241,55):
        v=height//2+dy
        d.line((0,v,w,v),fill='#152d41',width=1)
    for rr in (110,220,330):
        d.ellipse([w//2-rr,height//2-rr,w//2+rr,height//2+rr],outline='#25425a')
    for k in range(550):
        x,y=rg.integers(0,w),rg.integers(0,height)
        v=rg.random()**4;rad=int(v>.86)
        d.ellipse([x-rad,y-rad,x+rad,y+rad],fill=(int(29+84*v),int(43+90*v),int(59+103*v)))
    return o
def sample(t,a,newt):
    a=np.asarray(a);arr=a.reshape(len(t),-1)
    return np.column_stack([np.interp(newt,t,q) for q in arr.T]).reshape((len(newt),)+a.shape[1:])
def sides(x):
    return np.sort(np.linalg.norm(x-np.roll(x,1,axis=-2),axis=-1),axis=-1)
MINT,GOLD=inks
def box(d,x,y,X,Y,fill='#0e2137',outline=line,rad=18):
    d.rounded_rectangle((x,y,X,Y),rad,fill=fill,outline=outline)
def fmt(z):
    return '0.000000' if z==0 else (f'{z:.6f}' if z>=1e-5 else f'{z:.2e}')
def dashed(d,v1,v2,c,w=4,period=21):
    a,b=np.array(v1),np.array(v2)
    n=max(1,round(np.linalg.norm(b-a)/period))
    for j in range(n):
        d.line([tuple(a+(b-a)*(j+u)/n) for u in (0.,.5)],fill=c,width=w)
def lineplot(d,pts,color):
    if len(pts)>1:d.line(pts,fill=color,width=4,joint='curve')
    if pts:dot(d,*pts[-1],6,color)
class Movie:
    def __init__(self,m):
        self.tau,self.eps=m['tau'],m['eps']
        assert max(m.get('acceleration_gaps',{'acc':0.}).values())<1e-8
        self.pt,self.ft=np.array(m['past_t']),np.array(m['t'])
        assert self.pt[-1]==self.ft[0]==0 and np.all(np.diff(self.pt)>0) and np.all(np.diff(self.ft)>0)
        self.past=np.array(m['past']); self.flight=np.array([m[k] for k in ('single','strict','local')])
        self.d=sides(self.flight)
        self.pd=sides(self.past)
        assert np.ptp(np.mean(self.pd**2,axis=1))<1e-8
        self.gap=np.array([m['strict_gap'],m['local_gap']])
        assert self.flight.shape==(3,len(self.ft),3,2) and self.past.shape==(len(self.pt),3,2)
        assert np.max(abs(self.flight[:,0]-self.past[-1]))<1.e-8
        assert np.allclose(abs(self.d[1:]-self.d[:1]).max(2),self.gap,atol=1.e-10,rtol=1.e-8)
        assert self.gap[0].max()<1e-8 and self.gap[1].max()>self.gap[0].max()
        self.peak=self.gap[1].max()
        extent=np.maximum(np.abs(self.flight).max((0,1,2)),np.abs(self.past).max((0,1)))
        scale=np.min(np.array([size/2-60,height/2-47])/np.maximum(1.e-9,extent))
        center=np.array([size/2-1,height/2])
        transform=lambda y:y*np.array([scale,-scale])+center
        maxoff=np.abs(self.flight[2]-self.flight[0]).max((0,1))
        allowed=np.min((np.array([size/2-27,height/2-28])-extent*scale)/np.maximum(maxoff*scale,1e-10))
        self.zoom=max([z for z in (1,2,5,10,20,50,100,200,500,1000,2000,5000) if z<=max(1.,allowed)])
        self.zoom=1 if max(maxoff)*scale>=15 else self.zoom
        self.traces=[];self.under=[];self.clock=[];self.dist=[];self.val=[]
        for a in range(4):
            t=np.linspace(self.pt[0],0,s1-s0+1) if a==0 else np.array([0.]) if a==1 else np.linspace(0,self.ft[-1],(s3-s2 if a==2 else s5-s4)+1)
            self.clock.append(t)
            before=(a<2);j=max(a-1,1)
            A=sample(self.pt,self.past,t) if before else sample(self.ft,self.flight[0],t)
            B=sample(self.ft,self.flight[j],t)
            self.traces.append(transform(A))
            self.under.append(transform(A+(B-A)*(self.zoom if a==3 else 1)))
            self.dist.append(sample(self.pt,self.pd,t) if before else np.array([sample(self.ft,self.d[q],t) for q in (0,j)]))
            self.val.append(np.interp(t,self.ft,self.gap[j-1]))
        print(json.dumps(dict(tau=self.tau,eps=self.eps,first=self.pt[0],last=self.ft[-1],max_strict=float(self.gap[0].max()),
                  max_local=float(self.peak),final_local=float(self.gap[1,-1]),min_d=float(self.d.min()),zoom=self.zoom)),flush=True)
        self.back=[self.base(a) for a in range(4)]
    def base(self,a):
        out=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(out)
        c=(MINT,MINT,BLUE,GOLD)[a]
        txt(d,46,31,'THREE BODY   /   R5      +      0%d   /   04'%(a+1),17,c,'mono')
        title=('只移動三顆星，能看見場有幾層嗎？','三個世界，在同一刻放手。','原規則下，單場與三層始終重合。','改變輸入規則，三層才露出差異。')[a]
        txt(d,43,82,title,35,WHITE,'bold')
        for j,lab in enumerate(('共同歷史','對齊星體','原規則','改規則')):
            x=929+j*158
            box(d,x,15,x+151,53,'#253d56' if a==j else '#0b1c30',c if a==j else None,9)
            txt(d,x+75,34,lab,18,c if a==j else mute,'bold' if a==j else 'reg','mm')
        txt(d,1115,84,'模擬時間',19,SLATE)
        box(d,44,123,44+size,827)
        txt(d,70,154,'同一段星體運動' if a==0 else '放手瞬間' if a==1 else '軌道疊圖',22,WHITE,'bold')
        if a>=2:
            d.line((457,154,499,154),fill=MINT,width=3)
            txt(d,508,154,'單場',18,MINT)
            dashed(d,(597,154),(646,154),c,3,12)
            txt(d,652,154,'同步三層' if a==2 else '改規則三層',18,c)
        else:
            txt(d,806,154,'程式選定每拍 %.6f'%self.tau if a==0 else '觀測起點',18,MINT,'reg','rm')
        out.paste(stars(),(45,top))
        footer=['三邊平方的平均值固定，只調整各邊比例。','三個世界的星體狀態對齊，場的內部狀態仍可能不同。','單場的光點始終位於同步三層的圓環中央。','兩條軌跡從同一個位置出發。'][a]
        if a==3 and self.zoom>1:footer='圖中位置差放大 %d 倍，讀數保留原值。'%self.zoom
        txt(d,68,761 if a==3 else 776,footer,21,c,'bold')
        if a==3:
            txt(d,68,799,'平方長度佔比取該邊長度的平方除以三邊平方的平均值。',17,SLATE)
        box(d,854,123,1556,463)
        if a<2:
            if a==0:
                txt(d,881,158,'比較三種場的輸入',22,WHITE,'bold')
                for j,(name,detail,tint) in enumerate([('單場','接收整個三角形的共同訊號',MINT),('同步三層','每層都接收相同的共同訊號',BLUE),('改規則三層','各層多讀取對邊平方長度佔比的變化率',GOLD)]):
                    y=228+86*j
                    d.line((882,y-43,1527,y-43),fill=line)
                    dot(d,891,y,6,tint);txt(d,910,y,name,20,tint,'bold');txt(d,1066,y,detail,18,WHITE)
            else:
                txt(d,882,158,'星體的四項條件',22,WHITE,'bold')
                txt(d,1527,158,'加速度差小於 0.00000001',17,SLATE,'reg','rm')
                for j,(sym,name) in enumerate(zip('xvma',('位置','速度','質量','加速度'))):
                    x=883+(j%2)*332;y=199+(j//2)*121
                    box(d,x,y,x+313,y+102,'#142c43','#324a64',12)
                    txt(d,x+31,y+50,sym,32,MINT,'mono');txt(d,x+78,y+50,name,21,WHITE,'bold');txt(d,x+291,y+50,'相同' if j!=3 else '容差內一致',19,MINT,'bold','rm')
            box(d,854,482,1556,827)
            txt(d,883,521,'魔法陣讀到的距離',22,WHITE,'bold')
            txt(d,1523,521,'每一刻依長短排序',17,SLATE,'reg','rm')
            for j,name in enumerate(['短邊','中邊','長邊']):
                y=593+82*j
                txt(d,884,y,name,19,SLATE)
                box(d,963,y-4,1327,y+4,'#263f57',None,4)
        else:
            txt(d,882,158,'三條邊的讀數',22,WHITE,'bold')
            txt(d,1523,158,'由短到長',17,SLATE,'reg','rm')
            for x,s,tint in zip([1145,1331,1527],['單場','同步三層' if a==2 else '改規則三層','絕對差'],[MINT,c,SLATE]):
                txt(d,x,215,s,18,tint,'bold','rm')
            for j,name in enumerate(['短邊','中邊','長邊']):
                y=272+j*67
                d.line((882,y-35,1527,y-35),fill=line)
                txt(d,883,y,name,19,SLATE)
            box(d,854,482,1556,707)
            txt(d,881,520,'最大邊長差',21,WHITE,'bold')
            for frac in [0,.5,1]:
                y=653-99*frac
                d.line((996,y,1503,y),fill=line)
                txt(d,978,y,'0' if frac==0 else f'{self.peak*frac:.3g}',17,SLATE,'mono','rm')
            for frac in [0,.5,1]:txt(d,996+507*frac,677,f'{self.ft[-1]*frac:.3g}',17,SLATE,'mono','mm')
            txt(d,1080,678,'放手後時間',15,SLATE,'reg','mm')
            box(d,854,724,1556,827,'#122842' if a==2 else '#302a28',line if a==2 else '#654b37')
            txt(d,882,755,'原規則   /   三層接收完全相同的訊號。' if a==2 else '改規則   /   各層還會感受對邊平方長度佔比的變化率。',21,c,'bold')
            txt(d,882,798,'只看距離，無法判定場有幾層。' if a==2 else '能辨別這兩種規則，仍無法直接數出層數。',18,WHITE)
        d.line((44,849,1556,849),fill='#274158',width=3)
        txt(d,44,876,'星體位置只供觀眾核對，魔法陣只能讀取排序後的距離。',18,SLATE)
        txt(d,1555,876,('三體數值實驗    /    無量綱單位' if a<2 else '原規則與改規則的差值圖使用同一尺度'),18,SLATE,'reg','rm')
        return out
    def frame(self,i):
        a=0 if i<s1 else (1 if i<s2 else 2 if i<s4 else 3)
        k=max(0,i-s0) if a==0 else 0 if a==1 else min(i-s2,s3-s2) if a==2 else min(i-s4,s5-s4)
        image=self.back[a].copy();d=ImageDraw.Draw(image);t=self.clock[a][k]
        c=(MINT,MINT,BLUE,GOLD)[a]
        txt(d,1550,85,'t = %+7.3f'%t,28,WHITE,'mono','rm')
        pix=self.traces[a]
        tmp=Image.new('RGBA',((size-2)*2,height*2));p=ImageDraw.Draw(tmp)
        for j in range(3):
            for b in range(max(0,k-67),k):
                u=math.exp((b-k)/27.)
                p.line([tuple(2*pix[q,j]) for q in (b,b+1)],fill=(*rgb(MINT),int(220*u)),width=int(3+4*u))
        pts=[tuple(2*q) for q in pix[k]]
        p.polygon(pts,fill=(*rgb(MINT),26))
        p.line(pts+[pts[0]],fill=(*rgb(MINT),221),width=5,joint='curve')
        if a>=2:
            q=self.under[a][k]*2
            for u,v in zip(q,np.roll(q,-1,axis=0)):
                dashed(p,u,v,(*rgb(c),250),6,35)
                p.ellipse((*tuple(u-28),*tuple(u+28)),outline=(*rgb(c),255),width=4)
        layer=tmp.resize((size-2,height),Image.Resampling.LANCZOS)
        image.paste(layer,(45,top),layer)
        for xx,yy in pix[k]:
            z=sprites[0];image.paste(z,(45+round(xx)-51,top+round(yy)-51),z)
        if a==0:
            beat=min(4,int(4*(1-t/self.pt[0]))+1)
            txt(d,645,776,'第 %d / 4 拍'%beat,20,WHITE,'bold')
        if a<2:
            for j,val in enumerate(self.dist[a][k]):
                y=593+82*j
                box(d,963,y-4,963+364*val/self.pd.max(),y+4,MINT,None,4)
                txt(d,1522,y,f'{val:.6f}',24,MINT,'mono','rm')
        else:
            for j,(ref,target) in enumerate(self.dist[a][:,k].T):
                y=272+j*67
                for x,z,col in ((1145,ref,MINT),(1331,target,c),(1527,abs(ref-target),WHITE)):
                    txt(d,x,y,fmt(z),21,col,'mono','rm')
            v=self.val[a][k]
            txt(d,1522,520,fmt(v),24,c,'mono','rm')
            coords=[(996+507*t0/self.ft[-1],653-99*g/self.peak) for t0,g in zip(self.ft,self.gap[a-2]) if t0<t]
            coords.append((996+507*t/self.ft[-1],653-99*v/self.peak))
            lineplot(d,coords,c)
        d.line((44,849,44+1512*i/(N-1),849),fill=c,width=3)
        return image
def main():
    movie=Movie(json.loads(Path(sys.argv[1]).read_bytes()))
    if len(sys.argv)==2:return
    if sys.argv[2]=='--preview':
        for i in (49,175,320,545):
            movie.frame(i).resize((960,540),Image.Resampling.LANCZOS).save(Path(sys.argv[3])/f'check{i}.png')
        return
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x900','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-threads','4','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(N):p.stdin.write(movie.frame(i).tobytes())
    p.stdin.close()
    assert p.wait()==0
if __name__=='__main__':main()
