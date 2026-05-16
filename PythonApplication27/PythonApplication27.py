import io
import threading
import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
API_KEY = "55722623-446f319b673f0424552dca39f"
class CityGalleryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Галерея городов")
        self.root.geometry("700x550")
        self.images_data = []
        self.current_index = 0
        self.tk_img = None
        self.create_widgets()
        threading.Thread(target=self.load_city_images, daemon=True).start()
    def create_widgets(self):
        self.title_label = tk.Label(self.root, text="Загрузка...")
        self.title_label.pack(pady=10)
        self.image_label = tk.Label(self.root, text="Пожалуйста, подождите...")
        self.image_label.pack(expand=True, fill="both", padx=20, pady=10)
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=15)
        self.prev_btn = tk.Button(
            btn_frame, text="Назад", command=self.show_prev, state="disabled"
        )
        self.prev_btn.grid(row=0, column=0, padx=10)
        self.next_btn = tk.Button(
            btn_frame, text="Вперед", command=self.show_next, state="disabled"
        )
        self.next_btn.grid(row=0, column=1, padx=10)
    def load_city_images(self):
        url = f"https://pixabay.com/api/?key={API_KEY}&q=city&image_type=photo&per_page=30&orientation=horizontal"
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            if "hits" in data and len(data["hits"]) > 0:
                self.images_data = data["hits"]
                self.current_index = 0
                self.fetch_and_render_current()
            else:
                self.root.after(
                    0, lambda: self.title_label.config(text="Не найдено")
                )
        except Exception as e:
            self.root.after(
                0,
                lambda: messagebox.showerror(
                    "Ошибка сети", f"Ошибка при запросе:\n{e}"
                ),
            )
    def fetch_and_render_current(self):
        if not self.images_data:
            return
        img_url = self.images_data[self.current_index]["webformatURL"]
        def worker():
            try:
                img_response = requests.get(img_url, timeout=10)
                img_bytes = io.BytesIO(img_response.content)
                pil_img = Image.open(img_bytes)
                pil_img.thumbnail((600, 400))
                photo = ImageTk.PhotoImage(pil_img)
                self.root.after(0, lambda: self.update_ui_with_image(photo))
            except Exception:
                self.root.after(
                    0,
                    lambda: self.title_label.config(text="Ошибка кадра"),
                )
        threading.Thread(target=worker, daemon=True).start()
    def update_ui_with_image(self, photo):
        self.tk_img = photo
        self.image_label.config(image=self.tk_img, text="")
        self.title_label.config(text=f"Фото №{self.current_index + 1}")
        self.update_buttons()
    def show_next(self):
        if self.current_index < len(self.images_data) - 1:
            self.current_index += 1
            self.disable_buttons()
            self.fetch_and_render_current()
    def show_prev(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.disable_buttons()
            self.fetch_and_render_current()
    def disable_buttons(self):
        self.prev_btn.config(state="disabled")
        self.next_btn.config(state="disabled")
    def update_buttons(self):
        self.prev_btn.config(
            state="normal" if self.current_index > 0 else "disabled"
        )
        self.next_btn.config(
            state="normal"
            if self.current_index < len(self.images_data) - 1
            else "disabled"
        )
if __name__ == "__main__":
    root = tk.Tk()
    app = CityGalleryApp(root)
    root.mainloop()