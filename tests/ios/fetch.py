"""Takes the pictures, films and log.txt of a simulator run out of its log: python3 fetch.py [RUN] [FOLDER]. Needs gh."""
import base64, io, os, re, subprocess, sys, tarfile

ORIGIN = subprocess.run(['git', 'remote', 'get-url', 'origin'], check=True, capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__))).stdout
REPO = 'repos/' + '/'.join(re.split('[/:]', ORIGIN.strip().removesuffix('.git'))[-2:]) + '/actions/'


def gh(*a):
    return subprocess.run(['gh', 'api', *a], check=True, capture_output=True, text=True).stdout


run = sys.argv[1] if len(sys.argv) > 1 else gh(REPO + 'workflows/iphone.yml/runs?per_page=1', '-q', '.workflow_runs[0].id').strip()
folder = sys.argv[2] if len(sys.argv) > 2 else f'/tmp/iphone-{run}'
job = gh(REPO + f'runs/{run}/jobs', '-q', '.jobs[0].id').strip()
lines = [re.sub(r'^\S+Z ', '', x) for x in gh(REPO + f'jobs/{job}/logs').splitlines()]
if '=====PICTURES' not in lines:
    sys.exit('no pictures in this log: is the run still going, or did it stop early?')
data = ''.join(lines[lines.index('=====PICTURES') + 1:lines.index('=====END')])
with tarfile.open(fileobj=io.BytesIO(base64.b64decode(data))) as t:
    t.extractall(folder, filter='data')
    print(folder, *sorted(t.getnames()), sep='\n')
