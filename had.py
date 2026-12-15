import random as rnd
import tkinter as tk

VELIKOST_POLE = 25
SLOUPCU = 20
RADKU = 15

class Had:
    def __init__(self, start_x = 10, start_y = 7):
        self._telo = [
            (start_x, start_y), 
            (start_x - 1, start_y), 
            (start_x - 2, start_y), 
        ]
        self._smer = (1, 0)
        self._rust_zbyva = 0
        self.barva = "#2ecc71"
        self.barva_hlavy = "#27ae60"

    @property
    def telo(self):
        return self._telo.copy()

    @property
    def smer(self):
        return self._smer

    @property
    def hlava(self):
        return self._telo[0]

    def vyrost(self, o_kolik=1):
        if o_kolik > 0:
            self._rust_zbyva += o_kolik

    def zmen_smer(self, dx, dy):
        smer_x, smer_y = self.smer
        zmena_x = smer_x + dx
        zmena_y = smer_y + dy
        if zmena_x == 0 or zmena_y == 0:
            return
        
        self._smer = (dx, dy)

    def narazil_do_steny(self, sirka, vyska):
        x, y = self._telo[0]
        return x >= sirka or x < 0 or y >= vyska or y < 0

    def narazil_do_sebe(self):
        return self.hlava in self._telo[1:]

    def pohni_se(self):
        hlava_x, hlava_y = self._telo[0]
        dx, dy = self.smer
        nova_hlava = (hlava_x + dx, hlava_y + dy)
        self._telo.insert(0, nova_hlava)
        if self._rust_zbyva > 0:
            self._rust_zbyva -= 1
        else:
            self._telo.pop()

    def vykresli(self, canvas: tk.Canvas):
        for i, (x, y) in enumerate(self._telo):
            x1 = x * VELIKOST_POLE
            y1 = y * VELIKOST_POLE
            x2 = x1 + VELIKOST_POLE
            y2 = y1 + VELIKOST_POLE
            barva = self.barva_hlavy if i == 0 else self.barva
            canvas.create_rectangle(
                x1 + 1, y1 + 1, x2 - 1, y2 - 1, fill=barva, outline=""
            )

class HerniPrvek:
    def __init__(self, sirka, vyska, obsazeno=None, barva="#ffffff", body=0):
        self.barva = barva
        self._body = body
        self._pozice = (0, 0)
        self.presun_nahonde(sirka, vyska, obsazeno or [])

    @property
    def body(self):
        return self._body

    @property
    def pozice(self):
        return self._pozice

    def presun_nahonde(self, sirka, vyska, obsazeno):
        volne = [
            (x, y)
            for x in range(sirka)
            for y in range(vyska)
            if (x, y) not in obsazeno
        ]
        if volne:
            self._pozice = rnd.choice(volne)

    def vykresli(self, canvas: tk.Canvas):
        x, y = self._pozice
        x1 = x * VELIKOST_POLE + 3
        y1 = y * VELIKOST_POLE + 3
        x2 = x1 + VELIKOST_POLE - 6
        y2 = y1 + VELIKOST_POLE - 6
        canvas.create_rectangle(x1, y1, x2, y2, fill=self.barva, outline="")

    def pri_kolizi(self, hra):
        pass

class Jidlo(HerniPrvek):
    def __init__(self, sirka, vyska, obsazeno=None, barva="#e74c3c", body=1):
        super().__init__(sirka, vyska, obsazeno, barva, body)

    def vykresli(self, canvas: tk.Canvas):
        x, y = self._pozice
        x1 = x * VELIKOST_POLE + 3
        y1 = y * VELIKOST_POLE + 3
        x2 = x1 + VELIKOST_POLE - 6
        y2 = y1 + VELIKOST_POLE - 6
        canvas.create_oval(x1, y1, x2, y2, fill=self.barva, outline="")

    def pri_kolizi(self, hra):
        hra.had.vyrost()
        hra.pridej_body(self._body)
        self.presun_nahonde(hra.sirka, hra.vyska, hra.obsazene_pozice())

class BonusoveJidlo(Jidlo):
    def __init__(self, sirka, vyska, obsazeno=None, barva="#f1c40f", body=3):
        super().__init__(sirka, vyska, obsazeno, barva, body)
        self._rust = 2

    @property
    def rust(self):
        return self._rust

    def vykresli(self, canvas: tk.Canvas):
        x, y = self._pozice
        cx = x * VELIKOST_POLE + VELIKOST_POLE // 2
        cy = y * VELIKOST_POLE + VELIKOST_POLE // 2
        r = VELIKOST_POLE // 2 - 3
        canvas.create_polygon(
            cx, cy - r,
            cx + r, cy,
            cx, cy + r,
            cx - r, cy,
            fill=self.barva,
            outline=""
        )

    def pri_kolizi(self, hra):
        hra.had.vyrost(self._rust)
        hra.pridej_body(self._body)
        self.presun_nahonde(hra.sirka, hra.vyska, hra.obsazene_pozice())

