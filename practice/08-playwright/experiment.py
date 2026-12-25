"""Запуск всех опытов. Приложение преподавателя и тесты не изменяются."""
import os, sys, shutil, subprocess, tempfile
from pathlib import Path
base=Path(__file__).parent.resolve()
os.chdir(base)
def run(work, output, args, delay=0, trace=False):
    env={**os.environ,'PYTEST_DISABLE_PLUGIN_AUTOLOAD':'1','TODO_DELAY_MS':str(delay)}
    if trace: env['CAPTURE_TRACE']='1'
    r=subprocess.run([sys.executable,'-m','pytest','--tb=short','-q',*args],
                     env=env,cwd=work,capture_output=True,text=True)
    summary=(r.stdout+r.stderr).replace(str(work),'.')
    (base/'results'/output).write_text(summary)
    print(output,summary.splitlines()[-1],flush=True)
    if r.returncode not in (0,1):
        print(summary[-1000:]);raise SystemExit(2)
    return r.returncode

def warmup():
    run(base,'warmup-normal.txt',['warmup/demo.py::test_flaky'])
    run(base,'warmup-fast.txt',['-p','pytest_repeat','--count=10','warmup/demo.py::test_flaky'])
    delayed()

def delayed():
    # Поздний POST намеренно плохого теста не должен менять данные следующего.
    run(base,'warmup-delay.txt',['warmup/demo.py::test_flaky'],delay=800)
    if run(base,'warmup-fixed.txt',['warmup/demo.py::test_fixed'],delay=800):
        raise SystemExit(1)

def mutations():
    for idx,(old,new,case) in enumerate([
        ("'Осталось: ' + todos.filter((t) => !t.done).length","'Осталось: ' + todos.length",'test_complete'),
        ("MAX_LEN = 100","MAX_LEN = 101",'test_boundaries[variant-1]')],1):
        with tempfile.TemporaryDirectory() as name:
            path=Path(name)
            for part in ('app','tests'):
                shutil.copytree(base/part,path/part)
            for part in ('pages.py','conftest.py'):
                shutil.copy2(base/part,path/part)
            src=path/'app/server.py'
            assert src.read_text().count(old)==1
            src.write_text(src.read_text().replace(old,new))
            if run(path,f'mutation-{idx}.txt',['tests/test_todos.py::'+case],trace=True)!=1:
                raise RuntimeError("Тест не заметил изменение")
            for z in path.glob('trace*.zip'):
                shutil.copy2(z,base/z.name)
if __name__=="__main__":
    steps=sys.argv[1:] or ['main','warmup','changes','slow']
    if 'main' in steps:
        if run(base,'pytest.txt',['tests']):raise SystemExit(1)
    if 'warmup' in steps:warmup()
    if 'delayed' in steps:delayed()
    if 'changes' in steps:mutations()
    if 'slow' in steps:
        if run(base,'slow.txt',['tests'],delay=800):raise SystemExit(1)

