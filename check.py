"""Independent media checks and per-round review gate. No posting or paid calls."""
import sys,subprocess as sp,re,json,hashlib
from decimal import Decimal
from pathlib import Path as P
from render import read_srt,check,check_labels

def labels(root):
    check_labels(root, json.loads((root/"plan.json").read_text()))
    print("未检出常见示意角标。请目检两版封面和静音全片。")

def review(path):
    r=json.loads(P(path).read_text());rs=r['reviewers'];scores=[]
    def text(x):return isinstance(x,str) and bool(x.strip())
    check(r['self_pass'] is True and all(text(r[k]) for k in ('stage','version','self_check')),'需要自检通过、版本和记录')
    check(3<=len(rs)<=5,'需要 3–5 位独立评审')
    ids=set()
    for a in rs:
        check(all(text(a.get(k)) for k in ['id','role','evidence','fix']),'需评审标识、角色、依据和建议')
        ids.add(a['id'].strip().casefold())
        check(a.get('veto') is False,'否决或未表态 '+a['id'])
        values=a['scores']
        check(len(values)==3 and all(type(x) in (float,int) and 0<=x<=5 for x in values),'需要三项 0–5 分')
        scores.extend(Decimal(str(x)) for x in values)
    check(len(ids)==len(rs),'评审标识重复')
    avg=sum(scores)/len(scores);print(r['stage'],r['version'],'未取整均分',avg)
    check(avg>=Decimal('4.5'),'未达 4.50，需修改复评')
    print('记录通过。评审独立性和材料真实性另行核对。')
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def log(p,*args):
    return sp.run(['ffmpeg','-hide_banner','-nostats','-nostdin','-xerror','-i',str(p),*args,'-f','null','-'],stderr=sp.PIPE,check=True,text=True).stderr
def media(root):
    labels(root)
    out=root/'out';film=out/'film.mp4';info=probe(film);t=float(info['format']['duration'])
    v,a=[next(i for i in info['streams'] if i['codec_type']==kind) for kind in ['video','audio']]
    issues=[]
    def want(value,message):
        if not value:issues.append(message)
    want((v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['avg_frame_rate'])==(1080,1920,'h264','yuv420p','30/1'),'画幅/编码/帧率')
    want(a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000,'缺少 AAC 48k 立体声')
    want(abs(float(v['duration'])-float(a['duration']))<.06,'画音长度不齐')
    for name,h in [('3x4',1440),('9x16',1920)]:
        c=probe(out/(name+'.png'))['streams'][0]
        want((c['width'],c['height'])==(1080,h),'封面尺寸 '+name)
    subs=read_srt(out/'film.srt',t)
    for name in ['1_Voice','2_BGM','3_SFX','Master']:
        path=root/'mix'/(name+'.wav');w=probe(path)['streams'][0]
        want((w['channels'],w['codec_name'],w['sample_rate'])==(2,'pcm_s24le','48000') and abs(float(w['duration'])-t)<.06,name+' 规格或时长')
        levels=log(path,'-af','volumedetect')
        want(float(re.search(r'max_volume: ([-.0-9]+)',levels)[1])>-80,name+' 可能无声')
    plan=json.loads((root/'plan.json').read_text())
    dips=plan['drops']
    sd=log(root/'mix/2_BGM.wav','-af','silencedetect=n=-80dB:d=0.29')
    gaps=[(float(a),float(b)) for a,b in re.findall(r'silence_end: ([.0-9]+) \| silence_duration: ([.0-9]+)',sd)]
    want(len(dips)==3 and all(0<x<t for x in dips) and all(b-a>.4 for a,b in zip(dips,dips[1:])),'需要三个独立抽空中心点')
    for x in dips:
        want(any(.299<=d<=.401 and abs(end-d/2-x)<.05 for end,d in gaps),'未测到对应音乐抽空 '+str(x))
    want(6<=len(plan['foley'])<=8 and all(isinstance(x,dict) and 0<=x.get('at',-1)<t and x.get('source') for x in plan['foley']),'核对 6–8 处拟音记录')
    report=log(film,'-af','ebur128=peak=true','-vf','blackdetect=d=0.12:pic_th=0.98,freezedetect=n=-60dB:d=1.2')
    summary=report.split('Summary:')[-1]
    level,lra,peak=[float(re.search(k+r':\s+([-+.0-9]+)',summary)[1]) for k in ['I','LRA','Peak']]
    want(-14.5<=level<=-13.5 and 5<=lra<=7.5 and peak<=-1,'响度、动态或峰值不符')
    for line in report.splitlines():
        if 'black_start:' in line or 'freeze_start:' in line:issues.append(line)
    files=[film,out/'3x4.png',out/'9x16.png',out/'film.srt']
    if (root/'post.json').is_file():files.append(root/'post.json')
    def digest(p):
        h=hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1048576),b''):h.update(b)
        return h.hexdigest()
    print(json.dumps(dict(seconds=t,subtitles=len(subs),LUFS=level,LRA=lra,dBTP=peak,music_gaps=gaps,review=issues,sha256={p.name:digest(p) for p in files}),ensure_ascii=False,indent=2))
    check(not issues,'有待复核项')
    print('技术项通过。尚需逐镜听看、核对授权及评审。')
if __name__=='__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in ('media','review','labels'):sys.exit('check.py labels 本期目录 | check.py media 本期目录 | check.py review 单轮记录.json')
    try:
        {'labels':labels,'media':media,'review':review}[sys.argv[1]](P(sys.argv[2]))
    except (OSError,KeyError,ValueError,IndexError,TypeError,sp.CalledProcessError,StopIteration) as err:
        sys.exit('未通过或资料不全 '+str(err))
