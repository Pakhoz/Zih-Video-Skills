from pathlib import Path
import sys, subprocess as sp, json, tempfile
import argparse, os
p=argparse.ArgumentParser(description='Zih 安装后验收，使用工作目录虚拟环境运行')
p.add_argument('--skills',type=Path,default=Path(os.getenv('CODEX_HOME') or Path.home()/'.codex')/'skills')
p.add_argument('--out',type=Path,default=Path.cwd())
a=p.parse_args()
base=a.out.resolve()
base.mkdir(parents=True,exist_ok=True)
s=a.skills.resolve()/'zih-edit/scripts'
if not (s/'studio.py').is_file(): raise SystemExit('未找到 zih-edit，请指定 --skills')
d=Path(tempfile.mkdtemp(prefix='Zih 测试 ',dir=base))
print(d,flush=True)
def call(cmd,*args):
    with open(d/'log','ab') as f:
        sp.run([sys.executable,'-B',s/(cmd+'.py'),*args],check=True,cwd=d,stdout=f,stderr=f)
    print(cmd,'OK',flush=True)
for cmd in s.glob('*.py'):
    call(cmd.stem,'--help')
for name,data in [('timeline',[dict(file='test.mp4',**{'in':0,'out':1}),dict(file='test.mp4',**{'in':6,'out':7},at=1)]),('subtitle',[dict(start=0,end=1.5,text='剪辑测试')])]:
    (d/(name+'.json')).write_text(json.dumps(data))
call('environment_check')
call('project_init','project')
call('render_test','test.mp4')
call('check','test.mp4','--decode')
call('media_info','test.mp4')
call('scan_assets','.','assets.json')
call('extract_frames','test.mp4','frames','0','1','3')
assert len(list((d/'frames').glob('*.jpg')))==3
call('contact_sheet','test.mp4','sheet.jpg')
call('scene_detect','test.mp4')
call('timeline_check','timeline.json')
call('rough_cut','timeline.json','cut.mp4')
call('audio_check','cut.mp4')
call('audio_mix','cut.mp4','cut.mp4','mix.wav')
call('video_convert','cut.mp4','proxy')
call('subtitle_export','subtitle.json','sub.srt')
call('subtitle_export','subtitle.json','sub.ass')
call('storyboard','subtitle.json','docs')
call('export_video','cut.mp4','sub.srt','deliver')
for path in (d/'deliver').glob('*.mp4'):
    call('check',path,'--decode')
assert len(list((d/'deliver').glob('*.mp4')))==3
call('video_qc','deliver/captioned.mp4')
from faster_whisper import WhisperModel
print('Whisper import OK')
