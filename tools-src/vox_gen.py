"""팡팡 대사 녹음. 사용자가 고른 오디션 목소리 4명을 기준으로, 상황에 맞는 연기(설렘·웃음·속삭임·벅참·한숨)를 그대로 따라 함 (VoxCPM2, Apache-2.0)"""
import sys,os,json,subprocess,torch,time,numpy as np,soundfile as sf,librosa
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
from vox_lib import *
V,k,n,per=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);os.makedirs('out/'+V,exist_ok=True);torch.set_num_threads(os.cpu_count())
A=json.load(open('games/vox2/index.json'))['lines'];L=[(a,t) for a,t in A.items() if int(a.rsplit('_',1)[1])<per][k::n]
E={**dict.fromkeys(['s3','miracle','boss','bwin','c12','s2','bhalf'],('clear','overjoyed, moved, laughing with delight')),**dict.fromkeys(['c5','c8','sp','lead','bdraw','b10'],('combo','surprised, then bursting into laughter, playful')),
**dict.fromkeys(['s1','hello','retry','more','bstart','bossIn','d5','batk'],('start','excited anticipation, friendly and lively')),**dict.fromkeys(['d3','d1','bwarn'],('hush','hushed and tense, holding breath, then hopeful')),**dict.fromkeys(['lose','blose','behind'],('fail','a sympathetic sigh, then warm encouragement'))}
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False);sr=m.tts_model.sample_rate;w=WhisperModel('small',device='cpu',compute_type='int8')
for e in set(x[0] for x in E.values()):subprocess.run(['ffmpeg','-v','error','-y','-i',f'tools-src/voxref/{V}_{e}.flac','-ac','1',e+'.wav'],check=True)
R={}
for key,t in L:
    best=None;t0=time.time();e,st=E.get(key.rsplit('_',1)[0],('start','lively'))
    for i in range(3):
        torch.manual_seed(300+i);a=np.asarray(m.generate(text=f'({st}){t}',reference_wav_path=e+'.wav',cfg_value=2.0,inference_timesteps=10,max_len=200),dtype=np.float32).flatten()
        a,_=librosa.effects.trim(a,top_db=40);d=len(a)/sr;y=librosa.resample(a,orig_sr=sr,target_sr=16000);r,h,v=score(w,y,t,d);q=r-max(0,v-6.5)*.1-max(0,2.2-v)*.3
        if best is None or q>best[0]:best=(q,a,h,d,r,v)
        if q>.8 or i==1 and best[0]>.68:break
    sf.write('t.wav',best[1],sr);subprocess.run(['ffmpeg','-v','error','-y','-i','t.wav','-ac','1','-af','highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=14,afade=t=in:d=0.01','-ar','48000','-c:a','libopus','-b:a','40k',f'out/{V}/{key}.ogg'],check=True)
    R[key]=[t,round(best[4],2),best[2],round(best[3],1),i+1,round(best[5],1)];print('GEN',V,key,R[key],round(time.time()-t0),flush=True)
json.dump(R,open(f'out/{V}/rep{k}.json','w'),ensure_ascii=False)
