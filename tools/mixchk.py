import numpy as np;from scipy.io import wavfile;import subprocess
S='stems/';r=lambda n:wavfile.read(S+n+'.wav')[1].T/32768
M=dict(night=dict(padA=.9,arpA=.7,pianoA=.9,bassA=.8,drums1=.8),island=dict(padB=.8,arpB=.8,bassB=.8,drums2=.8,pianoA=0),home=dict(padB=.7,arpB=.6,bassB=.8,drums2=.8,drums3=.7,leadB=.95,choirB=.75),tun=dict(tunnel=1.0))
NM='C C# D D# E F F# G G# A A# B'.split()
for k,m in M.items():
    x=sum(g*r(n) for n,g in m.items() if g); wavfile.write(f'stems/mix_{k}.wav',44100,(np.clip(x*1.2,-1,1).T*32767).astype(np.int16)); mo=x.mean(0)[int(.35*44100):]; F=np.abs(np.fft.rfft(mo))**2; f=np.fft.rfftfreq(len(mo),1/44100); b=[(20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]; e=[10*np.log10(F[(f>=a)&(f<c)].sum()) for a,c in b]; print(k,'peak %.2f'%np.abs(x*1.2).max(),'corr %.2f'%np.corrcoef(*x)[0,1],'bands',[round(v-max(e)) for v in e])
    if k!='tun':
        bl=int(44100*60/88*4)
        for i in range(8):
            y=mo[i*bl:(i+1)*bl]*np.hanning(bl); Y=np.abs(np.fft.rfft(y))**2; ff=np.fft.rfftfreq(bl,1/44100); c=np.zeros(12); o=(ff>120)&(ff<1400); np.add.at(c,np.round(12*np.log2(ff[o]/440)+69).astype(int)%12,Y[o]); q=np.argsort(-c)[:6]; print('  bar',i+1,' '.join(f'{NM[j]}:{c[j]/c.max():.2f}' for j in q))
# seam test: jump at loop boundary vs typical
for n in ['padA','leadB','roar','wind','drums2']:
    x=r(n)[0];p=int(.35*44100);L=len(x)-3*p;print('seam',n,'%.5f'%np.abs(x[p:p+2000]-x[p+L:p+L+2000]).max())
