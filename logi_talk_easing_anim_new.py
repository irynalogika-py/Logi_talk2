import threading  # Для запуску фонової нитки, щоб приймати повідомлення
from multiprocessing.reduction import sendfds
from socket import *  # Для мережевого з'єднання
from customtkinter import *  # Бібліотека для красивого інтерфейсу
import time  # Для вимірювання часу під час анімації


class MainWindow(CTk):
    # Налаштування інтерфейсу: максимальна ширина меню, тривалість анімації і відступи
    MENU_MAX_WIDTH = 200
    ANIM_DURATION_MS = 260
    PADDING = 5

    def __init__(self):
        super().__init__()
        self.geometry('700x600')  # Початковий розмір вікна

        # Коробка для меню. Початкова ширина = 0 (схована)
        self.frame = CTkFrame(self, width=0, height=self.winfo_height())
        self.frame.pack_propagate(False)  # Щоб віджети не змінювали розмір frame
        self.frame.place(x=0, y=0)

        # Кнопка, що відкриває/закриває меню
        self.btn = CTkButton(self, text='➡️', command=self.toggle_menu, width=30, height=30)
        self.btn.place(x=0, y=0)

        # Трохи вмісту в меню, щоб було видно різницю
        self.label = CTkLabel(self.frame, text='Your name ', text_color="green", font=("Sitka Banner", 20, "bold"))
        self.label.pack(pady=20)

        self.entry = CTkEntry(self.frame)
        self.entry.pack()

        # Поле чату (вимкнене для редагування вручну) і поле введення повідомлення
        self.chat_text = CTkTextbox(self, state='disable')
        self.chat_text.place(x=0, y=30)

        self.message_input = CTkEntry(self, placeholder_text='Введіть повідомлення:')
        self.message_input.place(x=0, y=250)

        self.send_button = CTkButton(self, text='▶', width=40, height=30, command=self.send_message)
        self.send_button.place(x=200, y=250)

        # спадне меню для вибору теми (темна/світла)
        self.label_theme = CTkOptionMenu(self.frame, values=['Світла', 'Темна'], command=self.change_theme)
        self.label_theme.pack(side='bottom', pady=20)
        self.theme = None  # змінна для зберігання поточної теми
        # Ім'я користувача за замовчуванням
        self.username = 'Anonim'
        try:  # Намагаємось підключитися до сервера
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('0.tcp.eu.ngrok.io', 13901))
            hello = f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            # Запускаємо нитку, що читає повідомлення від сервера
            threading.Thread(target=self.receive_message, daemon=True).start()
        except Exception as e:
            # Якщо не вдалось підключитись, показуємо повідомлення в чаті
            self.add_message(f"Не вдалося підключитися до сервера: {e}")

        # Стани: чи відкрите меню і який зараз запущений job (анімація)
        self.is_menu_open = False
        self.anim_job = None

        # Запускаємо адаптивне оновлення інтерфейсу (підганяє розміри)
        self.after(10, self.adaptive_ui)

    # --- ЗМІНА ТЕМИ ---
    @staticmethod
    def change_theme(value):
        # Проста зміна між темами: якщо "Темна" — ставимо dark, інакше light
        if value == 'Темна':
            set_appearance_mode('dark')  # встановлюємо темну тему
        else:
            set_appearance_mode('light')  # встановлюємо світлу тему

    def toggle_menu(self):
        # Визначаємо кінцеву ширину: або повністю відкрити, або закрити
        target = self.MENU_MAX_WIDTH if not self.is_menu_open else 0

        # Якщо вже є запланована анімація, скасовуємо її (щоб не було конфліктів)
        if self.anim_job is not None:
            self.after_cancel(self.anim_job)
            self.anim_job = None

        # Беремо стартову ширину і час старту анімації
        self.update_idletasks()
        start_width = self.frame.winfo_width()
        start_time = time.time()
        duration = self.ANIM_DURATION_MS / 1000.0

        # Простенька easing-функція, потрібна для плавності анімації
        def ease(t):
            # t від 0 до 1 — ця функція робить рух "мякшим"
            if t < 0.5:
                return 2 * t * t
            return -1 + (4 - 2 * t) * t

        # Одна функція-крок, яка оновлює ширину
        def step():
            nonlocal start_width, target, start_time, duration
            now = time.time()
            elapsed = now - start_time
            t = min(1.0, max(0.0, elapsed / duration))
            eased = ease(t)
            new_w = int(start_width + (target - start_width) * eased)

            # Ставимо ширину меню
            self.frame.configure(width=new_w)

            # Кнопка має залишатися на краю меню: обчислюємо позицію
            btn_w = self.btn.winfo_reqwidth()
            self.btn.place(x=max(0, new_w - btn_w), y=0)

            # Змінюємо стрілку для наочності (щоб було зрозуміло, куди натиснути)
            if new_w > 24:
                self.btn.configure(text='⬅️')
            else:
                self.btn.configure(text='➡️')

            if t < 1.0:
                # якщо анімація ще не завершена, виконуємо наступний крок через ~16 ms
                self.anim_job = self.after(16, step)
            else:
                # кінець — ставимо остаточні значення
                self.anim_job = None
                self.frame.configure(width=target)
                if target == 0:
                    # якщо ховаємо меню — кнопка в лівому краю
                    self.btn.place(x=0, y=0)
                    self.btn.configure(text='➡️')
                else:
                    # якщо відкриваємо — кнопка на правому краю меню
                    self.btn.place(x=target - self.btn.winfo_reqwidth(), y=0)
                    self.btn.configure(text='⬅️')

        # Пуск першого кроку анімації
        step()
        # Міняємо логічний стан: відкрито/закрито
        self.is_menu_open = not self.is_menu_open

    def adaptive_ui(self):
        # Оновлюємо розміри і розташування елементів, щоб все підлаштовувалось під вікно
        self.update_idletasks()
        menu_width = self.frame.winfo_width()
        win_width = self.winfo_width()
        win_height = self.winfo_height()
        send_width = self.send_button.winfo_reqwidth()
        input_height = self.message_input.winfo_reqheight()
        send_height = self.send_button.winfo_reqheight()
        # Оновлюємо висоту меню, щоб відповідала висоті вікна
        self.frame.configure(height=win_height)
        # Поле чату займає простір справа від меню і зверху
        self.chat_text.configure(width=max(10, win_width - menu_width), height=max(10, win_height - input_height - 40))
        self.chat_text.place(x=menu_width, y=30)
        # Поле вводу повідомлення підлаштовується по ширині
        self.message_input.configure(width=max(10, win_width - menu_width - send_width))
        self.message_input.place(x=menu_width + self.PADDING, y=win_height - input_height - self.PADDING)
        # Кнопка "відправити" завжди у правому нижньому кутку
        self.send_button.place(x=win_width - send_width - self.PADDING, y=win_height - send_height - self.PADDING)
        # Викликаємо цю функцію через 50 мс знову — так інтерфейс постійно підганяється
        self.after(50, self.adaptive_ui)

    def add_message(self, text):
        # Додаємо рядок у поле чату (тимчасово дозволяємо редагування)
        self.chat_text.configure(state='normal')
        self.chat_text.insert(END, text + '\n')
        self.chat_text.configure(state='disable')

    def send_message(self):
        # Беремо текст з поля вводу і відправляємо на сервер
        message = self.message_input.get()
        if message:
            # Спершу додаємо своє повідомлення в локальний чат
            self.add_message(f"{self.username}: {message}")
            data = f"TEXT@{self.username}@{message}\n"
            try:
                # Відправляємо у сокет
                self.sock.sendall(data.encode())
            except:  # Якщо щось піде не так — нічого не робимо (можна додати повідомлення про помилку)
                pass
        # Очищаємо поле вводу
        self.message_input.delete(0, END)

    def receive_message(self):  # Ця функція працює у фоні і читає дані від сервера
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:  # З'єднання закрите
                    break
                buffer += chunk.decode()
                # Обробляємо рядки, які приходять із сервера (розділені \n)
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except:  # Якщо сталася помилка при читанні — виходимо з циклу
                break
        # Закриваємо сокет коли виходимо
        self.sock.close()

    def handle_line(self, line):
        # Обробляємо одну стрічку протоколу від сервера
        if not line:
            return
        # Розбиваємо по символу @ — за цим форматом приходять події
        parts = line.split("@", 3)
        msg_type = parts[0]

        if msg_type == "TEXT":
            # Повідомлення текстового типу: TEXT@автор@текст
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                self.add_message(f"{author}: {message}")
        elif msg_type == "IMAGE":
            # Повідомлення з зображенням: IMAGE@автор@ім'я_файлу@...
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                self.add_message(f"{author} надіслав(ла) зображення: {filename}")
        else:
            # Якщо формат невідомий — просто показуємо рядок як є
            self.add_message(line)


# Створюємо та запускаємо головне вікно програми
win = MainWindow()
win.mainloop()
