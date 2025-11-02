from customtkinter import *
import time
# from PIL import Image

class MainWindow(CTk):
    MENU_MAX_WIDTH = 200
    ANIM_DURATION_MS = 260
    PADDING = 5

    def __init__(self):
        super().__init__()
        self.geometry('700x600')
        # img = CTkImage(light_image=Image.open("img/heat.png"), size=(24, 24))
        # Коробка для меню. Початкова ширина = 0 (схована)
        self.frame = CTkFrame(self, width=0, height=self.winfo_height())
        self.frame.pack_propagate(False)  # щоб віджети не змінювали розмір frame
        self.frame.place(x=0, y=0)
        # Кнопка, що відкриває/закриває меню
        self.btn = CTkButton(self, text='➡️', command=self.toggle_menu, width=30, height=30)
        self.btn.place(x=0, y=0)
        # Напис
        self.label = CTkLabel(self.frame, text='Your name', text_color="green", font=("Sitka Banner", 20, "bold"))
        self.label.pack(pady=20)
        self.entry = CTkEntry(self.frame)
        self.entry.pack()
        # Поле чату і введення
        self.chat_text = CTkTextbox(self, state='disable')
        self.chat_text.place(x=0, y=30)

        self.message_input = CTkEntry(self, placeholder_text='Введіть повідомлення:')
        self.message_input.place(x=0, y=250)
        self.send_button = CTkButton(self, text='➡️', width=40, height=30)
        self.send_button.place(x=200, y=250)
        # Спадне меню для вибору теми (темна/світла)
        self.label_theme = CTkOptionMenu(self.frame, values=['Світла', 'Темна'], command=self.change_theme)
        self.label_theme.pack(side='bottom', pady=20)
        self.theme = None  # змінна для зберігання поточної теми
        # Стани
        self.is_menu_open = False
        self.anim_job = None
        # Запускаємо адаптивний інтерфейс
        self.after(10, self.adaptive_ui)

    # --- ЗМІНА ТЕМИ ---
    @staticmethod
    def change_theme(value):
        if value == 'Темна':
            set_appearance_mode('dark')  # встановлюємо темну тему
        else:
            set_appearance_mode('light')  # встановлюємо світлу тему

    def toggle_menu(self):
        # Визначаємо кінцеву ширину: або повністю відкрити, або закрити
        target = self.MENU_MAX_WIDTH if not self.is_menu_open else 0
        # Якщо вже є запланована анімація, скасовуємо її
        if self.anim_job is not None:
            self.after_cancel(self.anim_job)
            self.anim_job = None
        # Беремо стартову ширину і час старту
        self.update_idletasks()
        start_width = self.frame.winfo_width()
        start_time = time.time()
        duration = self.ANIM_DURATION_MS / 1000.0
        def ease(t):     # Простенька easing-функція, потрібна для плавності анімації
            if t < 0.5:    # t від 0 до 1
                return 2 * t * t
            return -1 + (4 - 2 * t) * t
        def step():    # Одна функція-крок, яка оновлює ширину
            nonlocal start_width, target, start_time, duration
            now = time.time()
            elapsed = now - start_time
            t = min(1.0, max(0.0, elapsed / duration))
            eased = ease(t)
            new_w = int(start_width + (target - start_width) * eased)
            # Ставимо ширину меню
            self.frame.configure(width=new_w)
            # Кнопка має залишатися на краю меню
            btn_w = self.btn.winfo_reqwidth()
            self.btn.place(x=max(0, new_w - btn_w), y=0)
            if new_w > 24:                # Змінюємо стрілку для наочності
                self.btn.configure(text='⬅️')
            else:
                self.btn.configure(text='➡️')
            if t < 1.0:
                self.anim_job = self.after(16, step)  # повторюємо приблизно через 16 ms (~60 кадрів)
            else:
                self.anim_job = None
                self.frame.configure(width=target)
                if target == 0:
                    self.btn.place(x=0, y=0)
                    self.btn.configure(text='➡️')
                else:
                    self.btn.place(x=target - self.btn.winfo_reqwidth(), y=0)
                    self.btn.configure(text='⬅️')
        # Пуск першого кроку
        step()
        # Міняємо логічний стан
        self.is_menu_open = not self.is_menu_open

    def adaptive_ui(self):
        # Підганяємо інтерфейс до розміру вікна
        self.update_idletasks()
        menu_width = self.frame.winfo_width()
        win_width = self.winfo_width()
        win_height = self.winfo_height()
        send_width = self.send_button.winfo_reqwidth()
        input_height = self.message_input.winfo_reqheight()
        btn_height = self.send_button.winfo_reqheight()

        # Оновлюємо висоту меню, щоб відповідала висоті вікна
        self.frame.configure(height=win_height)

        self.chat_text.configure(width=max(10, win_width - menu_width), height=max(10, win_height - input_height - 40))
        self.chat_text.place(x=menu_width, y=30)

        self.message_input.configure(width=max(10, win_width - menu_width - send_width))
        self.message_input.place(x=menu_width + self.PADDING, y=win_height - input_height - self.PADDING)

        self.send_button.place(x=win_width - send_width - self.PADDING, y=win_height - btn_height - self.PADDING)

        self.after(50, self.adaptive_ui)


# Створюємо та запускаємо головне вікно програми
win = MainWindow()
win.mainloop()
