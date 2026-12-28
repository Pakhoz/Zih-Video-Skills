"""Zih Studio | 本地剪辑工具。所有时间单位为秒。"""
import argparse, json, shutil, subprocess as sp, tempfile, sys
from pathlib import Path

TOOLS = {
    'media_info':'媒体文件', 'scan_assets':'素材目录 输出.json',
    'extract_frames':'视频 新目录 [开始秒 间隔秒 帧数]', 'contact_sheet':'视频 输出.jpg',
    'scene_detect':'视频', 'transcribe':'音视频 输出.json [模型名或本地模型目录]',
    'subtitle_export':'字幕.json 输出.srt或.ass', 'rough_cut':'时间轴.json 输出.mp4',
    'audio_mix':'人声 背景音 输出.wav [背景增益比例]', 'audio_check':'音视频',
    'video_convert':'视频或目录 新目录 [宽度]', 'video_qc':'视频',
    'project_init':'项目目录', 'export_video':'视频 字幕.srt 新目录',
    'environment_check':'', 'storyboard':'分镜.json 新目录',
    'timeline_check':'时间轴.json', 'render_test':'输出.mp4'
}

def run(*args, cwd=None):
    sp.run(['ffmpeg','-hide_banner','-nostdin','-n','-xerror',*args], check=True, cwd=cwd)

def probe(f):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format',
                                      '-of','json',Path(f).resolve(strict=True)]))

def save(path, obj):
    with open(path,'x',encoding='utf8') as out:
        json.dump(obj,out,ensure_ascii=False,indent=2)

def fresh(path):
    p=Path(path)
    p.mkdir(parents=True)
    return p

def timeline(file):
    end=0
    clips=[]
    for row in json.loads(Path(file).read_text('utf-8-sig')):
        f=(Path(file).resolve().parent/row['file']).resolve(strict=True)
        data=probe(f)
        start,stop=float(row['in']),float(row['out'])
        if not 0<=start<stop<=float(data['format']['duration'])+.001:
            raise ValueError(f'源时间越界 {f}')
        if abs(float(row.get('at',end))-end)>.001:
            raise ValueError(f'成片时间轴有空隙或重叠 {end}')
        clips.append((f,start,stop-start,any(s['codec_type']=='audio' for s in data['streams'])))
        end+=stop-start
    if not clips:
        raise ValueError('空时间轴')
    print('总时长',end)
    return clips

def cut(file,out):
    inputs,filters,labels=[],[],[]
    for i,(f,start,duration,audio) in enumerate(timeline(file)):
        inputs+=['-ss',str(start),'-t',str(duration),'-i',f]
        filters.append(f'[{i}:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,setpts=PTS-STARTPTS[v{i}]')
        src=f'[{i}:a]aresample=48000,apad' if audio else 'anullsrc=r=48000:cl=stereo'
        filters.append(f'{src},aformat=channel_layouts=stereo,atrim=duration={duration},asetpts=PTS-STARTPTS[a{i}]')
        labels.append(f'[v{i}][a{i}]')
    filters.append(''.join(labels)+f'concat=n={len(labels)}:v=1:a=1[v][a]')
    run(*inputs,'-filter_complex',';'.join(filters),'-map','[v]','-map','[a]',
        '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',out)

