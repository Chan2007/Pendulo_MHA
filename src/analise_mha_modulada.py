from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

from analise_mha import (
    DEFAULT_DATA_FILE,
    fator,
    movimento_amortecido,
    analise_tabela,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DATA_DIRECTORY = REPOSITORY_ROOT / "outputs" / "data"
OUTPUT_FIGURE_DIRECTORY = REPOSITORY_ROOT / "outputs" / "figures"


def pre_filtragem(df, coluna="x", num_desvios=2):
    media = df[coluna].mean()
    desvio = df[coluna].std()
    filtro = (df[coluna] >= media - num_desvios * desvio) & (
        df[coluna] <= media + num_desvios * desvio
    )
    return df[filtro].reset_index(drop=True)


def fit_desvio(t_data, x_data):
    if len(t_data) < 5:
        return np.inf, None

    a_initial = (np.max(x_data) - np.min(x_data)) / 2
    if a_initial == 0:
        a_initial = 1
    offset_initial = np.mean(x_data)

    zero_crossings = np.where(np.diff(np.sign(x_data - offset_initial)))[0]
    if len(zero_crossings) > 1:
        crossing_times = t_data[zero_crossings]
        period_estimate = 2 * np.mean(np.diff(crossing_times))
        if period_estimate > 0:
            c_initial = 2 * np.pi / period_estimate
        else:
            c_initial = 2 * np.pi / (t_data[-1] - t_data[0])
    else:
        time_span = t_data[-1] - t_data[0]
        c_initial = 2 * np.pi / time_span if time_span > 0 else 2 * np.pi

    initial_guess = [a_initial, 0.1, c_initial, 0.0, offset_initial]
    bounds = ([0, 0, 0, -np.inf, -np.inf], [np.inf] * 5)

    try:
        parameters, _ = curve_fit(
            movimento_amortecido,
            t_data,
            x_data,
            p0=initial_guess,
            bounds=bounds,
            maxfev=1000,
        )
    except (RuntimeError, ValueError):
        return np.inf, None

    ideal = movimento_amortecido(t_data, *parameters)
    standard_deviation = np.std(x_data - ideal)
    return standard_deviation, parameters


def analise_modulada(file_path=DEFAULT_DATA_FILE, num_points=30):
    file_path = Path(file_path)
    df = pd.read_csv(
        file_path,
        sep=",",
        decimal=",",
        skiprows=1,
        header=None,
        names=["t", "x"],
    )
    df = pre_filtragem(df, coluna="x", num_desvios=2)

    if len(df) < num_points:
        print(
            f"O arquivo {file_path} tem menos de {num_points} pontos "
            "após a pré-filtragem. Não é possível analisar."
        )
        return

    min_standard_deviation = np.inf
    best_parameters = None
    best_data_subset = None
    best_start_index = -1

    for start_index in range(len(df) - num_points + 1):
        subset = df.iloc[start_index : start_index + num_points]
        t_subset = subset["t"].values
        x_subset = subset["x"].values
        standard_deviation, parameters = fit_desvio(t_subset, x_subset)

        if standard_deviation < min_standard_deviation:
            min_standard_deviation = standard_deviation
            best_parameters = parameters
            best_data_subset = subset
            best_start_index = start_index

    if best_parameters is None:
        print(f"Não foi possível ajustar os dados de {file_path}.")
        return

    period = 2 * np.pi / best_parameters[2]
    print(f"\n--- Análise modulada: {file_path.name} ---")
    print(f"Melhor desvio padrão encontrado: {min_standard_deviation:.4f}")
    print(f"Início do subconjunto: índice {best_start_index}")
    print("Coeficientes do MHA ajustados:")
    print(f"  a: {best_parameters[0]:.4f}")
    print(f"  b: {best_parameters[1]:.4f}")
    print(f"  c: {best_parameters[2]:.4f} rad/s")
    print(f"  d: {best_parameters[3]:.4f} rad")
    print(f"  Offset: {best_parameters[4]:.4f}")
    print(f"  Fator de qualidade: {np.mean(fator(best_parameters[1], period)):.4f}")

    OUTPUT_DATA_DIRECTORY.mkdir(parents=True, exist_ok=True)
    output_csv = OUTPUT_DATA_DIRECTORY / "dados_mha_modulados.csv"
    best_data_subset.to_csv(output_csv, index=False)
    print(f"Planilha salva em: {output_csv}")

    plt.figure(figsize=(10, 6))
    plt.plot(best_data_subset["t"], best_data_subset["x"], "o", label="Dados selecionados")
    t_fit = np.linspace(best_data_subset["t"].min(), best_data_subset["t"].max(), 200)
    x_fit = movimento_amortecido(t_fit, *best_parameters)
    plt.plot(t_fit, x_fit, "r--", label="Ajuste MHA")
    plt.title(
        f"Ajuste MHA para {file_path.name} ({num_points} melhores pontos)"
    )
    plt.xlabel("Tempo (s)")
    plt.ylabel("Posição")
    plt.legend()
    plt.grid(True)

    OUTPUT_FIGURE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    plot_file = OUTPUT_FIGURE_DIRECTORY / "grafico_pontos.png"
    plt.savefig(plot_file)
    plt.close()
    print(f"Gráfico do ajuste salvo como {plot_file}")


if __name__ == "__main__":
    analise_tabela()
    analise_modulada()
