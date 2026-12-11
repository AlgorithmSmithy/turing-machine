import tkinter as tk
import unittest
from gui import TuringApp, EXAMPLES


class GuiTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.app = TuringApp(self.root)
        self.root.update()

    def tearDown(self):
        self.app.close()

    def test_step_halt_and_reset(self):
        self.assertEqual(self.app.machine.head, 4)
        for index in range(5):
            self.app.step_button.invoke()
        self.assertTrue(self.app.machine.halted)
        self.assertEqual(self.app.machine.tape, {index: '1' for index in range(1, 9)})
        self.assertEqual(str(self.app.step_button['state']), 'disabled')
        self.app.reset()
        self.assertEqual((self.app.machine.head, self.app.machine.steps), (4, 0))
        self.assertNotIn(8, self.app.machine.tape)

    def test_invalid_input_preserves_machine(self):
        machine = self.app.machine
        self.app.head.set('ошибка')
        self.assertFalse(self.app.load())
        self.assertIs(self.app.machine, machine)
        self.app.head.set('1')
        self.app.word.set('invalid')
        self.assertFalse(self.app.load())
        self.assertIs(self.app.machine, machine)

    def test_change_example_cancels_pending_step(self):
        self.app.speed.set(50)
        self.app.start()
        self.app.example.set(EXAMPLES[1][0])
        self.app.choose_example()
        self.root.after(100, self.root.quit)
        self.root.mainloop()
        self.assertEqual(self.app.machine.steps, 0)
        self.assertFalse(self.app.running)
        self.assertEqual(self.app.machine.tape, {1: '0', 2: '1', 3: '1'})

    def test_autorun_and_pause(self):
        self.app.speed.set(50)
        self.app.start()
        self.root.after(130, self.root.quit)
        self.root.mainloop()
        self.app.pause()
        steps = self.app.machine.steps
        self.assertGreaterEqual(steps, 1)
        self.assertIsNone(self.app.timer)
        self.root.after(100, self.root.quit)
        self.root.mainloop()
        self.assertEqual(self.app.machine.steps, steps)

    def test_missing_transition_disables_execution(self):
        self.app.example.set(EXAMPLES[1][0])
        self.app.choose_example()
        self.app.word.set('1')
        self.app.load()
        self.assertIn('нет команды', self.app.next_command.get())
        self.assertEqual(str(self.app.step_button['state']), 'disabled')


if __name__ == '__main__':
    unittest.main()
