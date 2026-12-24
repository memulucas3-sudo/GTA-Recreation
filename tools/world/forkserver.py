"""Dev helper: holds the generated city in memory and runs later stages in forked children, so iterating takes seconds.
usage: python3 forkserver.py <fifo-dir> &   then   echo 'script.py' > dir/cmd ; result appears in dir/out, dir/done"""
import os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); D = sys.argv[1]; os.makedirs(D, exist_ok=True); G = {'__name__': 'city', '__file__': os.path.join(os.path.dirname(os.path.abspath(__file__)), 'city.py')}
src = open(G['__file__']).read().split("if os.path.exists(")[0]
exec(compile(src, 'city.py', 'exec'), G); open(D + '/ready', 'w').write('1'); print('READY', flush=True); idle = time.time()
while time.time() - idle < 3600:
    if os.path.exists(D + '/cmd'):
        time.sleep(0.02); c = open(D + '/cmd').read().split(); os.remove(D + '/cmd'); pid = os.fork()
        if pid == 0:
            f = open(D + '/out', 'w'); os.dup2(f.fileno(), 1); os.dup2(f.fileno(), 2); code = 0
            try:
                for s in c: t = time.time(); exec(compile(open(s).read(), s, 'exec'), G); print('--', os.path.basename(s), round(time.time() - t, 1), 's', flush=True)
            except BaseException: traceback.print_exc(); code = 1
            sys.stdout.flush(); os._exit(code)
        _, st = os.waitpid(pid, 0); open(D + '/done', 'w').write(str(st)); idle = time.time()
    time.sleep(0.05)
