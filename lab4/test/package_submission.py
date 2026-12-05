"""Create a clearly labelled draft bundle, or final submission with an existing PDF."""
from pathlib import Path
import argparse
import zipfile

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--report',type=Path,help='Student-reviewed final PDF')
args=parser.parse_args()
if args.report and (not args.report.is_file() or args.report.read_bytes()[:5]!=b'%PDF-'):
    parser.error('--report must reference an existing PDF')
folder='实验4_241220086_唐天洋'
name=folder+('.zip' if args.report else '_初稿材料包.zip')
out=root/name
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(root.rglob('*')):
        if not p.is_file() or p==out or p.suffix=='.zip' or any(x in p.parts for x in ['target','.cifuzz-corpus','baseline-replay','__pycache__']):
            continue
        if p.name.startswith('crash-') and p.parent==root/'project':
            continue
        z.write(p,folder+'/'+p.relative_to(root).as_posix())
    # Preserve the repository layout required by the actual CI workflow.
    z.write(root.parent/'.github/workflows/ci.yml',folder+'/.github/workflows/ci.yml')
    if args.report:
        z.write(args.report,folder+'/实验报告.pdf')
print(out)
