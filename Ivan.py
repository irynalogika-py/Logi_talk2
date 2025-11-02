import base64
import io
import os.path
import threading
from socket import *
from PIL import Image
from customtkinter import *
import time

HOST = '4.tcp.eu.ngrok.io'
PORT = 14201


class MainWindow(CTk):
    MENU_MAX_WIDTH = 200
    ANIM_DURATION_MS = 260
    PADDING = 5

    def __init__(self):
        super().__init__()
        self.geometry('700x600')
        self.title("Чат онлайн")

        self.frame = CTkFrame(self, width=0, height=self.winfo_height(), fg_color="darkgrey")
        self.frame.pack_propagate(False)
        self.frame.place(x=0, y=0)

        self.btn = CTkButton(self, text='➡️', command=self.toggle_menu, width=30, height=30)
        self.btn.place(x=0, y=0)

        self.label = CTkLabel(self.frame, text='Your name', text_color='green', font=("Sitka Banner", 20, "bold"))
        self.label.pack(pady=20)
        self.entry = CTkEntry(self.frame)
        self.entry.pack()

        self.save_button = CTkButton(self.frame, text="Save", command=self.save_name, font=("Sitka Banner", 22, "bold"))
        self.save_button.pack(pady=20)

        self.chat_field = CTkScrollableFrame(self)
        self.chat_field.place(x=0, y=0)

        self.message_entry = CTkEntry(self, placeholder_text='Введіть повідомлення')
        self.message_entry.place(x=0, y=250)

        self.send_button = CTkButton(self, text='➡️', width=40, height=30, command=self.send_message)
        self.send_button.place(x=200, y=250)

        # self.label_theme = CTkOptionMenu(self.frame, values=['Світла', 'Темна'], command=self.change_theme)
        # self.label_theme.pack(side='botton', pady=20)
        # self.theme = None

        self.open_img_button = CTkButton(self, text="📂", width=40, height=30, command=self.open_image,
                                         font=("Sitka Banner", 20, "bold"))
        self.open_img_button.place(x=0, y=0)

        self.username = 'Ivan'

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect((HOST, PORT))
            hello = f"TEXT@{self.username}@[SYSTEM]{self.username} приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.receive_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"Не вдалось підключитися до сервера: {e}")

        self.is_menu_open = False
        self.anim_job = None

        self.after(10, self.adaptive_ui)

    def toggle_menu(self):
        target = self.MENU_MAX_WIDTH if not self.is_menu_open else 0

        if self.anim_job is not None:
            self.after_cancel(self.anim_job)
            self.anim_job = None

        self.update_idletasks()
        start_width = self.frame.winfo_width()
        start_time = time.time()
        duration = self.ANIM_DURATION_MS / 1000.0

        def ease(t):
            if t < 0.5:
                return 2 * t * t
            return -1 + (4 - 2 * t) * t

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
        send_btn_width = self.send_button.winfo_reqwidth()
        send_btn_height = self.send_button.winfo_reqheight()
        open_img_width = self.open_img_button.winfo_reqwidth()
        open_img_height = self.open_img_button.winfo_reqheight()
        input_height = self.message_entry.winfo_reqheight()

        # Оновлюємо висоту меню, щоб відповідала висоті вікна
        self.frame.configure(height=win_height)

        # Поле чату займає простір справа від меню і зверху
        self.chat_field.configure(width=max(10, win_width - menu_width), height=max(10, win_height - input_height - 40))
        self.chat_field.place(x=menu_width, y=30)

        # Поле вводу повідомлення підлаштовується по ширині
        self.message_entry.configure(
            width=max(10, win_width - menu_width - send_btn_width - open_img_width - self.PADDING * 3))
        self.message_entry.place(x=menu_width + self.PADDING, y=win_height - input_height - self.PADDING)

        # Кнопка відкриття зображення
        self.open_img_button.place(x=win_width - send_btn_width - open_img_width - self.PADDING * 2,
                                   y=win_height - open_img_height - self.PADDING)

        # Кнопка відправлення
        self.send_button.place(x=win_width - send_btn_width - self.PADDING,
                               y=win_height - send_btn_height - self.PADDING)

        # Викликаємо цю функцію через 50 мс знову — так інтерфейс постійно підганяється
        self.after(50, self.adaptive_ui)

    def add_message(self, message, img=None):
        message_frame = CTkFrame(self.chat_field, fg_color="lightblue")
        message_frame.pack(pady=5, anchor='w')

        wrap_len_size = self.winfo_width() - self.frame.winfo_width() - 40

        if not img:
            CTkLabel(message_frame, text=message, text_color="black",
                     wraplength=wrap_len_size, justify='left').pack(padx=10, pady=5)
        else:
            CTkLabel(message_frame, text=message, wraplength=wrap_len_size, text_color='white', image=img,
                     compound='top', justify='left').pack(padx=10, pady=5)

    def send_message(self):

        message = self.message_entry.get()
        if message:
            self.add_message(f"{self.username}: {message}")
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.sendall(data.encode())
            except:
                pass

        self.message_entry.delete(0, END)

    def receive_message(self):
        # Ця функція працює у фоні і читає дані від сервера
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    # З'єднання закрите
                    break
                # Декодуємо частину (ігноруємо помилки декодування)
                buffer += chunk.decode('utf-8', errors='ignore')

                # Обробляємо рядки, які приходять із сервера (розділені \n)
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except:
                # Якщо сталася помилка при читанні — виходимо з циклу
                break
        # Закриваємо сокет коли виходимо
        self.sock.close()

    def handle_line(self, line):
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
                b64_img = parts[3]
                try:
                    # Декодуємо base64 у байти, створюємо PIL-зображення, потім CTkImage
                    img_data = base64.b64decode(b64_img)
                    pil_img = Image.open(io.BytesIO(img_data))
                    ctk_img = CTkImage(pil_img, size=(300, 300))
                    self.add_message(f"{author} надіслав(ла) зображення: {filename}", img=ctk_img)
                except Exception as e:
                    # Якщо щось пішло не так, показуємо помилку в інтерфейсі
                    self.add_message(f"Помилка відображення зображення: {e}")
        else:
            # Якщо формат невідомий — просто показуємо рядок як є
            self.add_message(line)

    def save_name(self):
        new_name = self.entry.get().strip()
        if new_name:
            self.username = new_name
            self.add_message(f"Your new nickname: {self.username}")

        self.entry.delete(0, END)

    def open_image(self):
        file_name = filedialog.askopenfilename()

        if not file_name:
            return
        try:
            with open(file_name, "rb") as f:
                raw = f.read()
            b64_data = base64.b64encode(raw).decode()
            short_name = os.path.basename(file_name)
            data = f"IMAGE@{self.username}@{short_name}@{b64_data}\n"
            self.sock.sendall(data.encode())
            self.add_message('', CTkImage(light_image=Image.open(file_name), size=(300, 300)))
        except Exception as e:
            self.add_message(f"Не вдалося надіслати зображення: {e}")



win = MainWindow()
win.mainloop()
