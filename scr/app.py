import base64
import tkinter as tk
from tkinter import filedialog, messagebox

from scr.des_cipher import DESCipher, DESConfig


def _bytes_from_text_8(s: str, field_name: str) -> bytes:
    s = s.strip()

    # HEX формат
    if len(s) == 16 and all(c in "0123456789abcdefABCDEF" for c in s):
        return bytes.fromhex(s)

    # Текстовий формат
    b = s.encode("utf-8")
    if len(b) != 8:
        raise ValueError(f"{field_name} має бути рівно 8 байт: введи 8 символів ASCII або 16 hex-символів.")
    return b


class DESApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Лабораторна №3 — DES (Python)")
        self.root.geometry("1050x700")

        self.mode_var = tk.StringVar(value="CBC")
        self.key_var = tk.StringVar(value="12345678")   # 8 символів
        self.iv_var = tk.StringVar(value="ABCDEFGH")    # 8 символів

        self.current_file_path: str | None = None

        self._build_menu()
        self._build_ui()

    # UI 
    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Відкрити файл...", command=self.open_file)
        file_menu.add_command(label="Зберегти текст як...", command=self.save_text_as)
        file_menu.add_separator()
        file_menu.add_command(label="Вийти", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        crypto_menu = tk.Menu(menubar, tearoff=0)
        crypto_menu.add_command(label="Шифрувати текст (Base64)", command=self.encrypt_text)
        crypto_menu.add_command(label="Розшифрувати текст (Base64)", command=self.decrypt_text)
        crypto_menu.add_separator()
        crypto_menu.add_command(label="Шифрувати файл...", command=self.encrypt_file)
        crypto_menu.add_command(label="Розшифрувати файл...", command=self.decrypt_file)
        menubar.add_cascade(label="Шифрування", menu=crypto_menu)

        about_menu = tk.Menu(menubar, tearoff=0)
        about_menu.add_command(label="Про розробника", command=self.show_about)
        menubar.add_cascade(label="Про програму", menu=about_menu)

        self.root.config(menu=menubar)

    def _build_ui(self) -> None:
        top = tk.Frame(self.root)
        top.pack(fill=tk.X, padx=10, pady=10)

        # Mode
        tk.Label(top, text="Режим:").pack(side=tk.LEFT)
        mode = tk.OptionMenu(top, self.mode_var, "ECB", "CBC", "CFB", "OFB")
        mode.config(width=6)
        mode.pack(side=tk.LEFT, padx=(5, 15))

        # Key
        tk.Label(top, text="Key (8 символів або 16 hex):").pack(side=tk.LEFT)
        tk.Entry(top, textvariable=self.key_var, width=26).pack(side=tk.LEFT, padx=(5, 15))

        # IV
        tk.Label(top, text="IV (8 символів або 16 hex):").pack(side=tk.LEFT)
        tk.Entry(top, textvariable=self.iv_var, width=26).pack(side=tk.LEFT, padx=(5, 15))

        tk.Button(top, text="Random Key", command=self.random_key).pack(side=tk.LEFT, padx=5)
        tk.Button(top, text="Random IV", command=self.random_iv).pack(side=tk.LEFT, padx=5)

        # file label
        self.file_label = tk.Label(self.root, text="Файл: (не обрано)")
        self.file_label.pack(anchor="w", padx=10)

        # text area
        self.text = tk.Text(self.root, wrap="word", font=("Segoe UI", 11))
        self.text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # bottom buttons
        bottom = tk.Frame(self.root)
        bottom.pack(fill=tk.X, padx=10, pady=10)

        btns = tk.Frame(bottom)
        btns.pack(anchor="center")

        tk.Button(btns, text="🔐 Шифрувати текст (Base64)", width=24, command=self.encrypt_text).pack(side=tk.LEFT)
        tk.Button(btns, text="🔓 Розшифрувати текст (Base64)", width=26, command=self.decrypt_text).pack(side=tk.LEFT, padx=10)
        tk.Button(btns, text="📄 Шифрувати файл", width=16, command=self.encrypt_file).pack(side=tk.LEFT)
        tk.Button(btns, text="📄 Розшифрувати файл", width=18, command=self.decrypt_file).pack(side=tk.LEFT, padx=10)


    def _update_file_label(self) -> None:
        self.file_label.config(text=f"Файл: {self.current_file_path or '(не обрано)'}")

    def _get_cfg(self) -> DESConfig:
        mode = self.mode_var.get().strip()
        key = _bytes_from_text_8(self.key_var.get(), "Key")

        if mode == "ECB":
            return DESConfig(key=key, mode="ECB", iv=None)

        iv = _bytes_from_text_8(self.iv_var.get(), "IV")
        return DESConfig(key=key, mode=mode, iv=iv)  # type: ignore[arg-type]

    def _cipher(self) -> DESCipher:
        cfg = self._get_cfg()
        return DESCipher(cfg)

    def _get_text(self) -> str:
        return self.text.get("1.0", tk.END).rstrip("\n")

    def _set_text(self, s: str) -> None:
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", s)

    # random 
    def random_key(self) -> None:
        k = DESCipher.random_key()
        self.key_var.set(k.hex())  # 16 hex
        messagebox.showinfo("Key", "Згенеровано випадковий ключ (hex).")

    def random_iv(self) -> None:
        iv = DESCipher.random_iv()
        self.iv_var.set(iv.hex())  # 16 hex
        messagebox.showinfo("IV", "Згенеровано випадковий IV (hex).")


    def open_file(self) -> None:
        path = filedialog.askopenfilename(title="Відкрити файл", filetypes=[("All files", "*.*")])
        if not path:
            return

        self.current_file_path = path
        self._update_file_label()

        # спробуємо показати як UTF-8 текст
        try:
            with open(path, "r", encoding="utf-8") as f:
                self._set_text(f.read())
        except Exception:
            self._set_text("")
            messagebox.showwarning(
                "Не текстовий файл",
                "Файл не вдалося відкрити як UTF-8 текст.\n"
                "Для шифрування/розшифрування файлу використовуй кнопки або меню."
            )

    def save_text_as(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Зберегти текст як",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._get_text())
            messagebox.showinfo("Збережено", "Текст збережено.")
        except Exception as e:
            messagebox.showerror("Помилка", str(e))


    def encrypt_text(self) -> None:
        try:
            cipher = self._cipher()
            plaintext = self._get_text().encode("utf-8")
            enc = cipher.encrypt_bytes(plaintext)
            self._set_text(base64.b64encode(enc).decode("ascii"))
            messagebox.showinfo("Готово", "Текст зашифровано та показано у Base64.")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося зашифрувати текст.\n{e}")

    def decrypt_text(self) -> None:
        try:
            cipher = self._cipher()
            b64 = self._get_text().strip()
            enc = base64.b64decode(b64.encode("ascii"))
            dec = cipher.decrypt_bytes(enc).decode("utf-8")
            self._set_text(dec)
            messagebox.showinfo("Готово", "Текст розшифровано.")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося розшифрувати текст.\n{e}")


    def encrypt_file(self) -> None:
        path = filedialog.askopenfilename(title="Обрати файл для шифрування", filetypes=[("All files", "*.*")])
        if not path:
            return
        try:
            cipher = self._cipher()
            with open(path, "rb") as f:
                data = f.read()
            enc = cipher.encrypt_bytes(data)
            out_path = path + f".des_{self.mode_var.get().lower()}"
            with open(out_path, "wb") as f:
                f.write(enc)
            messagebox.showinfo("Готово", f"Файл зашифровано.\nЗбережено як:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося зашифрувати файл.\n{e}")

    def decrypt_file(self) -> None:
        path = filedialog.askopenfilename(title="Обрати файл для розшифрування", filetypes=[("All files", "*.*")])
        if not path:
            return
        try:
            cipher = self._cipher()
            with open(path, "rb") as f:
                data = f.read()
            dec = cipher.decrypt_bytes(data)

            out_path = path + ".dec"
            with open(out_path, "wb") as f:
                f.write(dec)
            messagebox.showinfo("Готово", f"Файл розшифровано.\nЗбережено як:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося розшифрувати файл.\n{e}")

    # about 
    def show_about(self) -> None:
        about = tk.Toplevel(self.root)
        about.title("Про розробника")
        about.geometry("460x320")
        about.resizable(False, False)
        about.transient(self.root)
        about.grab_set()

        fr = tk.Frame(about, padx=20, pady=20)
        fr.pack(fill=tk.BOTH, expand=True)

        tk.Label(fr, text="Лабораторна робота №3 — DES", font=("Segoe UI", 14, "bold")).pack(pady=(0, 12))
        tk.Label(
            fr,
            text=(
                "Алгоритм: DES (64-bit блок, 56-bit ключ + паритет)\n"
                "Режими: ECB, CBC, CFB, OFB\n"
                "Текст: показ ciphertext у Base64\n"
                "Файли: байтове шифрування\n\n"
                "Розробник: Кушнір Катерина Вікторівна\n"
                "Група: ТВ-з21\n"
                "Рік: 2025"
            ),
            justify="left",
            font=("Segoe UI", 11)
        ).pack()

        tk.Button(fr, text="Закрити", width=12, command=about.destroy).pack(pady=18)


def main() -> None:
    root = tk.Tk()
    DESApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
