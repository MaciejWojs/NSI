"""Wzorce odporności wokół przelew_zewnetrzny (blok P5)."""

import time

from API import ProcesorNiedostepny


def przelew_z_ponawianiem(
    bank,
    numer_z,
    numer_docelowy,
    kwota,
    procesor=None,
    maks_prob=3,
    czekaj=time.sleep,
):
    """Ponawia przelew zewnętrzny przy ProcesorNiedostepny (exponential backoff)."""
    for proba in range(1, maks_prob + 1):
        try:
            return bank.przelew_zewnetrzny(
                numer_z, numer_docelowy, kwota, procesor=procesor
            )
        except ProcesorNiedostepny:
            if proba == maks_prob:
                raise
            czekaj(2 ** (proba - 1))
