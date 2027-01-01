"""팡팡 대사 전체 녹음 (VoxCPM2, Apache-2.0). 기준 목소리 하나로 상황마다 다른 감정. 받아쓰기로 확인해 가장 정확한 것을 고름"""
import sys,os,json,re,time,subprocess,difflib,torch,numpy as np,soundfile as sf,librosa
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
k,n=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('out',exist_ok=True);torch.set_num_threads(os.cpu_count())
L=list(json.load(open('games/vox2/index.json'))['lines'].items())[k::n]
JOY='screaming with overwhelming joy and laughter, extremely excited, huge energy, fast'
E={**dict.fromkeys(['s3','miracle','boss','bwin','c8','c12','lead'],JOY),**dict.fromkeys(['s2','c5','sp','hello','bstart','bossIn','bhalf'],'thrilled, bright, giggling, energetic and fast'),
**dict.fromkeys(['s1','more','retry'],'cheerful, proud and encouraging, lively'),**dict.fromkeys(['d5','d3','d1','b10','behind','bwarn','batk'],'urgent, breathless, tense and excited, shouting to cheer someone on, fast'),
**dict.fromkeys(['lose','blose'],'sympathetic sigh at first, then warm and comforting, tender'),'bdraw':'astonished, amused, excited'}
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False);sr=m.tts_model.sample_rate;w=WhisperModel('small',device='cpu',compute_type='int8')
subprocess.run(['ffmpeg','-v','error','-y','-i','tools-src/voxref/ref.ogg','-ac','1','ref.wav'],check=True)
c=lambda t:re.sub(r'[^가-힣0-9]','',t);R={}
def amp(t):
    for a,b in(('우와!','우와아!'),('대박!','대애박!'),('미쳤다!','미쳤다아!'),('어머!','어머어!')):t=t.replace(a,b,1)
    return t
for key,t in L:
    best=None;t0=time.time();cat=key.rsplit('_',1)[0];joy=E.get(cat)==JOY
    for i in range(3):
        torch.manual_seed(100+i);a=np.asarray(m.generate(text=f"({E.get(cat,'excited, lively')}){amp(t) if joy and i<2 else t}",reference_wav_path='ref.wav',cfg_value=2.0,inference_timesteps=10,max_len=220),dtype=np.float32).flatten()
        a,_=librosa.effects.trim(a,top_db=38);d=len(a)/sr;h=' '.join(s.text for s in w.transcribe(librosa.resample(a,orig_sr=sr,target_sr=16000),language='ko')[0])
        q=difflib.SequenceMatcher(None,c(t),c(h)).ratio()-(max(0,d-2.2-len(c(t))*.2)*.15);
        if best is None or q>best[0]:best=(q,a,h,d)
        if q>.84:break
    sf.write('t.wav',best[1],sr);subprocess.run(['ffmpeg','-v','error','-y','-i','t.wav','-ac','1','-af','loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.01','-ar','48000','-c:a','libopus','-b:a','40k',f'out/{key}.ogg'],check=True)
    R[key]=[t,round(best[0],2),best[2],round(best[3],1),i+1];print('GEN',key,R[key],round(time.time()-t0),flush=True)
json.dump(R,open(f'out/rep{k}.json','w'),ensure_ascii=False)
