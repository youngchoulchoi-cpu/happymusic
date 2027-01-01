import re,difflib,numpy as np,librosa
c=lambda t:re.sub(r'[^가-힣0-9]','',t)
def stat(a,sr):
    y=librosa.resample(a,orig_sr=sr,target_sr=16000);f0,_,_=librosa.pyin(y,fmin=90,fmax=800,sr=16000,hop_length=160);s=12*np.log2(f0);r=[]
    for g in np.split(s,np.where(np.isnan(s))[0]):
        g=g[~np.isnan(g)]
        if len(g)>25:r.append(np.std(g[6:-6]-np.convolve(g,np.ones(13)/13,'valid')))
    return y,float(np.nanmedian(f0)),float(np.mean(r)) if r else .4
def score(w,y,t,d):
    h=' '.join(s.text for s in w.transcribe(y,language='ko')[0]);return difflib.SequenceMatcher(None,c(t),c(h)).ratio(),h,len(c(t))/max(.3,d)