class ZrychlujiciJidlo(Jidlo):
    def __init__(self, sirka, vyska, obsazeno=None, barva="#1abc9c", body=2):
        super().__init__(sirka, vyska, obsazeno, barva, body)
        self._vyrost = 10

    def vykresli(self, canvas: tk.Canvas):
        x, y = self._pozice
        cx = x * VELIKOST_POLE + VELIKOST_POLE // 2
        cy = y * VELIKOST_POLE +  VELIKOST_POLE // 2
        r = VELIKOST_POLE // 2 - 3
        canvas.create_polygon(
            cx, cy - r,
            cx + r, cy + r / 1.5,
            cx - r, cy + r / 1.5,
            fill=self.barva,
            outline=""
        )

    def pri_kolizi(self, hra):
        hra.had.vyrost()
        hra.pridej_body(self._body, self._zrychleni)
        self.presun_nahonde(hra.sirka, hra.vyska, hra.obsazene_pozice())

class Hra:
    def __init__(self, root: tk.Tk):
        self._root = root
        self._sirka = SLOUPCU
        self._vyska = RADKU

        sirka_px = SLOUPCU * VELIKOST_POLE
        vyska_px = RADKU * VELIKOST_POLE
        self._canvas = tk.Canvas(root, width=sirka_px, height=vyska_px, bg="#1e272e")
        self._canvas.pack()

        self._restart()

        root.bind("<Up>", lambda e: self._had.zmen_smer(0, -1))
        root.bind("<Down>", lambda e: self._had.zmen_smer(0, 1))
        root.bind("<Left>", lambda e: self._had.zmen_smer(-1, 0))
        root.bind("<Right>", lambda e: self._had.zmen_smer(1, 0))
        root.bind("<r>", lambda e: self._restart_pokud_konec())
        root.bind("<R>", lambda e: self._restart_pokud_konec())

    def _restart(self):
        self._had = Had()
        self._jidlo = Jidlo(self._sirka, self._vyska, self._had.telo)
        self._bonus = BonusoveJidlo(
            self._sirka, self._vyska, self._had.telo + [self._jidlo.pozice]
        )
        self._zrychlujici = ZrychlujiciJidlo(
            self._sirka, self._vyska, self._had.telo + [self._jidlo.pozice]
        )
        self._skore = 0
        self._prodleva = 150 # ms
        self._bezi = True

    @property
    def had(self):
        return self._had.copy()

    @property
    def sirka(self):
        return self._sirka

    @property
    def vyska(self):
        return self._vyska

    def obsazene_pozice():
        pass

    def _restart_pokud_konec(self):
        if not self._bezi:
            self._restart()
            self.smycka()

    def _aktualizuj(self):
        self._had.pohni_se()
        if (
            self._had.narazil_do_steny(SLOUPCU, RADKU)
            or self._had.narazil_do_sebe()
        ):
            self._bezi = False
            return
        if self._had.hlava == self._jidlo.pozice:
            self._had.vyrost()
            self.pridej_body(self._jidlo.body)
            self._jidlo.presun_nahonde(
                self._sirka, self._vyska, self._had.telo + [self._bonus.pozice] + [self._zrychlujici.pozice]
            )
        elif self._had.hlava == self._bonus.pozice:
            self._had.vyrost(self._bonus.rust)
            self.pridej_body(self._bonus.body)
            self._bonus.presun_nahonde(
                self._sirka, self._vyska, self._had.telo + [self._jidlo.pozice] + [self._zrychlujici.pozice]
            )
        elif self._had.hlava == self._zrychlujici.pozice:
            self._prodleva = max(75, self._prodleva - self._zrychlujici._vyrost)
            self._had.vyrost()
            self.pridej_body(self._zrychlujici.body)
            self._zrychlujici.presun_nahonde(
                self._sirka, self._vyska, self._had.telo + [self._jidlo.pozice] + [self._bonus.pozice]
            )

    def pridej_body(self, pocet, zrychleni=0):
        if pocet > 0:
            self._skore += pocet
            self._prodleva = max(75, self._prodleva - 4 * pocet - zrychleni)

    def _vykresli(self):
        self._canvas.delete("all")
        self._jidlo.vykresli(self._canvas)
        self._bonus.vykresli(self._canvas)
        self._zrychlujici.vykresli(self._canvas)
        self._had.vykresli(self._canvas)
        self._vykresli_skore()
        if not self._bezi:
            self._vykresli_gameover()

    def _vykresli_skore(self):
        self._canvas.create_text(
            10,
            10,
            anchor="nw",
            text=f"Skóre: {self._skore}",
            fill="white",
            font=("Arial", -16, "bold")
        )

    def _vykresli_gameover(self):
        self._canvas.create_text(
            self._sirka * VELIKOST_POLE // 2,
            self._vyska * VELIKOST_POLE // 2,
            fill="#ff6b6b",
            font=("Arial", -30, "bold"),
            text="Konec hry"
        )

    def smycka(self):
        if self._bezi:
            self._aktualizuj()
        self._vykresli() # Jelikož hra zaznamená náraz do stěny až po přesunutí hada do stěny, metoda _vykresli vždy konec vykreslí hada ve stěně
        if self._bezi:
            self._root.after(self._prodleva, self.smycka)

def main():
    root = tk.Tk()
    root.title("Had")

    hra = Hra(root)
    hra.smycka()

    root.mainloop()

if __name__ == "__main__":
    main()