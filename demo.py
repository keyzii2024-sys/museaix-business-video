"""Render an offline, intentionally silent six-second classroom exercise."""
import argparse, json, os, shutil, subprocess as sp, sys
from pathlib import Path
from episode import start
from render import run,check,check_labels
S=Path(__file__).resolve().parent

def demo(dest):
    for app in ('ffmpeg','ffprobe'):
        check(shutil.which(app), '缺少 '+app+'，请看 README.md')
    compiler=shutil.which('clang++') or shutil.which('g++')
    check(compiler, '需要支持 C++17 的编译器')
    check(not dest.exists(), '请换一个新目录，保留原练习')
    start('同一间房，少了什么？',dest,S)
    os.chdir(dest)
    check(all(Path('art',f).is_file() for f in ('song.ttf','sans.otf')),'缺中文字体，参阅 README.md')
    flags=sp.check_output(['pkg-config','--cflags','--libs','cairo','freetype2'],text=True).split() if shutil.which('pkg-config') else ['-I/opt/homebrew/include','-I/opt/homebrew/include/cairo','-I/opt/homebrew/include/freetype2','-L/opt/homebrew/lib','-lcairo','-lfreetype']
    run(compiler,'-std=c++17','-O2',str(S/'practice.cpp'),*flags,'-o','qa/props')
    run('qa/props')
    shots=[]
    for i,(mode,title,focus,asset) in enumerate([
        ('object','同一间房','房价便宜了？','key'),
        ('object','再看一眼','还含双早吗？','meal'),
        ('end','订房之前','先对齐条件','')]):
        shots.append(dict(start=2*i,end=2*i+2,delay=.5,mode=mode,title=title,
            focus=focus,note='',asset=asset,count=0,total=0,source='课堂假设',cue=title))
    plan=dict(cover=['订房比价','房价便宜了','早餐还在吗？'],objects=['key','meal'],shots=shots,drops=[],foley=[],edits=[])
    check_labels(Path('.'),plan)
    Path('plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
    sub=['同一间房，便宜了？','先看还含不含早餐','再把总价放一起比']
    Path('out/film.srt').write_text(''.join(f'{i+1}\n00:00:0{2*i},000 --> 00:00:0{2*i+1},900\n{t}\n\n' for i,t in enumerate(sub)))
    run(sys.executable,'-B',str(S/'render.py'),'cover')
    run(sys.executable,'-B',str(S/'render.py'),'still','--at','1.1')
    with sp.Popen(['qa/render','0','180'],stdout=sp.PIPE) as frames:
        try:
            sp.run(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','out/demo.mp4'],stdin=frames.stdout,check=True)
        finally: frames.stdout.close()
        check(frames.wait()==0,'渲染中断')
    print('练习已生成，双封面和无声短片位于',dest/'out')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',nargs='?',default='my-first-cut')
    try: demo(Path(parser.parse_args().dest).resolve())
    except (ValueError,OSError,sp.CalledProcessError) as e: sys.exit(str(e))
