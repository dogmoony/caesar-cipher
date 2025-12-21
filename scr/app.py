import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

from scr.cipher import CaesarCipher


class CryptoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Лабораторна №1 — Шифр Цезаря (UA + EN)")
        self.root.geometry("1000x650")

        self.current_file_path: str | None = None
        self.shift: int | None = None  # ключ

        self._build_menu()
        self._build_ui()

    # ---------- UI ----------
    def _build_ui(self) -> None:
        # Верхня панель
        top_frame = tk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=8)

        self.file_label = tk.Label(top_frame, text="Файл: (не обрано)")
        self.file_label.pack(side=tk.LEFT)

        self.key_label = tk.Label(top_frame, text="Ключ: (не задано)")
        self.key_label.pack(side=tk.RIGHT)

        # Текстове поле
        self.text = tk.Text(self.root, wrap="word", font=("Segoe UI", 12))
        self.text.pack(fill=tk.BOTH, expand=True, padx=10)

        # Нижня панель з кнопками
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(anchor="center")

        encrypt_btn = tk.Button(
            bottom_frame,
            text="🔐 Шифрувати",
            width=40,
            height=10,
            command=self.encrypt_text_in_editor
        )
        encrypt_btn.pack(side=tk.LEFT)

        decrypt_btn = tk.Button(
            bottom_frame,
            text="🔓 Розшифрувати",
            width=40,
            height=10,
            command=self.decrypt_text_in_editor
        )
        decrypt_btn.pack(side=tk.LEFT, padx=50)


    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)

        # ---- Файл ----
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Створити", command=self.new_file)
        file_menu.add_command(label="Відкрити...", command=self.open_file)
        file_menu.add_command(label="Зберегти", command=self.save_file)
        file_menu.add_command(label="Зберегти як...", command=self.save_file_as)
        file_menu.add_separator()
        file_menu.add_command(label="Друкувати", command=self.print_file)
        file_menu.add_separator()
        file_menu.add_command(label="Вийти", command=self.exit_app)
        menubar.add_cascade(label="Файл", menu=file_menu)

        # ---- Шифрування ----
        crypto_menu = tk.Menu(menubar, tearoff=0)
        crypto_menu.add_command(label="Встановити ключ...", command=self.set_key)
        crypto_menu.add_separator()
        crypto_menu.add_command(label="Шифрувати текст у вікні", command=self.encrypt_text_in_editor)
        crypto_menu.add_command(label="Розшифрувати текст у вікні", command=self.decrypt_text_in_editor)
        crypto_menu.add_separator()
        crypto_menu.add_command(label="Шифрувати файл...", command=self.encrypt_file)
        crypto_menu.add_command(label="Розшифрувати файл...", command=self.decrypt_file)
        menubar.add_cascade(label="Шифрування", menu=crypto_menu)

        # ---- Про програму ----
        about_menu = tk.Menu(menubar, tearoff=0)
        about_menu.add_command(label="Про розробника", command=self.show_about)
        menubar.add_cascade(label="Про програму", menu=about_menu)

        self.root.config(menu=menubar)

    # ---------- helpers ----------
    def _update_labels(self) -> None:
        file_text = self.current_file_path if self.current_file_path else "(не обрано)"
        key_text = str(self.shift) if self.shift is not None else "(не задано)"
        self.file_label.config(text=f"Файл: {file_text}")
        self.key_label.config(text=f"Ключ: {key_text}")

    def _get_text(self) -> str:
        return self.text.get("1.0", tk.END).rstrip("\n")

    def _set_text(self, value: str) -> None:
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", value)

    def _require_key(self) -> int | None:
        if self.shift is None:
            messagebox.showwarning("Ключ не задано", "Спочатку встановіть ключ: Шифрування → Встановити ключ...")
            return None
        return self.shift

    def _encrypt_string(self, s: str) -> str:
        cipher = CaesarCipher(self.shift)  # type: ignore[arg-type]
        return cipher.encrypt(s)

    def _decrypt_string(self, s: str) -> str:
        cipher = CaesarCipher(self.shift)  # type: ignore[arg-type]
        return cipher.decrypt(s)

    # ---------- File menu commands ----------
    def new_file(self) -> None:
        self.current_file_path = None
        self._set_text("")
        self._update_labels()

    def open_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Відкрити файл",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.current_file_path = path
            self._set_text(content)
            self._update_labels()
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося відкрити файл.\n{e}")

    def save_file(self) -> None:
        if not self.current_file_path:
            self.save_file_as()
            return

        try:
            with open(self.current_file_path, "w", encoding="utf-8") as f:
                f.write(self._get_text())
            messagebox.showinfo("Збережено", "Файл успішно збережено.")
            self._update_labels()
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося зберегти файл.\n{e}")

    def save_file_as(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Зберегти як",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        self.current_file_path = path
        self.save_file()

    def print_file(self) -> None:
        messagebox.showinfo(
            "Друк",
            "Друк викликано.\n(У цій версії це демонстраційна команда для лабораторної.)"
        )

    def exit_app(self) -> None:
        self.root.quit()

    # ---------- Crypto menu commands ----------
    def set_key(self) -> None:
        value = simpledialog.askstring("Ключ", "Введіть ключ (ціле число > 0):")
        if value is None:
            return

        try:
            shift = int(value)
            CaesarCipher(shift).validate_key()  # перевірка ключа
            self.shift = shift
            self._update_labels()
        except Exception as e:
            messagebox.showerror("Некоректний ключ", str(e))

    def encrypt_text_in_editor(self) -> None:
        if self._require_key() is None:
            return
        try:
            self._set_text(self._encrypt_string(self._get_text()))
            messagebox.showinfo("Готово", "Текст у вікні зашифровано.")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося зашифрувати текст.\n{e}")

    def decrypt_text_in_editor(self) -> None:
        if self._require_key() is None:
            return
        try:
            self._set_text(self._decrypt_string(self._get_text()))
            messagebox.showinfo("Готово", "Текст у вікні розшифровано.")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося розшифрувати текст.\n{e}")

    def encrypt_file(self) -> None:
        if self._require_key() is None:
            return

        path = filedialog.askopenfilename(
            title="Обрати файл для шифрування",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = f.read()
            encrypted = self._encrypt_string(data)

            # збережемо в НОВИЙ файл, щоб не зіпсувати оригінал
            out_path = path.rsplit(".", 1)[0] + "_encrypted.txt"
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(encrypted)

            messagebox.showinfo("Готово", f"Файл зашифровано.\nЗбережено як:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося зашифрувати файл.\n{e}")

    def decrypt_file(self) -> None:
        if self._require_key() is None:
            return

        path = filedialog.askopenfilename(
            title="Обрати файл для розшифрування",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = f.read()
            decrypted = self._decrypt_string(data)

            out_path = path.rsplit(".", 1)[0] + "_decrypted.txt"
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(decrypted)

            messagebox.showinfo("Готово", f"Файл розшифровано.\nЗбережено як:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося розшифрувати файл.\n{e}")

    # ---------- About ----------
    def show_about(self) -> None:
        about = tk.Toplevel(self.root)
        about.title("Про розробника")

        # 🔲 РОЗМІР ВІКНА
        about.geometry("420x300")
        about.resizable(False, False)

        # 🔒 Блокує головне вікно, поки відкрите
        about.transient(self.root)
        about.grab_set()

        container = tk.Frame(about, padx=20, pady=20)
        container.pack(fill=tk.BOTH, expand=True)

        title = tk.Label(
            container,
            text="Лабораторна робота №1\nШифр Цезаря",
            font=("Segoe UI", 14, "bold"),
            justify="center"
        )
        title.pack(pady=(0, 15))

        info = tk.Label(
            container,
            text=(
                "Підтримка мов: українська, англійська\n\n"
                "Розробник: Кушнір Катерина Вікторівна\n"
                "Група: ТВ-з21\n"
                "Рік: 2025\n\n"
                "Мова програмування: Python\n"
                "GUI: Tkinter"
            ),
            font=("Segoe UI", 11),
            justify="left"
        )
        info.pack()

        close_btn = tk.Button(
            container,
            text="Закрити",
            width=12,
            command=about.destroy
        )
        close_btn.pack(pady=20)



def main() -> None:
    root = tk.Tk()
    app = CryptoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
