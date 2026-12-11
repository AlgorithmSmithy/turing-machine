import csv
import json
from pathlib import Path

BLANK = '_'
ROOT = Path(__file__).resolve().parent / 'local'


def run_machine(program, word, head=1, initial='q1', limit=1000000, capture=True):
    tape = {index: symbol for index, symbol in enumerate(word, 1) if symbol != BLANK}
    state = initial
    trace = []
    for step in range(limit + 1):
        if capture:
            left = min([1, head, *tape.keys()])
            right = max([len(word), head, *tape.keys()])
            visible = ''.join(tape.get(index, BLANK) for index in range(left, right + 1))
            trace.append((step, state, head, tape.get(head, BLANK), left, visible))
        if state == 'q0':
            return {'state': state, 'head': head, 'steps': step, 'tape': tape, 'trace': trace}
        if step == limit:
            return {'state': state, 'head': head, 'steps': step, 'tape': tape, 'trace': trace, 'limit_reached': True}
        symbol = tape.get(head, BLANK)
        if (state, symbol) not in program:
            raise ValueError(f'Нет команды: {state}, {symbol}, шаг {step}')
        next_state, written, direction = program[state, symbol]
        if written == BLANK:
            tape.pop(head, None)
        else:
            tape[head] = written
        head += {'L': -1, 'R': 1, 'S': 0}[direction]
        state = next_state


def make_program(rows):
    program = {}
    for state, commands in rows.items():
        for symbol, command in commands.items():
            next_state, written, direction = command.split()
            program[state, symbol] = (next_state, written, direction)
    return program


PROGRAMS = {
    '1': make_program({'q1': {'_': 'q0 1 S', '1': 'q1 1 R'}}),
    '2': make_program({
        'q1': {'0': 'q2 1 R'},
        'q2': {'1': 'q3 0 R'},
        'q3': {'1': 'q4 1 R'},
        'q4': {'_': 'q0 1 S'},
    }),
    '3': make_program({
        'q1': {'_': 'q4 _ R', '1': 'q2 1 L'},
        'q2': {'_': 'q6 _ R', '1': 'q3 1 L'},
        'q3': {'_': 'q6 _ R', '1': 'q1 1 L'},
        'q4': {'_': 'q4 1 S', '1': 'q5 _ S'},
        'q5': {'_': 'q4 _ R', '1': 'q5 _ S'},
        'q6': {'_': 'q0 _ S', '1': 'q7 _ S'},
        'q7': {'_': 'q6 _ R', '1': 'q7 _ S'},
    }),
    '4': make_program({
        'q1': {'_': 'q1 _ R', '1': 'q3 _ L', '*': 'q0 _ S'},
        'q2': {'_': 'q4 _ R', '1': 'q2 1 L', '*': 'q3 * L'},
        'q3': {'_': 'q3 _ L', '1': 'q4 _ R'},
        'q4': {'_': 'q1 _ L', '1': 'q4 1 R', '*': 'q4 * R'},
    }),
    '5': make_program({
        'q1': {'_': 'q2 _ R', '1': 'q1 1 R'},
        'q2': {'_': 'q2 _ R', '1': 'q3 1 R'},
        'q3': {'_': 'q0 _ S', '1': 'q3 1 R'},
    }),
    '6': make_program({
        'q1': {'1': 'q2 X R', 'X': 'q1 X R', '*': 'q8 * R'},
        'q2': {'1': 'q2 1 R', 'X': 'q2 X R', '*': 'q3 * R'},
        'q3': {'Y': 'q3 Y R', '1': 'q4 Y L', '_': 'q6 _ L'},
        'q4': {'Y': 'q4 Y L', '*': 'q5 * L'},
        'q5': {'1': 'q5 1 L', 'X': 'q5 X L', '_': 'q1 _ R'},
        'q6': {'Y': 'q6 _ L', '*': 'q7 * L'},
        'q7': {'X': 'q7 1 L', '1': 'q7 1 L', '_': 'q0 _ R'},
        'q8': {'Y': 'q8 Y R', '1': 'q9 1 L', '_': 'q9 _ L'},
        'q9': {'Y': 'q9 1 L', '*': 'q10 * L'},
        'q10': {'X': 'q10 _ L', '_': 'q0 _ R'},
    }),
    '7': make_program({
        'q1': {'1': 'q1 1 R', '_': 'q2 # R'},
        'q2': {'_': 'q3 1 L'},
        'q3': {'#': 'q3 # L', '1': 'q3 1 L', 'X': 'q3 X L', '_': 'q4 _ R'},
        'q4': {'X': 'q4 X R', '1': 'q5 X R', '#': 'q13 # L'},
        'q5': {'1': 'q5 1 R', 'X': 'q5 X R', '#': 'q6 # R'},
        'q6': {'A': 'q6 A R', '1': 'q7 A R', 'B': 'q10 B L'},
        'q7': {'1': 'q7 1 R', 'A': 'q7 A R', 'B': 'q7 B R', '_': 'q8 B L'},
        'q8': {'1': 'q8 1 L', 'A': 'q8 A L', 'B': 'q8 B L', '#': 'q6 # R'},
        'q10': {'A': 'q10 A L', '#': 'q11 # R'},
        'q11': {'A': 'q11 1 R', 'B': 'q11 1 R', '_': 'q12 _ L'},
        'q12': {'1': 'q12 1 L', '#': 'q3 # L'},
        'q13': {'X': 'q13 _ L', '_': 'q14 _ R'},
        'q14': {'_': 'q14 _ R', '#': 'q0 _ R'},
    }),
}


