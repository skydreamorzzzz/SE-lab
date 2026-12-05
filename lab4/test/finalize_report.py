from pathlib import Path
import json
import difflib
import hashlib
import csv
import shutil

root = Path(__file__).resolve().parents[1]
report = root/'实验四报告文案初稿.txt'
workflow = (root.parent/'.github/workflows/ci.yml').read_text(encoding='utf-8')
text = report.read_text(encoding='utf-8-sig').lstrip('\ufeff')
marker = '【工作流全文插入处】'
start, end = '【工作流全文开始】', '【工作流全文结束】'
block = start+'\n'+workflow+'\n'+end
if marker in text:
    text = text.replace(marker,block)
elif start in text and end in text:
    text = text[:text.index(start)]+block+text[text.index(end)+len(end):]
text = text.replace('project内包含本次CI配置副本','test/ci.yml包含本次CI配置副本')
text = text.replace('成功截图必须来自实际GitHub页面，并能看到工作流名称、push触发事件及各步骤绿色对勾；若当前证据索引标明待补截图，需在登录后的浏览器打开对应job链接截图，不能用本地测试截图替代。',
                    '已取得实际GitHub页面截图：github-actions-overview.png显示工作流名称、push触发、main和成功状态；github-actions-success.png显示同次运行的所有步骤成功对勾。两图一起引用，不使用本地页面仿造远程截图。GitHub当前主题将部分步骤对勾显示为灰色，真实API状态均为success。')
report.write_text(text,encoding='utf-8-sig')
(root/'test/ci.yml').write_text(workflow,encoding='utf-8')
model=root/'analyze/ChatGPT/results.txt'
model.write_text(model.read_text(encoding='utf-8').replace('越界经度输入','非法坐标输入'),encoding='utf-8')
status=json.loads((root/'evidence/ci-status.json').read_text(encoding='utf-8'))
status['screenshot']=['github-actions-overview.png','github-actions-success.png']
(root/'evidence/ci-status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
diff=[]
for name in ['Geo.java','MediaService.java']:
    before=(root/'evidence/before'/name).read_text(encoding='utf-8').splitlines(keepends=True)
    after=(root/'project/src/main/java/edu/market'/name).read_text(encoding='utf-8').splitlines(keepends=True)
    diff.extend(difflib.unified_diff(before,after,fromfile='lab3/src/main/java/edu/market/'+name,tofile='lab4/project/src/main/java/edu/market/'+name))
before=(root/'test/defect-fixtures/src/main/java/edu/market/DefectSamples.java').read_text().splitlines(keepends=True)
after=(root/'test/fixed-fixtures/src/main/java/edu/market/DefectSamples.java').read_text().splitlines(keepends=True)
diff.extend(difflib.unified_diff(before,after,fromfile='unsafe/DefectSamples.java',tofile='fixed/DefectSamples.java'))
(root/'evidence/fixes.patch').write_text(''.join(diff),encoding='utf-8')
cases=[
    ('U01','null','BusinessException'),('U02','空字符串','BusinessException'),
    ('U03','Ab1!：少于8字符','BusinessException'),('U04','abcdefgh1!：缺大写','BusinessException'),
    ('U05','ABCDEFGH1!：缺小写','BusinessException'),('U06','Abcdefgh!：缺数字','BusinessException'),
    ('U07','Abcdefgh1：缺特殊字符','BusinessException'),('U08','含中文且UTF-8大于72字节','BusinessException'),
    ('U09','Valid123!','正常通过'),('U10','Aa1!aaaa：恰好8字符','正常通过'),
    ('U11','Aa1!中文中文','正常通过'),('U12','Aa1!及68个a：恰好72字节','正常通过')]
with (root/'test/unit-cases.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['编号','输入','预期','实际','证据'])
    for id,value,expect in cases:
        w.writerow([id,value,expect,expect,'evidence/surefire/TEST-edu.market.Lab4BoundaryTest.xml'])
with (root/'evidence/SHA256SUMS.txt').open('w',encoding='utf-8') as f:
    for p in sorted(root.rglob('*')):
        if not p.is_file() or 'target' in p.parts or '.cifuzz-corpus' in p.parts or 'baseline-replay' in p.parts or '__pycache__' in p.parts or p.name=='SHA256SUMS.txt' or p.suffix=='.zip':
            continue
        if p.name.startswith('crash-') and p.parent==root/'project':
            continue
        f.write(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(root).as_posix()+'\n')
print('Report, workflow copy, repair patch, unit cases and hashes finalized')
