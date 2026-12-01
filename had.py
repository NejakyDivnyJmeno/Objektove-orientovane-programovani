import tkinter as tk

VELIKOST_POLE = 25
SLOUPCU = 20
RADKU = 15

class Had:
    def __init__(self, start_x = 10, start_y = 7):
        self.telo = [
            (start_x, start_y), 
            (start_x - 1, start_y), 
            (start_x - 2, start_y), 
        ]
        self.smer = (1, 0)
        self.barva = "#2ecc71"
        self.barva_hlavy = "#27ae60"

    def zmen_smer(self, dx, dy):
        self.smer = (dx, dy)

    def vykresli(self, canvas: tk.Canvas):
        for i, (x, y) in enumerate(self.telo):
            x1 = x * VELIKOST_POLE
            y1 = y * VELIKOST_POLE
            x2 = x1 + VELIKOST_POLE
            y2 = y1 + VELIKOST_POLE
            barva = self.barva_hlavy if i == 0 else self.barva
            canvas.create_rectangle(
                x1 + 1, y1 + 1, x2 - 1, y2 - 1, fill=barva, outline=""
            )

    def pohni_se(self):
        hlava_x, hlava_y = self.telo[0]
        dx, dy = self.smer
        nova_hlava = (hlava_x + dx, hlava_y + dy)
        self.telo.insert(0, nova_hlava)
        self.telo.pop()

def main():
    root = tk.Tk()
    root.title("Had")

    sirka_px = SLOUPCU * VELIKOST_POLE
    vyska_px = RADKU * VELIKOST_POLE
    canvas = tk.Canvas(root, width=sirka_px, height=vyska_px, bg="#1e272e")
    canvas.pack()

    had = Had()

    root.bind("<Up>", lambda e: had.zmen_smer(0, -1))
    root.bind("<Down>", lambda e: had.zmen_smer(0, 1))
    root.bind("<Left>", lambda e: had.zmen_smer(-1, 0))
    root.bind("<Right>", lambda e: had.zmen_smer(1, 0))

    def krok():
        had.pohni_se()
        canvas.delete("all")
        had.vykresli(canvas)
        root.after(150, krok)

    krok()
    root.mainloop()

if __name__ == "__main__":
    main()