def word_of(result):
    tape = result['tape']
    if not tape:
        return ''
    return ''.join(tape.get(index, BLANK) for index in range(min(tape), max(tape) + 1))


def check_all():
    ROOT.mkdir(exist_ok=True)
    checks = []
    examples = [('1', '1111111', 4), ('2', '011', 1), ('3', '1_111__1111', 1),
                ('4', '1111*1111', 1), ('5', '111111', 1), ('6', '11*1111', 1)]
    results = {}
    for number, word, head in examples:
        result = run_machine(PROGRAMS[number], word, head, limit=30 if number in ('4', '5') else 1000000)
        results[number] = result
        checks.append({'task': number, 'input': word, 'output': word_of(result),
                       'steps': result['steps'], 'head': result['head']})
        with (ROOT / f'trace-{number}.csv').open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.writer(stream, delimiter=';')
            writer.writerow(['step', 'state', 'head', 'read', 'left_cell', 'tape'])
            writer.writerows(result['trace'])
    assert word_of(results['1']) == '11111111'
    assert word_of(results['2']) == '1011'
    assert results['4']['state'] == 'q3' and results['4']['head'] == -29
    assert results['5']['state'] == 'q2' and results['5']['head'] == 31
    assert results['6']['tape'] == {3: '*', 4: '1', 5: '1', 6: '1', 7: '1'}
    for left in range(1, 13):
        for right in range(1, 13):
            result = run_machine(PROGRAMS['6'], '1' * left + '*' + '1' * right, capture=False)
            expected = {left + 1: '*'}
            positions = range(1, left + 1) if left > right else range(left + 2, left + right + 2)
            expected.update({position: '1' for position in positions})
            assert result['tape'] == expected
    for value in range(9):
        result = run_machine(PROGRAMS['7'], '1' * value, capture=value == 3)
        assert word_of(result) == '1' * (2 ** value)
        assert result['head'] == min(result['tape'])
        checks.append({'task': '7', 'x': value, 'length': len(result['tape']), 'steps': result['steps']})
        if value == 3:
            results['7'] = result
            with (ROOT / 'trace-7.csv').open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.writer(stream, delimiter=';')
                writer.writerow(['step', 'state', 'head', 'read', 'left_cell', 'tape'])
                writer.writerows(result['trace'])
    assert all(row[1] == 'q2' and row[3] == '_' for row in results['5']['trace'][7:])
    checks.append({'task': '4', 'proof': 'После первого шага q3 на ячейке 0; на всех ячейках <= 0 пусто; команда q3,_ -> q3,_,L'})
    checks.append({'task': '6', 'tested_pairs': 144, 'condition': '1 <= m,n <= 12; при равенстве сохраняется правый блок'})
    (ROOT / 'checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding='utf-8')
    return results, checks


if __name__ == '__main__':
    results, checks = check_all()
    for check in checks:
        print(json.dumps(check, ensure_ascii=False))
