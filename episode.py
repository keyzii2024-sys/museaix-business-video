"""Start a new, unapproved working copy. Never upload or replace anything."""
import argparse, json, shutil
from pathlib import Path
from datetime import date

def start(topic, dest, project):
    if not topic.strip(): raise ValueError('选题不能为空')
    dest.mkdir(parents=True,exist_ok=False)
    for folder in ('art','qa','out','sources','voice','mix','src','reviews'):
        (dest/folder).mkdir()
    def put(name,doc):
        (dest/name).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for font, defaults in (
        ('song.ttf', ['/System/Library/Fonts/Supplemental/Songti.ttc','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc']),
        ('sans.otf', ['/System/Library/Fonts/STHeiti Medium.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'])):
        src = next((p for p in [project/'fonts'/font, *map(Path,defaults)] if p.is_file()), None)
        if src:
            shutil.copyfile(src,dest/'art'/font)
        else:
            print('请补充中文字体',dest/'art'/font)
    for src in ('paper.h','film.cpp'):
        shutil.copyfile(Path(__file__).resolve().parent/src,dest/'src'/src)
    put('brief.json',dict(topic=topic,date=str(date.today()),audience='普通消费者',goal='制作并审校，未授权发布',alternatives=[],question='',surprise='',limit='',script='',pronunciation=[],references=[],decisions=[]))
    (dest/'sources/ledger.tsv').write_text('编号\t主张\t证据及定位\t日期\t操作者及工具\t范围分母\t能证明\t不能证明\t许可与披露\t核验状态\n')
    put('plan.json',dict(cover=['场景','用户原本想做什么','AI 给了什么意外选项'],objects=['back','front'],shots=[
        dict(start=None,end=None,role=role,mode=mode,title='',focus='',note='',asset='',cue='',delay=0,source='',count=0,total=0)
        for role,mode in [('反常原话','proof'),('还原提问','object'),('日常麻烦','contrast'),('回查来源','grid'),('商业解释','proof'),('校验边界','grid'),('生活共鸣','object'),('洞察','contrast'),('选择','contrast'),('署名','end')]],
        drops=[],foley=[],edits=[]))
    put('post.json',dict(title='',short_title='',body='',disclosure='',tags=[],receipts={k:dict(account='',status='未提交',work_id='',url='',checked='') for k in ['抖音','小红书','微信视频号']}))
    for i,label in enumerate(['立题','静帧','样片','全片','整包'],1):
        put('reviews/%d.json'%i,dict(stage=label,version='',self_check='',self_pass=False,reviewers=[]))
    print(dest.resolve())
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('topic');a.add_argument('dest',type=Path);a.add_argument('--project',type=Path,default=Path.cwd())
    args=a.parse_args();start(args.topic,args.dest,args.project.resolve())
