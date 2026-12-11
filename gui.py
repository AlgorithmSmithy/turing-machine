import tkinter as tk
from tkinter import ttk
from engine import Machine
from machines import PROGRAMS

EXAMPLES = [
    ('1 · Дописать единицу', '1', '1111111', 4),
    ('2 · Преобразовать 011 в 1011', '2', '011', 1),
    ('3 · Машина с семью состояниями', '3', '1_111__1111', 1),
    ('4 · Бесконечное движение влево', '4', '1111*1111', 1),
    ('5 · Бесконечное движение вправо', '5', '111111', 1),
    ('6 · Выбрать больший блок', '6', '11*1111', 1),
    ('7 · Вычислить 2ˣ', '7', '111', 1),
]


class TuringApp:
    def __init__(self, root):
        self.root = root
        root.title('Машина Тьюринга · AlgorithmSmithy')
        root.geometry('1100x780')
        root.minsize(900, 680)
        self.timer = None
        self.running = False
        self.machine = None
        self.view_center = None
        self.loaded = None
        self.command_rows = {}
        self.example = tk.StringVar(value=EXAMPLES[0][0])
        self.word = tk.StringVar()
        self.head = tk.StringVar()
        self.speed = tk.IntVar(value=250)
        self.status = tk.StringVar()
        self.summary = tk.StringVar()
        self.next_command = tk.StringVar()
        self.result = tk.StringVar()
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('.', font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 22, 'bold'))
        style.configure('Value.TLabel', font=('Segoe UI', 13, 'bold'))
        style.configure('Treeview', rowheight=27)
        shell = ttk.Frame(root, padding=22)
        shell.pack(fill='both', expand=True)
        ttk.Label(shell, text='Машина Тьюринга', style='Title.TLabel').pack(anchor='w')
        ttk.Label(shell, text='Выберите программу, загрузите слово и наблюдайте каждый переход.').pack(anchor='w', pady=(3, 18))
        setup = ttk.Frame(shell)
        setup.pack(fill='x')
        ttk.Label(setup, text='Программа').grid(row=0, column=0, sticky='w')
        chooser = ttk.Combobox(setup, textvariable=self.example, values=[item[0] for item in EXAMPLES], state='readonly', width=40)
        chooser.grid(row=1, column=0, sticky='ew', padx=(0, 14), pady=5)
        chooser.bind('<<ComboboxSelected>>', self.choose_example)
        ttk.Label(setup, text='Начальное слово').grid(row=0, column=1, sticky='w')
        self.word_entry = ttk.Entry(setup, textvariable=self.word, width=30)
        self.word_entry.grid(row=1, column=1, sticky='ew', padx=(0, 14))
        ttk.Label(setup, text='Ячейка головки').grid(row=0, column=2, sticky='w')
        ttk.Entry(setup, textvariable=self.head, width=9).grid(row=1, column=2, padx=(0, 14))
        ttk.Button(setup, text='Загрузить', command=self.load).grid(row=1, column=3)
        setup.columnconfigure(1, weight=1)
        ttk.Label(shell, text='Пустая ячейка: _  ·  цифра 0 — отдельный символ  ·  нумерация с 1, отрицательные ячейки допустимы').pack(anchor='w', pady=(3, 14))
        ttk.Label(shell, textvariable=self.summary, style='Value.TLabel').pack(anchor='w')
        self.canvas = tk.Canvas(shell, height=150, background='#101b2c', highlightthickness=0)
        self.canvas.pack(fill='x', pady=(10, 8))
        self.canvas.bind('<Configure>', self.draw_tape)
        navigation = ttk.Frame(shell)
        navigation.pack(fill='x')
        ttk.Button(navigation, text='← Лента', command=self.pan_left).pack(side='left')
        ttk.Button(navigation, text='К головке', command=self.follow_head).pack(side='left', padx=6)
        ttk.Button(navigation, text='Лента →', command=self.pan_right).pack(side='left')
        ttk.Label(navigation, textvariable=self.next_command).pack(side='right')
        controls = ttk.Frame(shell)
        controls.pack(fill='x', pady=14)
        self.step_button = ttk.Button(controls, text='Шаг →', command=self.step)
        self.step_button.pack(side='left')
        self.run_button = ttk.Button(controls, text='▶ Выполнять', command=self.start)
        self.run_button.pack(side='left', padx=7)
        self.pause_button = ttk.Button(controls, text='Пауза', command=self.pause)
        self.pause_button.pack(side='left')
        ttk.Button(controls, text='Сначала', command=self.reset).pack(side='left', padx=7)
        ttk.Label(controls, text='Задержка, мс').pack(side='left', padx=(18, 5))
        ttk.Spinbox(controls, from_=50, to=2000, increment=50, textvariable=self.speed, width=7).pack(side='left')
        ttk.Label(shell, textvariable=self.status, wraplength=1000).pack(anchor='w', pady=(0, 5))
        ttk.Label(shell, textvariable=self.result, wraplength=1000).pack(anchor='w', pady=(0, 12))
        ttk.Label(shell, text='Таблица переходов · выделена следующая команда', style='Value.TLabel').pack(anchor='w', pady=(0, 7))
        table_frame = ttk.Frame(shell)
        table_frame.pack(fill='both', expand=True)
        self.table = ttk.Treeview(table_frame, columns=('state', 'read', 'next', 'write', 'move'), show='headings', height=7, selectmode='browse')
        for column, title in zip(self.table['columns'], ('Состояние', 'Читаем', 'Новое состояние', 'Записываем', 'Движение')):
            self.table.heading(column, text=title)
            self.table.column(column, width=140, anchor='center')
        scrollbar = ttk.Scrollbar(table_frame, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        root.protocol('WM_DELETE_WINDOW', self.close)
        root.bind('<F10>', self.key_step)
        self.choose_example()

    def key_step(self, event):
        self.step()

    def choose_example(self, event=None):
        self.pause()
        example = next(item for item in EXAMPLES if item[0] == self.example.get())
        self.word.set(example[2])
        self.head.set(str(example[3]))
        self.load()

    def load(self):
        self.pause()
        number = next(item[1] for item in EXAMPLES if item[0] == self.example.get())
        program = PROGRAMS[number]
        try:
            head = int(self.head.get())
        except ValueError:
            self.status.set('Введите целый номер ячейки головки.')
            return False
        word = self.word.get()
        symbols = {'_'}
        for (state, symbol), (next_state, written, direction) in program.items():
            symbols.update((symbol, written))
        if any(symbol not in symbols for symbol in word):
            self.status.set('В слове есть недопустимые символы. Алфавит: ' + ', '.join(sorted(symbols)))
            return False
        self.loaded = (program, word, head)
        self.machine = Machine(program, word, head)
        self.view_center = None
        self.table.delete(*self.table.get_children())
        self.command_rows = {}
        for key in sorted(program, key=lambda item: (int(item[0][1:]), item[1])):
            next_state, written, direction = program[key]
            row = self.table.insert('', 'end', values=(key[0], key[1], next_state, written, {'L': '← влево', 'R': 'вправо →', 'S': 'на месте'}[direction]))
            self.command_rows[key] = row
        self.status.set('Готово. «Шаг» выполняет ровно одну команду; F10 — тот же шаг.')
        self.refresh()
        return True

    def reset(self):
        self.pause()
        if self.loaded is None:
            return
        program, word, head = self.loaded
        self.machine = Machine(program, word, head)
        self.view_center = None
        self.status.set('Возвращено исходное состояние загруженного слова.')
        self.refresh()

    def step(self):
        if self.running or self.machine is None or self.machine.halted:
            return
        self.advance()

    def advance(self):
        try:
            self.machine.step()
        except ValueError as error:
            self.pause()
            self.status.set(str(error) + '. Загрузите другое слово или начните сначала.')
            self.refresh()
            return False
        self.view_center = None
        if self.machine.halted:
            self.pause()
            self.status.set('Машина остановилась в q0. Итоговое содержимое ленты показано ниже.')
        else:
            self.status.set('Команда выполнена. Выделена следующая команда.')
        self.refresh()
        return not self.machine.halted

    def start(self):
        if self.running or self.machine is None or self.machine.halted:
            return
        try:
            delay = int(self.speed.get())
            if not 50 <= delay <= 2000:
                raise ValueError
        except (ValueError, tk.TclError):
            self.status.set('Задержка должна быть целым числом от 50 до 2000 мс.')
            return
        self.delay = delay
        self.run_until = self.machine.steps + 10000
        self.running = True
        self.refresh()
        self.timer = self.root.after(self.delay, self.tick)

    def tick(self):
        self.timer = None
        if not self.running:
            return
        if not self.advance():
            return
        if self.machine.steps >= self.run_until:
            self.pause()
            self.status.set('Пауза после 10 000 команд. Это не доказывает зацикливание; можно продолжить.')
            return
        self.timer = self.root.after(self.delay, self.tick)

    def pause(self):
        self.running = False
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        if self.machine is not None:
            self.refresh()

    def refresh(self):
        machine = self.machine
        self.summary.set(f'Состояние: {machine.state}     Шагов: {machine.steps}     Головка: {machine.head}     Читаем: {machine.symbol}')
        command = machine.program.get((machine.state, machine.symbol))
        if machine.halted:
            self.next_command.set('q0 · остановка')
        elif command is None:
            self.next_command.set('Для этой пары нет команды')
        else:
            self.next_command.set(f'{machine.state}, {machine.symbol} → {command[0]}, {command[1]}, {command[2]}')
        selection = self.table.selection()
        if selection:
            self.table.selection_remove(*selection)
        row = self.command_rows.get((machine.state, machine.symbol))
        if row is not None and not machine.halted:
            self.table.selection_set(row)
            self.table.see(row)
        can_step = not self.running and not machine.halted and command is not None
        self.step_button.configure(state='normal' if can_step else 'disabled')
        self.run_button.configure(state='normal' if can_step else 'disabled')
        self.pause_button.configure(state='normal' if self.running else 'disabled')
        if machine.tape:
            left, right = min(machine.tape), max(machine.tape)
            end = min(right + 1, left + 90)
            word = ''.join(machine.tape.get(index, '_') for index in range(left, end))
            suffix = '…' if end <= right else ''
            self.result.set(f'Лента от ячейки {left}: {word}{suffix}   ·   непустых ячеек: {len(machine.tape)}')
        else:
            self.result.set('Лента пуста.')
        self.draw_tape()

    def draw_tape(self, event=None):
        self.canvas.delete('all')
        if self.machine is None:
            return
        width = self.canvas.winfo_width()
        cell_width = 56
        count = max(3, width // cell_width - 1)
        center = self.machine.head if self.view_center is None else self.view_center
        first = center - count // 2
        offset = (width - count * cell_width) / 2
        for index in range(count):
            position = first + index
            x = offset + index * cell_width
            active = position == self.machine.head
            fill = '#126d77' if active else '#1c2b42'
            self.canvas.create_rectangle(x, 48, x + cell_width - 3, 105, fill=fill, outline='#61e1dc' if active else '#344963', width=2 if active else 1)
            self.canvas.create_text(x + 26, 76, text=self.machine.tape.get(position, '_'), fill='white', font=('Consolas', 21))
            self.canvas.create_text(x + 26, 124, text=str(position), fill='#b9c9dd', font=('Segoe UI', 10))
            if active:
                self.canvas.create_text(x + 26, 25, text='▼ ' + self.machine.state, fill='#7df3e3', font=('Segoe UI', 11, 'bold'))

    def pan(self, offset):
        if self.view_center is None:
            self.view_center = self.machine.head
        self.view_center += offset
        self.draw_tape()

    def pan_left(self):
        self.pan(-5)

    def pan_right(self):
        self.pan(5)

    def follow_head(self):
        self.view_center = None
        self.draw_tape()

    def close(self):
        self.pause()
        self.root.destroy()


def main():
    root = tk.Tk()
    TuringApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
