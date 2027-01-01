"""기준 목소리: 밝고 즐겁지만 또렷하고 안 떨리는 여성 성우"""
import os,sys,torch,numpy as np,soundfile as sf,librosa,json
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
from vox_lib import *
os.makedirs('ref',exist_ok=True);torch.set_num_threads(os.cpu_count());k=int(sys.argv[1])
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False);sr=m.tts_model.sample_rate;w=WhisperModel('small',device='cpu',compute_type='int8')
P=['A professional Korean female voice actress in her 20s, natural medium pitch, bright warm smile in the voice, clear steady articulation, moderate pace, studio quality','20대 여성 전문 성우, 자연스러운 높이의 밝고 따뜻한 목소리, 웃으면서 또박또박 말함, 떨림 없이 안정된 발성, 보통 속도',
'Korean female radio host, friendly and cheerful, smooth stable tone, relaxed but happy, clear pronunciation','젊은 여성 라디오 진행자, 즐겁고 다정한 말투, 부드럽고 안정된 목소리, 천천히 또렷하게']
T='정말 잘했어요! 별 세 개, 완벽한 클리어예요. 다음 스테이지도 함께 신나게 가 봐요!'
for i in range(4):
    torch.manual_seed(50+i);a=np.asarray(m.generate(text=f'({P[k]}){T}',cfg_value=2.0,inference_timesteps=15),dtype=np.float32).flatten();a,_=librosa.effects.trim(a,top_db=38);d=len(a)/sr;y,f,j=stat(a,sr);q,h,v=score(w,y,T,d)
    s=q-abs(f-290)/290*.6-max(0,j-.15)*1.5-max(0,v-5.5)*.15;sf.write(f'ref/r{k}{i}.wav',a,sr);json.dump([s,f,j,q,v,h],open(f'ref/r{k}{i}.json','w'),ensure_ascii=False);print('REF',k,i,round(s,2),round(f),round(j,2),round(q,2),round(v,1),h,flush=True)
