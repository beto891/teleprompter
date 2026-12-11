import tkinter as tk

from engine import PrompterEngine
from ui import TeleprompterUI


def main():
    root = tk.Tk()
    engine = PrompterEngine()
    TeleprompterUI(root, engine)
    root.mainloop()


if __name__ == "__main__":
    main()
