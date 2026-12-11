import unittest
from engine import Machine
from machines import PROGRAMS, run_machine


class MachineTests(unittest.TestCase):
    def test_one_step_writes_moves_and_changes_state(self):
        machine = Machine(PROGRAMS['2'], '011')
        self.assertTrue(machine.step())
        self.assertEqual((machine.state, machine.head, machine.steps), ('q2', 2, 1))
        self.assertEqual(machine.tape, {1: '1', 2: '1', 3: '1'})

    def test_stop_does_not_execute_another_step(self):
        machine = Machine(PROGRAMS['1'], '')
        machine.step()
        self.assertTrue(machine.halted)
        self.assertFalse(machine.step())
        self.assertEqual((machine.head, machine.steps, machine.tape), (1, 1, {1: '1'}))

    def test_missing_command_leaves_configuration_unchanged(self):
        machine = Machine(PROGRAMS['2'], '1')
        with self.assertRaises(ValueError):
            machine.step()
        self.assertEqual((machine.state, machine.head, machine.steps, machine.tape), ('q1', 1, 0, {1: '1'}))

    def test_left_movement_uses_negative_cells(self):
        machine = Machine(PROGRAMS['4'], '1111*1111')
        for index in range(5):
            machine.step()
        self.assertEqual((machine.head, machine.state), (-4, 'q3'))
        self.assertNotIn(1, machine.tape)

    def test_limit_is_not_halt(self):
        result = run_machine(PROGRAMS['5'], '111111', limit=20)
        self.assertTrue(result['limit_reached'])
        self.assertEqual((result['steps'], result['state'], result['head']), (20, 'q2', 21))

    def test_step_and_console_have_identical_configurations(self):
        for number, word, head in [('1', '1111111', 4), ('2', '011', 1), ('6', '11*1111', 1), ('7', '111', 1)]:
            with self.subTest(program=number):
                result = run_machine(PROGRAMS[number], word, head)
                machine = Machine(PROGRAMS[number], word, head)
                for step, state, position, symbol, left, visible in result['trace']:
                    self.assertEqual((machine.steps, machine.state, machine.head, machine.symbol), (step, state, position, symbol))
                    self.assertEqual(''.join(machine.tape.get(index, '_') for index in range(left, left + len(visible))), visible)
                    machine.step()
                self.assertEqual(machine.tape, result['tape'])


if __name__ == '__main__':
    unittest.main()
