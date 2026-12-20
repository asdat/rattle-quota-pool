"""Check the Quota Pool contracts and compiled paths."""
from pathlib import Path
import z3 as z
from mir import MAX, interpret
from source import evaluate

args = z.Ints('personal shared last id cost ceiling')
personal, shared, last, id, cost, ceiling = args
domain = z.And(*[z.And(0 <= v, v <= MAX) for v in args])


def same(xs, ys):
    return z.And(*[x == y for x, y in zip(xs, ys, strict=True)])


valid = z.And(id > last, cost > 0, cost <= personal + z.If(shared < ceiling, shared, ceiling))
spent, others, capacity = z.Ints('spent others capacity')


def properties(out):
    own, pool, high, debit, draw, ok = out
    expected = z.If(cost <= personal, cost, personal)
    history = z.And(spent >= 0, others >= 0, capacity == spent + others + personal + shared)
    updated = spent + z.If(valid, cost, 0)
    return {
        'admission': (ok == 1) == valid,
        'priority': z.Implies(valid, same(out[3:], (expected, cost-expected, 1))),
        'ceiling': draw <= ceiling,
        'conservation': z.And(own + debit == personal, pool + draw == shared),
        'freshness': high == z.If(valid, id, last),
        'rejection': z.Implies(z.Not(valid), same(out, (personal, shared, last, 0, 0, 0))),
        'history_base': z.Implies(capacity == personal + shared + others,
                                  capacity - personal - shared - others == 0),
        'history_step': z.Implies(history, z.And(updated <= capacity,
                                   updated + others + own + pool == capacity)),
    }


def obligations():
    direct, unsafe = evaluate(Path('quota/src/lib.rt').read_text(), args, 6)
    paths, risk = interpret('quota', args, 6)
    cases = {'source_contracts': [unsafe], 'missing_return_or_overflow': [risk]}
    groups = {}
    for path, output in paths:
        groups.setdefault(output, []).append(path)
    for output, conditions in groups.items():
        path = z.Or(*conditions)
        claims = properties(output)
        claims['source_equals_mir'] = same(output, direct)
        for key, claim in claims.items():
            cases.setdefault(key, []).append(z.And(path, z.Not(claim)))
    return {key: z.And(domain, z.Or(*bad)) for key, bad in cases.items()}


if __name__ == '__main__':
    for name, formula in obligations().items():
        solver = z.Solver()
        solver.set(timeout=30000)
        solver.add(formula)
        Path('build', name + '.smt2').write_text(solver.to_smt2())
        answer = solver.check()
        if answer != z.unsat:
            raise SystemExit(f'{name}: {solver.model() if answer == z.sat else solver.reason_unknown()}')
        print(name, 'UNSAT')
