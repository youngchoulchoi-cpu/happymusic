"""팡팡 대사 전체 녹음 (VoxCPM2, Apache-2.0). 기준 목소리 하나로 상황마다 다른 감정. 받아쓰기로 확인해 가장 정확한 것을 고름"""
import sys,os,json,re,time,subprocess,difflib,torch,numpy as np,soundfile as sf,librosa
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
from vox_lib import *
import glob
k,n=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('out',exist_ok=True);torch.set_num_threads(os.cpu_count())
L=list(json.load(open('games/vox2/index.json'))['lines'].items())[k::n]
E={**dict.fromkeys(['s3','miracle','boss','bwin','c8','c12','lead'],'very happy and proud, delighted, warm laugh in the voice, clear and steady, moderate pace'),**dict.fromkeys(['s2','c5','sp','hello','bstart','bossIn','bhalf'],'cheerful and bright, smiling, clear and steady, moderate pace'),
**dict.fromkeys(['s1','more','retry'],'warm, proud and encouraging, clear and steady, moderate pace'),**dict.fromkeys(['d5','d3','d1','b10','behind','bwarn','batk'],'encouraging with a little tension, confident, clear and steady, not rushed'),
**dict.fromkeys(['lose','blose'],'gentle, sympathetic and comforting, soft and slow'),'bdraw':'pleasantly surprised, amused, clear and steady'}
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False);sr=m.tts_model.sample_rate;w=WhisperModel('small',device='cpu',compute_type='int8')
b=max(glob.glob('refs/**/*.json',recursive=True),key=lambda f:json.load(open(f))[0]);print('기준',b,json.load(open(b)),flush=True);subprocess.run(['cp',b[:-5]+'.wav','ref.wav'],check=True)
R={}
for key,t in L:
    best=None;t0=time.time();cat=key.rsplit('_',1)[0]
    for i in range(3):
        torch.manual_seed(200+i);a=np.asarray(m.generate(text=f"({E.get(cat,'cheerful, clear and steady')}){t}",reference_wav_path='ref.wav',cfg_value=2.0,inference_timesteps=15,max_len=220),dtype=np.float32).flatten()
        a,_=librosa.effects.trim(a,top_db=38);d=len(a)/sr;y,f,j=stat(a,sr);r,h,v=score(w,y,t,d);q=r-max(0,j-.2)*1.2-max(0,v-5.6)*.12-max(0,2.6-v)*.3-max(0,f-420)/420
        if best is None or q>best[0]:best=(q,a,h,d,r,f,j,v)
        if q>.86:break
    sp=min(1,max(.84,5.4/best[7]));sf.write('t.wav',best[1],sr);subprocess.run(['ffmpeg','-v','error','-y','-i','t.wav','-ac','1','-af',f'atempo={sp:.3f},loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=in:d=0.01','-ar','48000','-c:a','libopus','-b:a','48k',f'out/{key}.ogg'],check=True)
    R[key]=[t,round(best[4],2),best[2],round(best[3]/sp,1),i+1,round(best[5]),round(best[6],2),round(best[7]*sp,1)];print('GEN',key,R[key],round(time.time()-t0),flush=True)
json.dump(R,open(f'out/rep{k}.json','w'),ensure_ascii=False)
