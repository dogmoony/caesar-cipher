import os
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

from scr.gamma_cipher import GammaXORCipher


class CryptoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Лабораторна №3 — XOR гамування")
        self.root.geometry("1000x650")

        self.current_file_path: str | None = None
        self.key: str | None = None  # ключ-пароль

        self._build_menu()
        self._build_ui()
        self._update_labels()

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
        self.text = tk.Text(self.root, wrap="word", font=("Segoe UI", 11))
        self.text.pack(fill=tk.BOTH, expand=True, padx=10)

        # Нижня панель з кнопками (по центру)
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=12)

        buttons_frame = tk.Frame(bottom_frame)
        buttons_frame.pack(anchor="center")

        encrypt_btn = tk.Button(
            buttons_frame,
            text="🔐 Шифрувати (Base64)",
            width=20,
            command=self.encrypt_text_in_editor
        )
        encrypt_btn.pack(side=tk.LEFT)

        decrypt_btn = tk.Button(
            buttons_frame,
            text="🔓 Розшифрувати (Base64)",
            width=22,
            command=self.decrypt_text_in_editor
        )
        decrypt_btn.pack(side=tk.LEFT, padx=12)

        setkey_btn = tk.Button(
            buttons_frame,
            text="🔑 Встановити ключ",
            width=18,
            command=self.set_key
        )
        setkey_btn.pack(side=tk.LEFT)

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
        crypto_menu.add_command(label="Шифрувати текст у вікні (Base64)", command=self.encrypt_text_in_editor)
        crypto_menu.add_command(label="Розшифрувати текст у вікні (Base64)", command=self.decrypt_text_in_editor)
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
        key_text = "встановлено" if self.key else "(не задано)"
        self.file_label.config(text=f"Файл: {file_text}")
        self.key_label.config(text=f"Ключ: {key_text}")

    def _get_text(self) -> str:
        return self.text.get("1.0", tk.END).rstrip("\n")

    def _set_text(self, value: str) -> None:
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", value)

    def _require_key(self) -> str | None:
        if not self.key:
            messagebox.showwarning("Ключ не задано", "Спочатку встановіть ключ: Шифрування → Встановити ключ...")
            return None
        return self.key

    def _encrypt_string(self, s: str) -> str:
        cipher = GammaXORCipher(self.key)  # type: ignore[arg-type]
        return cipher.encrypt_text_to_b64(s)

    def _decrypt_string(self, s: str) -> str:
        cipher = GammaXORCipher(self.key)  # type: ignore[arg-type]
        return cipher.decrypt_text_from_b64(s)

    # ---------- File menu ----------
    def new_file(self) -> None:
        self.current_file_path = None
        self._set_text("")
        self._update_labels()

    def open_file(self) -> None:
        path = filedialog.askopenfilename(title="Відкрити файл", filetypes=[("All files", "*.*")])
        if not path:
            return

        # Для ЛР3 файли можуть бути будь-які. У вікні показуємо ТІЛЬКИ текстові (utf-8).
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.current_file_path = path
            self._set_text(content)
            self._update_labels()
        except UnicodeDecodeError:
            messagebox.showwarning(
                "Не текстовий файл",
                "Цей файл не є UTF-8 текстом.\n"
                "Вміст не буде показано у вікні.\n\n"
                "Для шифрування/розшифрування використай меню: Шифрування → (файл)."
            )
            self.current_file_path = path
            self._set_text("")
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
            "Друк викликано.\n(Демонстраційна команда для лабораторної роботи.)"
        )

    def exit_app(self) -> None:
        self.root.quit()

    # ---------- Crypto ----------
    def set_key(self) -> None:
        value = simpledialog.askstring("Ключ", "Введіть ключ (пароль/фразу, мін. 3 символи):")
        if value is None:
            return
        try:
            GammaXORCipher(value).validate_key()
            self.key = value
            self._update_labels()
            messagebox.showinfo("Ключ встановлено", "Ключ успішно встановлено.")
        except Exception as e:
            messagebox.showerror("Некоректний ключ", str(e))

    def encrypt_text_in_editor(self) -> None:
        if self._require_key() is None:
            return
        try:
            self._set_text(self._encrypt_string(self._get_text()))
            messagebox.showinfo("Готово", "Текст у вікні зашифровано (Base64).")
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

        path = filedialog.askopenfilename(title="Обрати файл для шифрування", filetypes=[("All files", "*.*")])
        if not path:
            return

        try:
            with open(path, "rb") as f:
                data = f.read()

            cipher = GammaXORCipher(self.key)  # type: ignore[arg-type]
            encrypted = cipher.xor_bytes(data)

            out_path = path + ".xor"
            with open(out_path, "wb") as f:
                f.write(encrypted)

            messagebox.showinfo("Готово", f"Файл зашифровано.\nЗбережено як:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося зашифрувати файл.\n{e}")

    def decrypt_file(self) -> None:
        if self._require_key() is None:
            return

        path = filedialog.askopenfilename(title="Обрати файл для розшифрування", filetypes=[("All files", "*.*")])
        if not path:
            return

        try:
            with open(path, "rb") as f:
                data = f.read()

            cipher = GammaXORCipher(self.key)  # type: ignore[arg-type]
            decrypted = cipher.xor_bytes(data)

            # якщо є суфікс .xor — знімемо, інакше додамо .dec
            if path.lower().endswith(".xor"):
                out_path = path[:-4]
            else:
                out_path = path + ".dec"

            with open(out_path, "wb") as f:
                f.write(decrypted)

            messagebox.showinfo("Готово", f"Файл розшифровано.\nЗбережено як:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося розшифрувати файл.\n{e}")

    # ---------- About ----------
    def show_about(self) -> None:
        about = tk.Toplevel(self.root)
        about.title("Про розробника")
        about.geometry("440x320")
        about.resizable(False, False)
        about.transient(self.root)
        about.grab_set()

        container = tk.Frame(about, padx=20, pady=20)
        container.pack(fill=tk.BOTH, expand=True)

        title = tk.Label(
            container,
            text="Лабораторна робота №3\nШифр гамування (XOR)",
            font=("Segoe UI", 14, "bold"),
            justify="center"
        )
        title.pack(pady=(0, 15))

        info = tk.Label(
            container,
            text=(
                "Метод: XOR-гамування (накладення гами)\n"
                "Шифрування тексту у вікні: Base64\n"
                "Шифрування файлів: bytes → *.xor\n\n"
                "Розробник: Кушнір Катерина Вікторівна\n"
                "Група: ТВ-з21\n"
                "Рік: 2025\n"
            ),
            font=("Segoe UI", 11),
            justify="left"
        )
        info.pack()

        close_btn = tk.Button(container, text="Закрити", width=12, command=about.destroy)
        close_btn.pack(pady=20)


def main() -> None:
    root = tk.Tk()
    CryptoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
