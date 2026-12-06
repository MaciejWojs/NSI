import random

import pytest

from API import BankSystem, ProcesorNiedostepny, ZewnetrznyProcesor
from odpornosc import przelew_z_ponawianiem

NR = "1234567895"
NR_ZEWN = "9999999999"


class ProcesorKolejka:
    """Procesor o zadanym ciągu sukcesów i porażek."""

    def __init__(self, awarie):
        self._awarie = list(awarie)
        self.licznik_wywolan = 0

    def wyslij_przelew(self, numer_konta_docelowego, kwota):
        self.licznik_wywolan += 1
        if self._awarie.pop(0):
            raise ProcesorNiedostepny("Zewnetrzny procesor platnosci nie odpowiada")
        return {
            "status": "zaksiegowano",
            "numer_referencyjny": f"REF{self.licznik_wywolan:06d}",
        }


def _bank():
    bank = BankSystem()
    bank.utworz_konto(NR, "Jan Kowalski", saldo_poczatkowe=1000)
    return bank


def test_naiwny_przelew_zawsze_pada_przy_p_jeden():
    bank = _bank()
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0, generator=random.Random(1)
    )
    with pytest.raises(ProcesorNiedostepny):
        bank.przelew_zewnetrzny(NR, NR_ZEWN, 100, procesor=procesor)
    assert procesor.licznik_wywolan == 1
    assert bank.konta[NR].saldo == 1000


def test_retry_powodzenie_po_dwoch_awariach():
    bank = _bank()
    procesor = ProcesorKolejka([True, True, False])
    oczekiwania = []

    def czekaj(sekundy):
        oczekiwania.append(sekundy)

    wynik = przelew_z_ponawianiem(
        bank, NR, NR_ZEWN, 100, procesor=procesor, czekaj=czekaj
    )
    assert wynik["status"] == "zaksiegowano"
    assert procesor.licznik_wywolan == 3
    assert oczekiwania == [1, 2]
    assert bank.konta[NR].saldo == 900


def test_retry_po_trzech_awariach_zglasza_wyjatek():
    bank = _bank()
    procesor = ZewnetrznyProcesor(
        prawdopodobienstwo_awarii=1.0, generator=random.Random(1)
    )
    oczekiwania = []

    def czekaj(sekundy):
        oczekiwania.append(sekundy)

    with pytest.raises(ProcesorNiedostepny):
        przelew_z_ponawianiem(
            bank, NR, NR_ZEWN, 100, procesor=procesor, czekaj=czekaj
        )
    assert procesor.licznik_wywolan == 3
    assert oczekiwania == [1, 2]
    assert bank.konta[NR].saldo == 1000
