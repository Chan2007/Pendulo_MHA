from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_FILE = REPOSITORY_ROOT / "data" / "raw" / "dados_mha.csv"
OUTPUT_DIRECTORY = REPOSITORY_ROOT / "outputs" / "figures"


def fator(b, t):
    denominator = -np.expm1(-2 * b * t)
    return np.where(denominator == 0, np.inf, 2 * np.pi / denominator)


def movimento_amortecido(t, a, b, c, d, offset):
    return a * np.exp(-b * t) * np.cos(c * t - d) + offset


def analise_tabela(file_path=DEFAULT_DATA_FILE):
    file_path = Path(file_path)
    df = pd.read_csv(
        file_path,
        sep=",",
        decimal=",",
        skiprows=1,
        header=None,
        names=["t", "x"],
    )
    t_data = df["t"].values
    x_data = df["x"].values

    a_initial = (np.max(x_data) - np.min(x_data)) / 2
    offset_initial = np.mean(x_data)
    if len(t_data) > 1 and (t_data[-1] - t_data[0]) > 0:
        c_initial = 2 * np.pi / (t_data[-1] - t_data[0]) * 5
    else:
        c_initial = 2 * np.pi

    initial_guess = [a_initial, 0.1, c_initial, 0.0, offset_initial]
    bounds = ([0, 0, 0, -np.inf, -np.inf], [np.inf] * 5)

    try:
        parameters, _ = curve_fit(
            movimento_amortecido,
            t_data,
            x_data,
            p0=initial_guess,
            bounds=bounds,
            maxfev=5000,
        )
    except RuntimeError as error:
        raise RuntimeError(
            "Não foi possível ajustar a curva MHA. Verifique os dados "
            "ou as estimativas iniciais."
        ) from error

    a_fit, b_fit, c_fit, d_fit, offset_fit = parameters
    period = 2 * np.pi / c_fit

    print(f"\n--- Análise completa da tabela: {file_path.name} ---")
    print("Coeficientes do MHA ajustados:")
    print(f"  a (Amplitude inicial): {a_fit:.4f}")
    print(f"  b (Coeficiente de amortecimento): {b_fit:.4f}")
    print(f"  c (Frequência angular): {c_fit:.4f} rad/s")
    print(f"  d (Fase): {d_fit:.4f} rad")
    print(f"  Offset (Posição de equilíbrio): {offset_fit:.4f}")
    print(f"  Fator de qualidade: {np.mean(fator(b_fit, period)):.4f}")

    plt.figure(figsize=(10, 6))
    plt.plot(t_data, x_data, label="Dados originais", alpha=0.7)
    t_fit = np.linspace(t_data.min(), t_data.max(), 500)
    x_fit = movimento_amortecido(t_fit, *parameters)
    plt.plot(t_fit, x_fit, label="Ajuste MHA", color="red", linestyle="--")
    plt.title("Ajuste de MHA para os dados do pêndulo")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Posição")
    plt.legend()
    plt.grid(True)

    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    plot_file = OUTPUT_DIRECTORY / "analise_total.png"
    plt.savefig(plot_file)
    plt.close()
    print(f"Gráfico do ajuste salvo como {plot_file}")


if __name__ == "__main__":
    analise_tabela()
