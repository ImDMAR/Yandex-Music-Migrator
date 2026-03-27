import os
import sys
import customtkinter as ctk
import webbrowser
import threading
import time
from tkinter import messagebox
from yandex_music import Client


def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath('.'), relative_path)


ctk.set_appearance_mode('dark')
ctk.set_default_color_theme('blue')


class YandexMusicTransferApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.iconbitmap(resource_path('ymm.ico'))

        self.title('Yandex Music Migrator')
        self.geometry('550x750')
        self.resizable(False, False)

        self.source_client = None
        self.dest_client = None

        self.tabview = ctk.CTkTabview(self, width=520, height=720)
        self.tabview.pack(padx=15, pady=10)

        self.tab_main = self.tabview.add('🚀 Перенос')
        self.tab_help = self.tabview.add('📖 Инструкция')

        self.setup_main_tab()
        self.setup_help_tab()

    def setup_main_tab(self):
        self.label_title = ctk.CTkLabel(self.tab_main, text='Перенос Яндекс Музыки', font=('Arial', 22, 'bold'))
        self.label_title.pack(pady=(10, 20))

        self.source_token_entry = ctk.CTkEntry(self.tab_main, placeholder_text='[Из старого] Токен аккаунта', width=400)
        self.source_token_entry.pack(pady=5)

        self.dest_token_entry = ctk.CTkEntry(self.tab_main, placeholder_text='[В новый] Токен аккаунта', width=400)
        self.dest_token_entry.pack(pady=5)

        self.btn_check = ctk.CTkButton(self.tab_main, text='Проверить аккаунты', command=self.check_accounts)
        self.btn_check.pack(pady=15)

        self.info_frame = ctk.CTkFrame(self.tab_main, fg_color='#2b2b2b', border_width=1, border_color='#444')
        self.info_frame.pack(pady=10, padx=20, fill='x')

        self.info_label = ctk.CTkLabel(
            self.info_frame, text='Статус: Ожидание токенов', justify='left', font=('Arial', 12))
        self.info_label.pack(pady=15, padx=15)

        self.check_likes = ctk.CTkCheckBox(self.tab_main, text='❤️ Перенести Лайки')
        self.check_likes.select()
        self.check_likes.pack(pady=5)

        self.check_dislikes = ctk.CTkCheckBox(self.tab_main, text='👎 Перенести Дизлайки')
        self.check_dislikes.select()
        self.check_dislikes.pack(pady=5)

        self.check_artists = ctk.CTkCheckBox(self.tab_main, text='🎸 Подписки на артистов')
        self.check_artists.select()
        self.check_artists.pack(pady=5)

        self.progress_bar = ctk.CTkProgressBar(self.tab_main, width=400)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=20)

        self.btn_start = ctk.CTkButton(
            self.tab_main, text='Начать перенос', state='disabled', fg_color='green',
            hover_color='darkgreen', font=('Arial', 14, 'bold'), command=self.start_transfer_thread
        )
        self.btn_start.pack(pady=5)

        self.log_text = ctk.CTkTextbox(self.tab_main, width=450, height=140, font=('Consolas', 11))
        self.log_text.pack(pady=15)

    def setup_help_tab(self):
        instruction_text = (
            '1. Нажми кнопку "Открыть страницу авторизации" ниже.\n\n'
            '2. Войди в аккаунт и нажми "Разрешить".\n\n'
            '3. Тебя перекинет на страницу, в адресе которой будет access_token=...\n\n'
            '4. Копируй строку между access_token= и &token_type=. Получится что-то вроде y0__xC*******vsDJQ\n\n'
            '⚠️ Внимание: Редирект происходит быстро! Если не успеешь — нажми кнопку Назад в браузере или посмотри Историю.'
        )

        self.help_label = ctk.CTkLabel(
            self.tab_help, text=instruction_text, justify='left', font=('Arial', 13), wraplength=450)
        self.help_label.pack(pady=30, padx=20)

        self.btn_open_link = ctk.CTkButton(
            self.tab_help, text='Открыть страницу авторизации',
            command=lambda: webbrowser.open(
                'https://oauth.yandex.ru/authorize?response_type=token&client_id=23cabbbdc6cd418abb4b39c32c41195d')
        )
        self.btn_open_link.pack(pady=10)

    def log(self, message):
        self.log_text.insert('end', f'[{time.strftime("%H:%M:%S")}] {message}\n')
        self.log_text.see('end')

    def check_accounts(self):
        s_token = self.source_token_entry.get().strip()
        d_token = self.dest_token_entry.get().strip()
        if not s_token or not d_token:
            messagebox.showerror('Ошибка', 'Введи оба токена!')
            return
        try:
            self.source_client = Client(s_token).init()
            self.dest_client = Client(d_token).init()

            s_info = self.source_client.me.account
            d_info = self.dest_client.me.account

            likes_count = len(self.source_client.users_likes_tracks())
            dislikes_count = len(self.source_client.users_dislikes_tracks())
            artists_count = len(self.source_client.users_likes_artists())

            stats = (
                f'ИСТОЧНИК: {s_info.login} (ID: {s_info.uid})\n'
                f'--- Найдено: {likes_count} лайков, {dislikes_count} дизлайков, {artists_count} артистов\n\n'
                f'ПОЛУЧАТЕЛЬ: {d_info.login} (ID: {d_info.uid})'
            )

            self.info_label.configure(text=stats, text_color='#57bbff')
            self.btn_start.configure(state='normal')
            self.log('Аккаунты успешно проверены.')
        except Exception as e:
            self.log(f'Ошибка проверки: {e}')
            messagebox.showerror('Ошибка', f'Не удалось авторизоваться: {e}')

    def start_transfer_thread(self):
        thread = threading.Thread(target=self.run_transfer, daemon=True)
        thread.start()

    def safe_add(self, track_ids, mode='like'):
        try:
            if mode == 'like':
                self.dest_client.users_likes_tracks_add(track_ids)
            else:
                self.dest_client.users_dislikes_tracks_add(track_ids)
        except Exception as e:
            if '451' in str(e):
                for tid in track_ids:
                    try:
                        if mode == 'like':
                            self.dest_client.users_likes_tracks_add(tid)
                        else:
                            self.dest_client.users_dislikes_tracks_add(tid)
                    except:
                        continue
            else:
                raise e

    def run_transfer(self):
        self.btn_start.configure(state='disabled')
        self.btn_check.configure(state='disabled')
        self.progress_bar.set(0)

        try:
            if self.check_dislikes.get():
                self.log('Получаю список дизлайков...')
                dislikes = self.source_client.users_dislikes_tracks()
                ids = [t.track_id for t in dislikes]
                if ids:
                    total_d = len(ids)
                    self.log(f'Начинаю перенос {total_d} дизлайков...')
                    batch_size = 10
                    for i in range(0, total_d, batch_size):
                        batch = ids[i: i + batch_size]
                        self.safe_add(batch, mode='dislike')
                        self.progress_bar.set((i + len(batch)) / total_d * 0.2)  # Первые 20% прогресса
                        time.sleep(0.3)
                    self.log(f'✅ Дизлайки перенесены')

            if self.check_artists.get():
                self.log('Перенос артистов...')
                artists = self.source_client.users_likes_artists()
                a_ids = [a.id for a in artists]
                if a_ids:
                    try:
                        self.dest_client.users_likes_artists_add(a_ids)
                        self.log(f'✅ Артисты перенесены')
                    except:
                        self.log('⚠️ Часть артистов не перенесена')
                self.progress_bar.set(0.3)

            if self.check_likes.get():
                self.log('Получаю список лайков...')
                likes = self.source_client.users_likes_tracks()
                track_ids = [t.track_id for t in likes]
                track_ids.reverse()
                total_l = len(track_ids)

                if total_l > 0:
                    self.log(f'Начинаю перенос {total_l} треков...')
                    batch_size = 10
                    for i in range(0, total_l, batch_size):
                        batch = track_ids[i: i + batch_size]
                        self.safe_add(batch, mode='like')

                        current_progress = 0.3 + ((i + len(batch)) / total_l * 0.7)
                        self.progress_bar.set(current_progress)

                        if i % 20 == 0:
                            self.log(f'Прогресс лайков: {i + len(batch)}/{total_l}')
                        time.sleep(0.4)

                self.log('✅ Все лайки обработаны!')

            self.progress_bar.set(1)
            self.log('🎉 ПЕРЕНОС ЗАВЕРШЕН!')
            messagebox.showinfo('Готово', 'Данные перенесены. Теперь можешь зайти в новый аккаунт и проверить!')

        except Exception as e:
            self.log(f'❌ Ошибка: {e}')
            messagebox.showerror('Ошибка', f'Произошла ошибка: {e}')

        self.btn_start.configure(state='normal')
        self.btn_check.configure(state='normal')


if __name__ == '__main__':
    app = YandexMusicTransferApp()
    app.mainloop()
