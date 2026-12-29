# 可运行的 B 版组件

S 为本技能的绝对路径。先按入口创建本期目录，再进目录执行。脚本仅在工作目录读写，调用 python3、FFmpeg、FFprobe、clang++ C++17、Cairo、FreeType。可用 pkg-config 或 Apple Silicon Homebrew。使用自有字体文件 art/song.ttf（重宋可变）和 art/sans.otf（粗黑），初始化从项目 fonts 目录或系统中文字体复制到新工程，缺失时自行补齐，无权限时换合规字体后检查字形。使用随附的纸纹、撕边、排字和笔划组件。新建工作副本，版本归档后再重做。

## 填写及制作

- brief.json 记候选、取舍、口播、参考片实听时间码、读音、授权范围。sources/ledger.tsv 记录逐条原件与许可。post.json 记录同稿和各端回执，不存令牌。保存剪辑前版本，重排后 plan.json 的 edits 数组逐项写源文件、源入出点、输出起点、理由，并留逐词或句级时间戳。
- plan.json 的 cover 三项为短眉题、重宋首行、红条反问。objects 两项为后景和前景透明 PNG 文件名，不带路径和扩展名，置于 art/。标题尽量短，手圈位置在 src/film.cpp 的 cover 中按本期字形调。封面执行 `python3 "$S/render.py" cover`，同时写 out/9x16.png 与 out/3x4.png。
- shots 可增删或换序。start、end 为连续绝对秒数，从 0 到母带时长。静帧可先用临时秒数，不代表锁定。title 为镜头主语，focus 为落点，delay 为相对该镜头起点的触发秒数，end 镜头用 title 填署名、focus 填栏目名。note 默认留空，仅在缺失会改变事实含义时填必要限定，cue 写触发词，source 关联台账。asset 不带 .png，空值用空字符串。proof 用原文局部，object 用抠图，grid 用 count/total 整数（最多 100），contrast 讲一步变化，end 可放书封和当期日期。没有数字就删除 grid 镜头，绝不为填模板制造统计。若格数超过 100 不得擅自把原始计数折算成百分率。
- 示例单镜仅供理解字段。{"start":0,"end":3.6,"role":"比价提问","mode":"contrast","title":"AI 说这间便宜","focus":"含两份早餐吗？","note":"","asset":"","cue":"早餐","delay":1.7,"source":"脚本设问","count":0,"total":0}
- 封面和片内渲染前检查 plan.json 可见字段及 src 下绘字代码，尤其留意复用工程的 stage.h、film.cpp。可单独运行 `python3 "$S/check.py" labels .` 定位多余说明。此检查不改原件，不扫发布正文或内部证据台账。对已烘进图片的字和动态拼接文字，仍要目检两版封面和全片。
- 运行 `python3 "$S/render.py" still --at 2.6` 生成 qa/ 对应帧。抽看动作前、中、后。模板只负责底层画法和基础入场，每期必须按内容改本期 src/film.cpp：把证据黄线贴到真实字行，用裁切加推近展示表格，转场改景别和物件关系，气泡按实际先后出现。不要把通用标题框循环铺满全片。审核口播字幕出现的时点、画面停留、物件遮挡、对比度和字体。改本期工程，不修改全局模板。
- 放实际 out/film.srt（UTF-8 常规单行毫秒 SRT）和 mix/Master.wav 后，调整全部时间点。用 `python3 "$S/render.py" preview --seconds 10`，归档 qa/preview.mp4 再跑 18 秒版。会检查总时长，早期可单独在样片副本中截出同步的镜头表、SRT 和已混音母带。不得假造干声或静音充数。通过后 `python3 "$S/render.py" film` 输出 out/film.mp4。渲染中断要隔离残件。出错前先确认本机依赖与字体。
- mix/ 下放 1_Voice.wav、2_BGM.wav、3_SFX.wav、Master.wav。plan.json.drops 按先后填三个抽空中心秒数，foley 填 6–8 个 {"at":0.28,"source":"实录素材及许可编号"}。执行 `python3 "$S/check.py" media .`。会重新解码、测真峰值与音量、检查分轨、实际音乐空隙、黑静帧、字幕行长与时序、封面规格和文件指纹。不会判断语义、版权、物件遮挡、情绪或拟音是否与动作吻合。压缩噪声可能掩盖静帧，需逐镜看。
- reviews/1.json 到 5.json 按关保留 version、self_check、self_pass，reviewers 每位填 {"id":"本轮独立编号","role":"角色与身份类型","evidence":"具体时间码或原句和观察","fix":"修改建议或保留理由","scores":[三项实际分数],"veto":false}。有否决设 true 并写原因，不代填。执行 `python3 "$S/check.py" review reviews/1.json`，依次检查各关。失败留原版本另开新轮。不自动发布。不同机器交接时仅带可转移素材，不能裸发本地字体或失效链接。
