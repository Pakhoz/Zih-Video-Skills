"""Zih Studio installer. Run from a reviewed checkout with Python 3.11/3.12."""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from studio import TOOLS

src=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--root',type=Path,default=Path.home()/'Zih-Studio')
parser.add_argument('--skills',type=Path,default=Path(os.getenv('CODEX_HOME') or Path.home()/'.codex')/'skills')
parser.add_argument('--local-only',action='store_true',help='仅安装 Zih，不联网')
args=parser.parse_args()
root=args.root.resolve()
skills=args.skills.resolve()
root.mkdir(exist_ok=True,parents=True)
skills.mkdir(exist_ok=True,parents=True)
report={}
def run(*cmd,cwd=root):
    subprocess.run(cmd,cwd=cwd,check=True)
def step(name,fn):
    try:
        report[name]=fn() or 'OK'
    except Exception as e:
        report[name]='ERROR '+str(e)
    print(name,report[name],flush=True)

def install(name,source=None,repo=None,sub=None):
    dest=skills/name
    for folder in [dest,Path.home()/'.agents/skills'/name]:
        if folder.exists():
            if not (folder/'SKILL.md').is_file():
                raise ValueError('incomplete '+str(folder))
            return 'KEEP '+str(folder)
    with tempfile.TemporaryDirectory(dir=skills) as tmp:
        tmp=Path(tmp)
        stage=tmp/'stage'
        if source:
            stage.mkdir()
            shutil.copy2(src/'SKILL.md',stage)
            scripts=stage/'scripts'
            scripts.mkdir()
            for file in ['studio.py','check.py']:
                shutil.copy2(src/file,scripts)
            for tool in TOOLS:
                (scripts/(tool+'.py')).write_text(f"from studio import main\nmain('{tool}')\n",encoding='utf8')
        else:
            cmd=['git','clone','--depth=1']
            if sub:
                cmd+=['--filter=blob:none','--sparse']
            checkout=tmp/'repo'
            run(*cmd,repo,checkout)
            if sub:
                run('git','sparse-checkout','set',sub,cwd=checkout)
            source=checkout/sub if sub else checkout
            if any(f.is_symlink() for f in source.rglob('*')):
                raise ValueError('Review symlinks before installing '+name)
            shutil.copytree(source,stage,ignore=shutil.ignore_patterns('.git'))
            report[repo]=subprocess.check_output(['git','rev-parse','HEAD'],cwd=checkout,text=True).strip()
        if not (stage/'SKILL.md').is_file():
            raise ValueError('missing SKILL.md')
        stage.rename(dest)
        return 'NEW '+str(dest)

step('zih-edit',lambda:install('zih-edit',source=src))
step('folders',lambda:run(sys.executable,src/'studio.py','project_init',root))
if not args.local_only:
    step('read-video',lambda:install('read-video',repo='https://github.com/chitienhsiehwork-ai/read-video.git'))
    step('remotion-markup',lambda:install('remotion-markup',repo='https://github.com/remotion-dev/remotion.git',sub='packages/skills/skills/remotion-markup'))
    def python_env():
        v=root/'.venv'
        py=v/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        if not py.exists():
            run(sys.executable,'-m','venv',v)
        run(py,'-m','pip','install','-r',src/'requirements.txt')
        run(py,'-m','pip','check')
        report['pip']=subprocess.check_output([py,'-m','pip','freeze'],text=True).splitlines()
    step('python',python_env)
    def motion():
        project=root/'remotion'
        project.mkdir(exist_ok=True)
        npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
        if not npm:
            raise RuntimeError('npm missing')
        if not (project/'package.json').exists():
            run(npm,'init','-y',cwd=project)
        elif not (project/'Zih.jsx').exists():
            raise RuntimeError('existing project, select another --root')
        if not (project/'Zih.jsx').exists():
            shutil.copy2(src/'Zih.jsx',project)
        version=subprocess.check_output([npm,'view','remotion','version'],text=True,cwd=project).strip()
        packages=['remotion']+['@remotion/'+s for s in 'cli renderer bundler transitions media-utils google-fonts three shapes'.split()]
        run(npm,'install','--save-exact','react@19','react-dom@19','three','@react-three/fiber@9','typescript',*[p+'@'+version for p in packages],cwd=project)
        return version
    step('remotion',motion)

for name in ['jianying-create','ego-browser','read-video','remotion-markup','zih-edit']:
    report['file '+name]=any((p/name/'SKILL.md').is_file() for p in [skills,Path.home()/'.agents/skills'])
for name in 'node npm npx git bash ffmpeg ffprobe codex ego-browser'.split():
    report['bin '+name]=shutil.which(name)
with tempfile.NamedTemporaryFile(mode='w',dir=root,prefix='install-manifest-',suffix='.json',encoding='utf8',delete=False) as f:
    json.dump(report,f,ensure_ascii=False,indent=2)
    print(f.name)
print('继续按 README 完成剪映、EGO、系统依赖和实测。')
if any(str(v).startswith('ERROR') for v in report.values()):
    sys.exit(1)
