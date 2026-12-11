class Machine:
    def __init__(self, program, word, head=1, initial='q1'):
        self.program = program
        self.tape = {index: symbol for index, symbol in enumerate(word, 1) if symbol != '_'}
        self.head = head
        self.state = initial
        self.steps = 0

    @property
    def halted(self):
        return self.state == 'q0'

    @property
    def symbol(self):
        return self.tape.get(self.head, '_')

    def step(self):
        if self.halted:
            return False
        command = self.program.get((self.state, self.symbol))
        if command is None:
            raise ValueError(f'Нет команды: {self.state}, {self.symbol}, шаг {self.steps}')
        next_state, written, direction = command
        if direction not in ('L', 'R', 'S') or len(written) != 1:
            raise ValueError('Некорректная команда машины')
        movement = {'L': -1, 'R': 1, 'S': 0}[direction]
        if written == '_':
            self.tape.pop(self.head, None)
        else:
            self.tape[self.head] = written
        self.head += movement
        self.state = next_state
        self.steps += 1
        return True
