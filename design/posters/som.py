"""Sound of the receipt printer, synthesised from nothing: stepper motor in bursts (one per printed line), paper hiss,
then the cutter. Also prints the timeline that main.js uses to move the paper in step with it.
python3 som.py out.wav"""
import sys, json, numpy as np
from scipy import signal as sg
from scipy.io import wavfile
SR=44100; rng=np.random.default_rng(2685); END=2.35; N=int(SR*(END+.75)); t=np.arange(N)/SR
# lines: (start, length)
L=[]; x=.05
while x<END-.05:
    d=min(rng.choice([.06,.085,.11,.17],p=[.3,.35,.25,.1]),END-x); L.append((x,d)); x+=d+rng.choice([.018,.026,.045],p=[.45,.4,.15])
env=np.zeros(N); f=np.zeros(N); f[:]=560
for i,(a,d) in enumerate(L):
    i0,i1=int(a*SR),int((a+d)*SR); n=i1-i0; e=np.ones(n); r=int(.004*SR); e[:r]=np.linspace(0,1,r); e[-2*r:]=np.linspace(1,0,2*r); env[i0:i1]=e*rng.uniform(.8,1)
    f[i0:i1]=rng.choice([545,560,575])*(1-.12*np.exp(-np.arange(n)/SR/.006))       # the motor pulls up to speed on each line
ph=np.cumsum(f)/SR; saw=2*(ph%1)-1; sq=np.sign(np.sin(2*np.pi*ph*2)); step=(np.diff(np.floor(ph*2),prepend=0)>0).astype(float)
motor=.45*saw+.22*sq+1.6*sg.lfilter([1],[1,-.82],step)
noise=rng.normal(0,1,N)
bp=lambda x,lo,hi,o=2: sg.sosfilt(sg.butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def res(x,f0,q): b,a=sg.iirpeak(f0,q,fs=SR); return sg.lfilter(b,a,x)
case=.5*motor+1.2*res(motor,1130,4)+1.0*res(motor,2280,6)+.6*res(motor,3400,7)+.5*res(motor,260,3)
y=bp(case,180,7000)*env*.5
y+=bp(noise,2600,9500)*env*(.10+.05*np.sin(2*np.pi*ph)) + bp(noise,900,3000)*sg.lfilter([.002],[1,-.998],env)*.07
# cutter: a short servo pull, the blade's snap, and its return
def hit(at,amp,fs,dec):
    n=int(.14*SR); k=np.arange(n)/SR; h=sum(a*np.sin(2*np.pi*q*k+rng.uniform(0,6))*np.exp(-k/d) for q,a,d in fs)+rng.normal(0,1,n)*np.exp(-k/dec)*.9; i=int(at*SR); y[i:i+n]+=h*amp
c0=END+.1; i=int(c0*SR); n=int(.13*SR); k=np.arange(n)/SR; w=np.sin(2*np.pi*np.cumsum(190+900*k)/SR); y[i:i+n]+=bp(np.sign(w)+.3*rng.normal(0,1,n),200,4000)*.13*np.hanning(n)
hit(c0+.13,.38,[(210,1,.03),(940,.6,.016),(2750,.5,.012),(5100,.35,.007)],.006); hit(c0+.225,.2,[(330,.8,.02),(1500,.5,.012),(3900,.3,.008)],.005)
# a small room
ir=rng.normal(0,1,int(.11*SR))*np.exp(-np.arange(int(.11*SR))/SR/.022); ir=bp(ir,300,6000); y=y+.09*sg.fftconvolve(y,ir/np.sqrt((ir**2).sum()))[:N]
y=np.tanh(y/np.percentile(np.abs(y),99.7)*1.1)*.72; y[-2000:]*=np.linspace(1,0,2000); wavfile.write(sys.argv[1],SR,(y*32767).astype(np.int16))
tot=sum(d for _,d in L); p=0; T=[]
for a,d in L: T.append([round(a,3),round(p,3)]); p+=d/tot; T.append([round(a+d,3),round(p,3)])
print(json.dumps(T,separators=(',',':'))); print('cut',c0+.13,'dur',N/SR)
