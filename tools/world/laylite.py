"""The functions of layout.py without computing the whole layout again: all values come from the last full run (build/world/layout_env.pkl)."""
import ast, os, pickle, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); ENV = os.path.join(HERE, '..', '..', 'build', 'world', 'layout_env.pkl')
def fresh():
    return os.path.exists(ENV) and all(os.path.getmtime(os.path.join(HERE, f)) < os.path.getmtime(ENV) for f in ('layout.py', 'places.py', 'common.py'))
def save(g):
    """Called at the end of a full run: everything that can be stored and is not a function or a module"""
    out = {}
    for k, v in g.items():
        if k.startswith('__') or isinstance(v, (types.ModuleType, types.FunctionType, type)) or hasattr(v, 'nbytes') and v.nbytes > 3e7: continue
        try: pickle.dumps(v)
        except Exception:
            if isinstance(v, dict):
                w = {}
                for q, u in v.items():
                    if isinstance(u, dict): u = {a: b for a, b in u.items() if not callable(b)}
                    try: pickle.dumps(u); w[q] = u
                    except Exception: pass
                out[k] = w
            continue
        out[k] = v
    pickle.dump(out, open(ENV, 'wb'))
def load():
    m = types.ModuleType('layout'); m.__file__ = os.path.join(HERE, 'layout.py'); tree = ast.parse(open(m.__file__).read()); d = m.__dict__
    imp = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]; fun = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
    exec(compile(ast.Module(imp, []), 'layout.py', 'exec'), d); d.update(pickle.load(open(ENV, 'rb'))); exec(compile(ast.Module(fun, []), 'layout.py', 'exec'), d)
    for k, w in d['TOWNS'].items():
        if 'bend_' + k in d: w['bend'] = d['bend_' + k]
    sys.modules['layout'] = m; return m