def main(name):
    p=argparse.ArgumentParser(description=name+' '+TOOLS[name])
    p.add_argument('参数',nargs='*')
    args=vars(p.parse_args())['参数']
    required=len(TOOLS[name].split('[')[0].split())
    if len(args)<required:
        p.error(TOOLS[name])
    a,b,c=(args+[None]*3)[:3]
    if name=='environment_check':
        print(sys.version)
        for tool in ['python','git','ffmpeg','ffprobe','node','npm','npx','codex','ego-browser']:
            print(tool,shutil.which(tool))
        for codec in ['libx264','h264_nvenc','h264_qsv','h264_amf','h264_videotoolbox']:
            result=sp.run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=640x480','-frames:v','3',
                           '-c:v',codec,'-f','null','-'],capture_output=True)
            print(codec,'OK' if not result.returncode else 'unavailable')
    elif name=='project_init':
        for i,d in enumerate('环境配置 原始素材 文案脚本 素材分析 分镜设计 配音字幕 剪辑工程 动画特效 音乐音效 预览文件 精剪终版 质检报告 制作源代码 项目模板'.split()):
            (Path(a)/f'{i:02}_{d}').mkdir(parents=True,exist_ok=True)
        for d in ['01_原始素材/视频','01_原始素材/图片','01_原始素材/音频','01_原始素材/参考视频','10_精剪终版/字幕版','10_精剪终版/干净版','10_精剪终版/交付文件']:
            (Path(a)/d).mkdir(exist_ok=True)
    elif name=='media_info':
        print(json.dumps(probe(a),ensure_ascii=False,indent=2))
    elif name=='scan_assets':
        rows=[]
        for f in Path(a).rglob('*'):
            if f.is_file() and f.suffix.lower() in '.mp4 .mov .mkv .avi .webm .mp3 .wav .m4a .jpg .jpeg .webp .png .flac'.split():
                try:
                    rows.append(probe(f))
                except sp.CalledProcessError:
                    rows.append({'error':str(f)})
        save(b,rows)
    elif name=='extract_frames':
        start,step,count=([0,1,20] if not c else [float(c),float(args[3]) if len(args)>3 else 1,int(args[4]) if len(args)>4 else 20])
        if start<0 or step<=0 or count<1:
            p.error('时间或帧数无效')
        run('-ss',str(start),'-i',a,'-vf',f'fps=1/{step}:round=up','-frames:v',str(count),fresh(b)/'%05d.jpg')
    elif name=='contact_sheet':
        duration=float(probe(a)['format']['duration'])
        print(Path(a).name)
        run('-i',a,'-vf',f"fps=12/{duration},scale=320:-2,drawtext=text='%{{pts\\:hms}}':fontsize=16:fontcolor=white:box=1,tile=4x3",'-frames:v','1',b)
    elif name in ('scene_detect','video_qc','audio_check'):
        opts={'scene_detect':['-vf',"select='gt(scene,0.3)',showinfo",'-an'],
              'audio_check':['-vn','-af','silencedetect=n=-45dB:d=1,ebur128=peak=true'],
              'video_qc':['-vf','blackdetect=d=0.4,freezedetect=d=2']}
        run('-i',a,*opts[name],'-f','null','-')
    elif name=='transcribe':
        from faster_whisper import WhisperModel
        segments,_=WhisperModel(c or 'tiny',device='cpu',compute_type='int8').transcribe(a)
        save(b,[dict(start=s.start,end=s.end,text=s.text) for s in segments])
    elif name=='subtitle_export':
        import pysubs2
        sub=pysubs2.SSAFile()
        for s in json.loads(Path(a).read_text('utf-8-sig')):
            sub.append(pysubs2.SSAEvent(start=round(s['start']*1000),end=round(s['end']*1000),text=s['text']))
        with open(b,'x',encoding='utf8') as out:
            out.write(sub.to_string(Path(b).suffix[1:].lower()))
    elif name=='timeline_check':
        timeline(a)
    elif name=='rough_cut':
        cut(a,b)
    elif name=='audio_mix':
        gain=float(args[3]) if len(args)>3 else .18
        run('-i',a,'-i',b,'-filter_complex',f'[1:a]volume={gain}[bg];[0:a][bg]amix=duration=first:normalize=0,alimiter','-vn',c)
    elif name=='video_convert':
        folder=fresh(b)
        for f in (Path(a).iterdir() if Path(a).is_dir() else [Path(a)]):
            if f.suffix.lower() in ('.mp4','.avi','.mov','.mkv','.webm'):
                run('-i',f,'-vf',f'scale={int(c or 720)}:-2','-c:v','libx264','-c:a','aac',folder/(f.name+'.mp4'))
    elif name=='export_video':
        dst=fresh(c).resolve()
        src=Path(a).resolve()
        run('-i',src,'-c:v','libx264','-c:a','aac',dst/'clean.mp4')
        run('-i',src,'-vf','scale=540:-2','-c:v','libx264','-c:a','aac',dst/'preview.mp4')
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copyfile(b,Path(tmp)/'sub.srt')
            run('-i',src,'-vf','subtitles=sub.srt','-c:v','libx264','-c:a','aac',dst/'captioned.mp4',cwd=tmp)
    elif name=='storyboard':
        from docx import Document
        from openpyxl import Workbook
        rows=json.loads(Path(a).read_text('utf-8-sig'))
        keys=list(dict.fromkeys(k for row in rows for k in row))
        doc,book=Document(),Workbook()
        table=doc.add_table(rows=0,cols=len(keys))
        for row in [keys]+[[str(r.get(k,'')) for k in keys] for r in rows]:
            book.active.append(["'"+v if v.startswith('=') else v for v in row])
            for cell,v in zip(table.add_row().cells,row):
                cell.text=v
        folder=fresh(b)
        doc.save(folder/'shots.docx')
        book.save(folder/'shots.xlsx')
    elif name=='render_test':
        run('-f','lavfi','-i','testsrc2=s=1080x1920:r=30','-f','lavfi','-i','sine=frequency=440',
            '-t','15','-vf',"hue=h=120*floor(t/5),fade=in:d=0.4,fade=out:st=14.6:d=0.4,drawtext=text='Zih Studio':fontsize=90:fontcolor=white:x=(w-tw)/2:y=h/2+80*cos(t),drawtext=text='EDIT   /   01':fontsize=44:fontcolor=white:x=60:y=h-180",
            '-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac',a)

if __name__=='__main__':
    if len(sys.argv)<2 or sys.argv[1] not in TOOLS:
        print('\n'.join(f'{k} {v}' for k,v in TOOLS.items()))
    else:
        main(sys.argv.pop(1))
