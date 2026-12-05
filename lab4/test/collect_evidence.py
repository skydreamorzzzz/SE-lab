"""Collect measured XML results; never synthesize successful test/tool runs."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json
import shutil
import hashlib

ROOT = Path(__file__).resolve().parents[1]
def write(path, obj):
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def record(tool, name, file, line, cwe, reason, evidence, origin='injected'):
    source = ROOT / file
    return dict(Tool=tool, name=name, File=file, Line=line, CWE=cwe,
                At=source.read_text(encoding='utf-8').splitlines()[line-1].strip(),
                Origin=origin, Reason=reason, Evidence=evidence)

fixture='test/defect-fixtures/src/main/java/edu/market/DefectSamples.java'
sb=ET.parse(ROOT/'analyze/SpotBugs/raw/fixtures-before.xml').getroot()
pmd=ET.parse(ROOT/'analyze/PMD/raw/fixtures-before.xml').getroot()
names=[('NP_ALWAYS_NULL',11,'CWE-476','nullLength(null) 必然解引用空值'),
       ('OS_OPEN_STREAM',18,'CWE-772','输入流未关闭，可能泄漏操作系统文件句柄'),
       ('ES_COMPARING_PARAMETER_STRING_WITH_EQ',23,'CWE-595','new String("ADMIN") 与常量引用不同，角色判断错误')]
tp=[]
for name,line,cwe,reason in names:
    assert any(b.get('type')==name for b in sb.findall('BugInstance'))
    tp.append(record('SpotBugs',name,fixture,line,cwe,reason,'analyze/SpotBugs/raw/fixtures-before.xml'))
write('analyze/SpotBugs/true_positive.json',{str(i+1):r for i,r in enumerate(tp)})
prod=ET.parse(ROOT/'analyze/SpotBugs/raw/project-before.xml').getroot()
fp=[]
for kind,file,line,cwe,reason in [
    ('NP_NULL_ON_SOME_PATH','project/src/main/java/edu/market/AccountService.java',34,'CWE-476',
     'profile 中 name/address 的非空条件不成立时 BusinessException.require 立即抛出，strip不可达；工具未推断自定义校验方法。'),
    ('SQL_NONCONSTANT_STRING_PASSED_TO_EXECUTE','project/src/main/java/edu/market/BackupService.java',42,'CWE-89',
     '备份路径来自受信部署配置与随机UUID，不来自HTTP输入，且单引号已转义；在该信任边界下不能据此认定SQL注入。')]:
    assert any(b.get('type')==kind and any(s.get('start')==str(line) and s.get('classname','').endswith(Path(file).stem) for s in b.findall('SourceLine')) for b in prod.findall('BugInstance'))
    fp.append(record('SpotBugs',kind,file,line,cwe,reason,'analyze/SpotBugs/raw/project-before.xml','original'))
write('analyze/SpotBugs/false_positive.json',{str(i+1):r for i,r in enumerate(fp)})
ptp=[]
for rule,(_,line,cwe,reason) in zip(['BrokenNullCheck','CloseResource','CompareObjectsWithEquals'],names):
    assert any(v.get('rule')==rule for v in pmd.iter() if v.tag.endswith('violation'))
    ptp.append(record('PMD',rule,fixture,line,cwe,reason,'analyze/PMD/raw/fixtures-before.xml'))
write('analyze/PMD/true_positive.json',{str(i+1):r for i,r in enumerate(ptp)})
write('analyze/PMD/false_positive.json',{})
llm=[record('ChatGPT','Invalid coordinates become a valid distance','evidence/before/Geo.java',18,'CWE-20',
            'NaN 经 Math.round 返回0；越界坐标也被接受，已由回归与Jazzer复现。','evidence/regression-before.log','original'),
     record('ChatGPT','Null media metadata name','evidence/before/MediaService.java',76,'CWE-476',
            'metadata(null,null)抛空指针而非业务异常。','evidence/regression-before.log','original')]
# Pin actual source line rather than assume a documentation offset.
for item,needle in [(llm[0],'double a ='),(llm[1],'name.matches')]:
    lines=(ROOT/item['File']).read_text(encoding='utf-8').splitlines()
    item['Line']=next(i for i,t in enumerate(lines,1) if needle in t)
    item['At']=lines[item['Line']-1].strip()
llm.extend(dict(r,Tool='ChatGPT',Evidence='analyze/ChatGPT/results.txt') for r in tp)
write('analyze/ChatGPT/true_positive.json',{str(i+1):r for i,r in enumerate(llm)})
write('analyze/ChatGPT/false_positive.json',{})

summary={}
for tool in ['SpotBugs','PMD','ChatGPT']:
    a=json.loads((ROOT/f'analyze/{tool}/true_positive.json').read_text(encoding='utf-8'))
    b=json.loads((ROOT/f'analyze/{tool}/false_positive.json').read_text(encoding='utf-8'))
    summary[tool]={'reviewed':len(a)+len(b),'TP':len(a),'FP':len(b),'sample_false_discovery_proportion':len(b)/(len(a)+len(b)),
                   'note':'FP/(TP+FP)，仅选定报告样本的误报比例；未估计全项目FPR或召回率。'}
write('analyze/comparison.json',summary)

if (ROOT/'project/target/site/jacoco/jacoco.xml').exists():
    coverage=ET.parse(ROOT/'project/target/site/jacoco/jacoco.xml').getroot()
    selected=[]
    for cls in coverage.iter('class'):
        if cls.get('name') in ['edu/market/AccountService','edu/market/Geo']:
            for m in cls.findall('method'):
                if m.get('name') in ['validatePassword','validate','distance']:
                    selected.append({'class':cls.get('name'),'method':m.get('name'),'counters':{c.get('type'):{'missed':int(c.get('missed')),'covered':int(c.get('covered'))} for c in m.findall('counter')}})
    write('evidence/coverage-summary.json',selected)
    shutil.copytree(ROOT/'project/target/site/jacoco',ROOT/'evidence/coverage',dirs_exist_ok=True)

suites=[]
for p in sorted((ROOT/'project/target/surefire-reports').glob('TEST-*.xml')):
    s=ET.parse(p).getroot()
    suites.append({k:s.get(k) for k in ['name','tests','failures','errors','skipped','time']})
write('evidence/test-summary.json',{'suites':suites,'totals':{k:sum(int(s[k]) for s in suites) for k in ['tests','failures','errors','skipped']}})
shutil.copytree(ROOT/'project/target/surefire-reports',ROOT/'evidence/surefire',dirs_exist_ok=True)
for f in ['checkstyle-result.xml','performance-results.json']:
    if (ROOT/'project/target'/f).exists():
        shutil.copy2(ROOT/'project/target'/f,ROOT/'evidence'/f)
crashes=[]
for p in (ROOT/'test/crashes').glob('crash-*'):
    crashes.append({'file':str(p.relative_to(ROOT)), 'hex':p.read_bytes().hex(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
write('test/crashes/manifest.json',crashes)
print(json.dumps({'analysis':summary,'test_totals':json.loads((ROOT/'evidence/test-summary.json').read_text())['totals']},indent=2))
