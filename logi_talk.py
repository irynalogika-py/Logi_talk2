from customtkinter import *

class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')  # встановлюємо розміри головного вікна

        # --- БОКОВЕ МЕНЮ ---
        self.frame = CTkFrame(self, width=200, height=self.winfo_height())  # контейнер для меню
        self.frame.pack_propagate(False)  # щоб віджети не змінювали розмір frame
        self.frame.configure(width=0)  # початково меню приховане (ширина 0)
        self.frame.place(x=0, y=0)
        self.is_show_menu = False  # стан меню (відкрите/закрите)
        self.frame_width = 0  # поточна ширина меню

        # кнопка для відкриття/закриття меню
        self.btn = CTkButton(self, text='▶', command=self.toggle_show_menu, width=30)
        self.btn.place(x=0, y=0)
        self.menu_show_speed = 20  # крок анімації (на скільки пікселів змінювати ширину)

        # віджети всередині меню
        self.label = CTkLabel(self.frame, text='Ваше Ім`я')
        self.label.pack(pady=30)

        self.entry = CTkEntry(self.frame)
        self.entry.pack()

        # спадне меню для вибору теми (темна/світла)
        self.label_theme = CTkOptionMenu(self.frame, values=['Темна', 'Світла'], command=self.change_theme)
        self.label_theme.pack(side='bottom', pady=20)
        self.theme = None  # змінна для зберігання поточної теми (не використовується в коді)

        # --- ОСНОВНЕ ПОЛЕ ЧАТУ ---
        self.chat_text = CTkTextbox(self, state='disable')  # область для тексту (неактивна для вводу)
        self.chat_text.place(x=0, y=30)  # розміщення текстової області з відступом зверху для кнопки меню

        # поле для введення повідомлення
        self.message_input = CTkEntry(self, placeholder_text='Введіть повідомлення:')
        self.message_input.place(x=0, y=250)  # початкове розміщення поля вводу внизу вікна

        # кнопка для відправлення повідомлення
        self.send_button = CTkButton(self, text='▶', width=40, height=30)
        self.send_button.place(x=200, y=250)  # початкове розміщення кнопки відправки

        # запускаємо "адаптивний" метод для автоматичної підгонки елементів
        self.adaptive_ui()

    # --- ВІДКРИТТЯ/ЗАКРИТТЯ МЕНЮ ---
    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.close_menu()  # запускаємо анімацію закриття
        else:
            self.is_show_menu = True
            self.show_menu()  # запускаємо анімацію відкриття

    def show_menu(self):
        if self.frame_width < 200:
            self.frame_width = min(200, self.frame_width + self.menu_show_speed)  # збільшуємо ширину меню
            self.frame.configure(width=self.frame_width, height=self.winfo_height())  # оновлюємо розміри меню
            if self.frame_width >= 30:
                self.btn.configure(text='◀', width=self.frame_width)  # змінюємо текст кнопки на стрілку вліво

            if self.frame_width < 200:
                self.after(20, lambda: self.show_menu())  # продовжуємо анімацію через 20 мс

    def close_menu(self):
        if self.frame_width > 0:
            self.frame_width -= self.menu_show_speed  # зменшуємо ширину меню
            if self.frame_width < 0:
                self.frame_width = 0  # щоб не піти у від’ємні значення
            self.frame.configure(width=self.frame_width)  # оновлюємо ширину меню

            if self.frame_width >= 30:
                self.btn.configure(width=self.frame_width, text='▶')  # змінюємо текст кнопки на стрілку вправо

            # продовжуємо тільки поки ширина понад 0
            self.after(20, self.close_menu)  # продовжуємо анімацію через 20 мс

    # --- ЗМІНА ТЕМИ ---
    def change_theme(self, value):
        if value == 'Темна':
            set_appearance_mode('dark')  # встановлюємо темну тему
        else:
            set_appearance_mode('light')  # встановлюємо світлу тему

    # --- АДАПТИВНИЙ ІНТЕРФЕЙС ---
    def adaptive_ui(self):
        # переконаємось, що геометрія оновилась
        self.update_idletasks()

        # підганяємо розміри чату під ширину/висоту вікна
        self.chat_text.configure(
            width=self.winfo_width() - self.frame.winfo_width(),  # ширина чату = ширина вікна - ширина меню
            height=self.winfo_height() - self.message_input.winfo_height() - 30  # висота чату = висота вікна - висота поля вводу - відступ
        )
        self.chat_text.place(x=self.frame.winfo_width() - 1)  # розміщуємо чат праворуч від меню

        # розміщуємо поле вводу з урахуванням бокового меню та кнопки
        self.message_input.configure(
            width=self.winfo_width() - self.frame.winfo_width() - self.send_button.winfo_width()  # ширина поля = ширина вікна - меню - кнопка
        )
        self.message_input.place(
            x=self.frame.winfo_width(),  # розміщуємо поле праворуч від меню
            y=self.winfo_height() - self.send_button.winfo_height()  # розміщуємо поле внизу
        )

        # кнопка відправки завжди в правому нижньому кутку
        self.send_button.place(
            x=self.winfo_width() - self.send_button.winfo_width(),  # розміщуємо кнопку в правому куті
            y=self.winfo_height() - self.send_button.winfo_height()  # розміщуємо кнопку внизу
        )

        # викликати цей метод знову через 20 мс, щоб підлаштовуватись під зміну розмірів
        self.after(50, self.adaptive_ui)

# Створюємо та запускаємо головне вікно програми
win = MainWindow()
win.mainloop()