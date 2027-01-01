"""팡팡 목소리 후보 만들기 (VoxCPM2, Apache-2.0)"""
import sys,time,torch,soundfile as sf,os
from voxcpm import VoxCPM
os.makedirs('out',exist_ok=True);torch.set_num_threads(os.cpu_count())
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False);sr=m.tts_model.sample_rate
P={'a':'A young Korean woman voice actress, bright and high-pitched, extremely excited game show host, shouting with joy',
'b':'젊은 여성 성우, 게임 방송 진행자, 아주 신나고 흥분해서 외치는 밝은 목소리','c':'Cute energetic anime-style young woman, Korean, thrilled, laughing while speaking, overflowing excitement',
'd':'20대 여자 아이돌 응원 단장, 맑고 높은 목소리, 환호하며 소리치는 말투, 감정이 아주 풍부함'}
T='우와아! 대박! 미쳤다 진짜! 별 세 개, 완벽한 클리어예요!'
k=sys.argv[1]
for i in range(3):
    torch.manual_seed(11+i);t=time.time();w=m.generate(text=f'({P[k]}){T}',cfg_value=2.0,inference_timesteps=10);sf.write(f'out/ref_{k}{i}.wav',w,sr);print(k,i,len(w)/sr,time.time()-t,flush=True)
