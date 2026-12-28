import argparse, pathlib, subprocess, json
p=argparse.ArgumentParser()
p.add_argument("file",type=pathlib.Path)
p.add_argument("--decode",action="store_true")
a=p.parse_args()
f=str(a.file.resolve(strict=True))
data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration,size:stream=index,codec_type,codec_name,width,height,avg_frame_rate,sample_rate,channels","-of","json",f]))
print(json.dumps(data,indent=2))
if a.decode:
    subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",f,"-map","0:v?","-map","0:a?","-f","null","-"],check=True)
    print("Decode OK")
