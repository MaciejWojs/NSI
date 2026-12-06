"""Dopasowanie modelu Goel-Okumoto do usterki_historyczne.csv."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "docs" / "laby" / "usterki_historyczne.csv"
WYKRES = ROOT / "Raporty" / "NSI_RAPORT_8" / "assets" / "01-wymagania" / "goel_okumoto.png"
WYNIKI = ROOT / "Raporty" / "NSI_RAPORT_8" / "kod" / "goel_okumoto.txt"


def model_goel_okumoto(t, N, b):
    return N * (1 - np.exp(-b * t))


def main():
    czasy = []
    with open(CSV, encoding="utf-8") as f:
        for wiersz in csv.DictReader(f):
            czasy.append(float(wiersz["czas_wykrycia_h"]))

    czasy.sort()
    t_dane = np.array(czasy)
    m_dane = np.arange(1, len(czasy) + 1)

    parametry, kowariancja = curve_fit(
        model_goel_okumoto, t_dane, m_dane, p0=[50, 0.02]
    )
    N_est, b_est = parametry
    bledy = np.sqrt(np.diag(kowariancja))
    pozostale = N_est - len(czasy)
    t_max = t_dane.max()
    m_na_koncu = model_goel_okumoto(t_max, N_est, b_est)

    linie = [
        f"Oszacowane N = {N_est:.1f}, b = {b_est:.4f}",
        f"Odchylenie std. N = {bledy[0]:.2f}, b = {bledy[1]:.5f}",
        f"Usterki znalezione dotychczas: {len(czasy)}",
        f"Szacowana liczba pozostalych: {pozostale:.1f}",
        f"m(t_max={t_max:.2f} h) = {m_na_koncu:.1f}",
        f"m(infty) = N = {N_est:.1f}",
    ]
    tekst = "\n".join(linie) + "\n"
    print(tekst, end="")
    WYNIKI.parent.mkdir(parents=True, exist_ok=True)
    WYNIKI.write_text(tekst, encoding="utf-8")

    t_krzywa = np.linspace(0, t_max * 1.15, 400)
    m_krzywa = model_goel_okumoto(t_krzywa, N_est, b_est)

    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
    ax.plot(t_dane, m_dane, "o", color="black", markersize=4, label="obserwacje")
    ax.plot(
        t_krzywa,
        m_krzywa,
        color="black",
        linewidth=1.2,
        label=rf"$m(t)={N_est:.1f}\,(1-e^{{-{b_est:.4f}\,t}})$",
    )
    ax.axhline(N_est, color="0.5", linestyle="--", linewidth=0.9, label=rf"$N={N_est:.1f}$")
    ax.set_xlabel("Czas wykrycia [h]")
    ax.set_ylabel("Skumulowana liczba usterek")
    ax.legend(frameon=False)
    ax.set_xlim(0, t_max * 1.15)
    ax.set_ylim(0, max(N_est, m_dane.max()) * 1.12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    WYKRES.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(WYKRES)
    plt.close(fig)


if __name__ == "__main__":
    main()
