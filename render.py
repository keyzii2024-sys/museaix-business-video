"""Render from an episode folder. Images/voice/music must be supplied separately."""
from pathlib import Path as P
import subprocess as sp, json, re, sys, math, argparse, shlex, shutil

def check(ok,msg):
    if not ok:raise ValueError(msg)
def check_labels(root, plan):
    """Flag added artwork labels, leaving captions, provenance and disclosures intact."""
    label = re.compile(r'(?:产品|商品卡?|包装|场景|杯型|货架|画面|实物|道具|地图|比较|效果|界面|配图|AI|素材)(?:仅供|仅为|为)?示意|仅供示意|示意图|图片仅供参考|^示意$', re.I)
    issues = []
    def inspect(where, value):
        if label.search(re.sub(r'\s+', '', value or '')):
            issues.append(where + ' ' + value)
    for i, value in enumerate(plan.get('cover', [])):
        inspect(f'cover[{i}]', value)
    for i, shot in enumerate(plan.get('shots', [])):
        for field in ('title', 'focus', 'note'):
            inspect(f'shots[{i}].{field}', shot.get(field))
    src = (root/'src').resolve()
    paths, seen = [src/'film.cpp'], set()
    while paths:
        path = paths.pop()
        if path in seen or src not in path.parents or not path.is_file():
            continue
        seen.add(path)
        for n, line in enumerate(path.read_text().splitlines(), 1):
            include = re.match(r'\s*#\s*include\s*"([^"]+)"', line)
            if include:
                paths.append((path.parent / include[1]).resolve())
            if line.lstrip().startswith(('//', '/*', '*')):
                continue
            for value in re.findall(r'\b(?:txt|cite|cap|flag|bar|label|text)\s*\(\s*"([^"]*)"', line):
                inspect(f'{path}:{n}', value)
    check(not issues, '请移除封面或片内的多余说明，再检查画面：\n' + '\n'.join(issues))

def read_srt(path,limit):
    def sec(s):
        h,m,x=map(float,s.replace(',','.').split(':'));return 3600*h+60*m+x
    rows=[];last=0
    for block in re.split(r'\n\s*\n',path.read_text(encoding='utf-8-sig').strip()):
        lines=block.splitlines()
        check(len(lines)==3 and lines[0].isdigit(),'需要单行字幕 '+block)
        a,b=map(sec,lines[1].split('-->'));s=lines[2].strip()
        check(last<=a<b<=limit+.035 and 0<len(''.join(s.split()))<=12 and '\t' not in s,'字幕越界或过长 '+block)
        rows.append((a,b,s));last=b
    return rows
def run(*args):sp.run(list(args),check=True)
def table(name,rows):
    with open('qa/'+name+'.tsv','w') as f:
        for row in rows:
            check(not any(re.search('[\r\n\t]',str(v)) for v in row),'字段中有制表符或换行')
            print(*row,'_',sep='\t',file=f)
def art(n):
    check(isinstance(n,str) and re.fullmatch(r'[\w-]+',n) and P('art/'+n+'.png').is_file(),'缺PNG '+str(n))
def build():
    check(all(P('art/'+n).is_file() for n in ['song.ttf','sans.otf']),'请配齐宋体、黑体')
    flags=shlex.split(sp.check_output(['pkg-config','--cflags','--libs','cairo','freetype2'],text=True)) if shutil.which('pkg-config') else ['-I/opt/homebrew/include','-I/opt/homebrew/include/cairo','-I/opt/homebrew/include/freetype2','-L/opt/homebrew/lib','-lcairo','-lfreetype']
    run(shutil.which('clang++') or 'g++','-std=c++17','-O3','src/film.cpp',*flags,'-o','qa/render')
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('action',choices=['cover','still','preview','film']);a.add_argument('--at',type=float,default=0);a.add_argument('--seconds',type=float,default=18);args=a.parse_args()
    p=json.loads(P('plan.json').read_text());check_labels(P('.'),p);build()
    ff=['ffmpeg','-v','error','-nostdin','-n']
    if args.action=='cover':
        check(len(p['cover'])==3 and len(p['objects'])==2,'封面字段不全')
        for obj in p['objects']:art(obj)
        table('cover',[p['cover']+p['objects']])
        check(not any(P('out/'+s+'.png').exists() for s in ['9x16','3x4']),'请先归档已有封面')
        run('qa/render','out/9x16.png');run(*ff,'-i','out/9x16.png','-vf','crop=1080:1440:0:240','out/3x4.png');return
    t=0;shots=[]
    for i,s in enumerate(p['shots']):
        m=s['mode'];n=s['asset']
        check(m in ['proof','object','end','grid','contrast'],'未知镜头类型')
        check(s['start']==t and s['end']>t and 0<=s['delay']<s['end']-t,'镜头有空隙、重叠或触发越界 '+str(i))
        if m=='end':check(s['title'].strip() or s['focus'].strip(),'请在末镜填自己的署名或栏目名')
        if m in ['proof','object'] or n:art(n)
        if m=='grid':check(0<=s['count']<=s['total']<=100 and s['total']>0 and all(type(s[k])==int for k in ['count','total']),'格数错误')
        shots.append([s[k] for k in 'start end delay count total mode title focus note asset'.split()]);t=s['end']
    table('shots',shots)
    srt=P('out/film.srt');subs=read_srt(srt,t) if srt.exists() else []
    table('subs',subs)
    if args.action=='still':
        check(0<=args.at<t,'静帧超界');f=int(args.at*30);name='qa/frame-%d.png'%f
        check(not P(name).exists(),'请归档已有静帧');run('qa/render',f'{f}',f'{f+1}',name);return
    check(subs and P('mix/Master.wav').is_file(),'需要实际校准的字幕与终混母带')
    end=min(t,args.seconds) if args.action=='preview' else t
    duration=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','mix/Master.wav']))
    check(end>0 and abs(duration-t)<.04,'母带和镜头总时长不符')
    out='qa/preview.mp4' if args.action=='preview' else 'out/film.mp4'
    check(not P(out).exists(),'请先归档历史版本')
    with sp.Popen(['qa/render','0',str(math.ceil(end*30))],stdout=sp.PIPE) as proc:
        try:
            sp.run(ff+['-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-i','mix/Master.wav','-t',str(end),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','19','-g','60','-c:a','aac','-b:a','240k','-ar','48000','-movflags','+faststart',out],stdin=proc.stdout,check=True)
        finally:proc.stdout.close()
        check(proc.wait()==0,'画面渲染失败，隔离不完整输出')
if __name__=='__main__':main()
