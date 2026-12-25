"""Ошибки вносятся только во временные копии приложения, тесты неизменны."""
import tempfile, shutil, os, sys, subprocess
from pathlib import Path
base=Path(__file__).parent.resolve()
os.chdir(base)
def run(work, target, out, fail=False, env=None, extra=()):
    r = subprocess.run([sys.executable,'-m','pytest','-q','--tb=short',*extra,target],
        cwd=work,capture_output=True,text=True,env={**os.environ,'PYTEST_DISABLE_PLUGIN_AUTOLOAD':'1',**(env or {})})
    text=(r.stdout+r.stderr).replace(str(work),'.')
    (base/'results'/out).write_text(text)
    print(out,text.splitlines()[-1])
    if r.returncode != int(fail):
        print(text[-1300:]);raise SystemExit(1)
run(base,'warmup/demo.py','warmup-bug.txt',True,{'BUG':'1'})
run(base,'warmup/demo.py','warmup-fixed.txt',env={'BUG':''})
for index,(old,new) in enumerate([('new_count.between(0, 50)','new_count.between(0, 49)'),
        ('Book.price >= min_price','Book.price > min_price')],1):
    with tempfile.TemporaryDirectory() as t:
        temp=Path(t)
        for part in ('app','tests'):
            shutil.copytree(base/part,temp/part)
        path=temp/'app'/'main.py'
        assert path.read_text().count(old) == 1
        path.write_text(path.read_text().replace(old,new))
        run(temp,'tests',f'mutation-{index}.txt',True)
run(base,'tests','shuffle.txt',env={'ORDER_SEED':'314159'})
run(base,'tests','pytest.txt',extra=['-p','pytest_cov.plugin','--cov=app','--cov-report=term-missing','--cov-fail-under=85'])

