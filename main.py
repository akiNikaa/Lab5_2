from collections.abc import Iterable, Iterator

class Plansza:
    def __init__(self, pozycje: tuple[int, ...] | list[int] = (), rozmiar: int = 8) -> None:
        self.pozycje: tuple[int, ...] = tuple(pozycje)
        self.rozmiar: int = max(rozmiar, len(self.pozycje))
        self._indeks_iteracji: int = 0

    def __len__(self) -> int:
        return len(self.pozycje)

    def __str__(self) -> str:
        return self.rysuj()

    def rysuj(self, numer: int | None = None) -> str:
        szerokosc_wiersza = len(str(max(0, self.rozmiar - 1)))
        szerokosc_kolumny = max(1, len(str(max(0, self.rozmiar - 1))))

        naglowek_kolumn = " ".join(f"{k:>{szerokosc_kolumny}}" for k in range(self.rozmiar))
        naglowek = f"{'':>{szerokosc_wiersza}}   {naglowek_kolumn}"

        linie: list[str] = []
        if numer is not None:
            linie.append(f"Rozwiązanie #{numer}")
        linie.append(naglowek)

        for w in range(self.rozmiar):
            kol_krolowej = self.pozycje[w] if w < len(self.pozycje) else None
            pola = " ".join(
                f"{'Q' if k == kol_krolowej else '.':>{szerokosc_kolumny}}"
                for k in range(self.rozmiar)
            )
            linie.append(f"{w:>{szerokosc_wiersza}}:  {pola}")

        stan = "OK" if self.czy_poprawne_rozmieszczenie() else "KONFLIKT"
        linie.append(f"Pozycje: {self.pozycje} | Królowe: {len(self)}/{self.rozmiar} | Stan: {stan}")
        return "\n".join(linie)

    def __iter__(self) -> Iterator[tuple[int, int]]:
        self._indeks_iteracji = 0
        return self

    def __next__(self) -> tuple[int, int]:
        if self._indeks_iteracji >= len(self.pozycje):
            raise StopIteration
        wiersz = self._indeks_iteracji
        kolumna = self.pozycje[wiersz]
        self._indeks_iteracji += 1
        return (wiersz, kolumna)

    def czy_bezpieczna_nowa_krolowa(self, kolumna: int) -> bool:
        if kolumna < 0 or kolumna >= self.rozmiar:
            return False
        nowy_wiersz = len(self.pozycje)
        if nowy_wiersz >= self.rozmiar:
            return False
        for wiersz, zajeta_kolumna in enumerate(self.pozycje):
            if zajeta_kolumna == kolumna:
                return False
            if abs(nowy_wiersz - wiersz) == abs(kolumna - zajeta_kolumna):
                return False
        return True

    def czy_poprawne_rozmieszczenie(self) -> bool:
        for i in range(len(self.pozycje)):
            for j in range(i + 1, len(self.pozycje)):
                w1, k1 = i, self.pozycje[i]
                w2, k2 = j, self.pozycje[j]
                if k1 == k2 or abs(w1 - w2) == abs(k1 - k2):
                    return False
        return True

    def z_nowa_krolowa(self, kolumna: int) -> "Plansza":
        return Plansza(self.pozycje + (kolumna,), rozmiar=self.rozmiar)

    def kandydaci_w_kolejnym_wierszu(self) -> Iterator[int]:
        if not self.czy_poprawne_rozmieszczenie():
            return
        if len(self.pozycje) >= self.rozmiar:
            return
        for kolumna in range(self.rozmiar):
            if self.czy_bezpieczna_nowa_krolowa(kolumna):
                yield kolumna

def rozwiazania_krolowych(plansza: Plansza | None = None) -> Iterator[Plansza]:
    aktualna = plansza if plansza is not None else Plansza(rozmiar=8)
    if not aktualna.czy_poprawne_rozmieszczenie():
        return

    if len(aktualna) == aktualna.rozmiar:
        yield aktualna
        return

    for kolumna in aktualna.kandydaci_w_kolejnym_wierszu():
        nastepna = aktualna.z_nowa_krolowa(kolumna)
        yield from rozwiazania_krolowych(nastepna)

def wczytaj_pozycje() -> tuple[int, ...] | None:
    tekst = input("Podaj kolumny królowych po przecinku (np. 1, 3, 0, 2 lub Enter dla pustej): ").strip()
    if tekst == "":
        return ()
    try:
        return tuple(int(element.strip()) for element in tekst.split(","))
    except ValueError:
        print("Niepoprawny format. Podaj liczby całkowite oddzielone przecinkami.")
        return None

def wykonaj_testy_l5_2() -> None:
    print("\n=== TESTY GENERATORA L5_2 (8 królowych) ===")

    # 1. Pobranie pierwszego rozwiązania z generatora
    gen = rozwiazania_krolowych(Plansza(rozmiar=8))
    pierwsze = next(gen)
    print("\n--- 1. Pierwsze rozwiązanie pobrane przez next() ---")
    print(pierwsze.rysuj(numer=1))

    # 2. Pobranie pierwszych 3 rozwiązań 
    print("\n--- 2. Pierwsze trzy rozwiązania ---")
    for nr, rozw in enumerate(rozwiazania_krolowych(Plansza(rozmiar=8)), start=1):
        if nr <= 3:
            print()
            print(rozw.rysuj(numer=nr))
        else:
            break

    # 3. Zliczenie i walidacja wszystkich rozwiązań
    wszystkie = list(rozwiazania_krolowych(Plansza(rozmiar=8)))
    poprawne_wszystkie = all(
        len(p) == 8 and p.czy_poprawne_rozmieszczenie()
        for p in wszystkie
    )
    print("\n--- 3. Podsumowanie weryfikacji ---")
    print(f"Liczba znalezionych rozwiązań: {len(wszystkie)} (oczekiwane: 92)")
    print(f"Wszystkie mają 8 królowych i brak konfliktów: {poprawne_wszystkie}")

def pokaz_wszystkie_92_rozwiazania() -> None:
    print("\n=== WSZYSTKIE 92 ROZWIĄZANIA DLA SZACHOWNICY 8x8 ===")
    licznik = 0
    for nr, plansza in enumerate(rozwiazania_krolowych(Plansza(rozmiar=8)), start=1):
        licznik += 1
        print()
        print(plansza.rysuj(numer=nr))

    print(f"\nWyświetlono łącznie {licznik} poprawnych rozwiązań.")

def main() -> None:
    while True:
        print("\n1 - ustaw królowe")
        print("2 - uruchom testy generatora L5_2 (pierwsze 3 plansze + weryfikacja liczby)")
        print("3 - znajdź i wyświetl wszystkie 92 rozwiązania (8x8)")
        print("4 - zakończ")

        wybor = input("Wybierz opcję: ").strip()

        if wybor == "1":
            pozycje = wczytaj_pozycje()
            if pozycje is not None:
                print()
                print(Plansza(pozycje=pozycje).rysuj())
        elif wybor == "2":
            wykonaj_testy_l5_2()
        elif wybor == "3":
            pokaz_wszystkie_92_rozwiazania()
        elif wybor == "4":
            break
        else:
            print("Niepoprawny wybór.")

if __name__ == "__main__":
    main()