# GC-RTS: Simulation Toolkit for Low-Precision GNSS Time Series

Synthetic data generator accompanying the paper **"GC-RTS: A Cascaded Optimization Method for quasi-static Low-Precision GNSS Time Series."**  
The repository provides reproducible scripts and sample datasets that emulate realistic GNSS station behavior under multiple noise regimes.

## Repository Layout

```
Simulation-Data-Project/
|-- Simulation.py          # Core script that synthesizes GNSS coordinate time series
|-- TA0_dataset_{3,5,8}m.csv
|-- TB0_dataset_{3,5,8}m.csv
`-- README.md
```

- `Simulation.py` captures all physical assumptions (station coordinates, noise spectra, biases, sampling rate).
- CSV files are ready-to-use examples for two stations (`TA0`, `TB0`) under three RMS noise levels (3, 5, 8 m).

## Requirements

- Python 3.9 or newer
- `numpy`
- `pandas`

Install dependencies with:

```bash
pip install -r requirements.txt  # or: pip install numpy pandas
```

## Quick Start

1. **Generate data**

   ```bash
   python Simulation.py
   ```

   The script prints progress logs and writes CSV datasets to `WORK_DIR` (default: `C:\Users\23858\Desktop\test`). Change the path inside `Simulation.py` if you want to store files elsewhere.

2. **Inspect a dataset**

   ```python
   import pandas as pd

   df = pd.read_csv("TA0_dataset_3m.csv")
   print(df.head())
   ```

   Each file exposes columns: `t`, `X_true`, `Y_true`, `Z_true`, `X_obs`, `Y_obs`, `Z_obs`.

## How the Simulator Works

The generator mimics low-precision quasi-static GNSS observations:

- **Station geometry**: Fixed Earth-Centered Earth-Fixed coordinates define the "truth" for each station.
- **Colored noise model**: `generate_colored_noise` blends high-frequency white noise with low-frequency random walks to reproduce thermal noise, multipath, and atmospheric delays.
- **Axis-dependent behavior**: Horizontal components use smaller drift factors, while the vertical channel includes stronger wander, reflecting real-world GNSS vertical instability.
- **Bias injection**: Constant offsets emulate calibration errors and site-specific systematics; their magnitude scales with the noise level.
- **Sampling strategy**: 300 epochs spaced 30 seconds apart simulate a 2.5 hour quasi-static session suitable for testing the GC-RTS cascaded optimization pipeline.

These design choices allow qualitative evaluation of GC-RTS routines, including convergence diagnostics, sensitivity to drift, and robustness to bias.

## Configuration Guide

Open `Simulation.py` and adjust the following variables:

| Variable                  | Meaning                                                                                         |
|---------------------------|-------------------------------------------------------------------------------------------------|
| `WORK_DIR`                | Output directory for generated CSV files.                                                       |
| `stations_info`           | Dictionary of station IDs and their ECEF coordinates (meters).                                  |
| `noise_levels`            | List of target RMS noise magnitudes to explore (meters).                                        |
| `num_epochs`, `dt`        | Number of samples per run and sampling cadence in seconds.                                      |
| Drift factors per axis    | Control the weight of the random walk; higher values produce smoother yet drifting trajectories.|
| Bias scale multipliers    | Fractions (20%-70% of noise level) that regulate deterministic offsets per axis.                |

Commit any modifications so downstream experiments can link datasets to their configuration.

## Sample Datasets

Six CSV files are included for immediate testing:

- `TA0_dataset_{3,5,8}m.csv`
- `TB0_dataset_{3,5,8}m.csv`

Each file contains both true coordinates and noisy observations, enabling supervised evaluation, filtering experiments, or visualization.

## Reproducibility Tips

- Set `np.random.seed(...)` near the top of `Simulation.py` if deterministic regeneration is required for peer review.
- Track script version and parameters in your experiment logs; the inline comments describe every physical assumption for transparency.

## Citing

If you use this generator or the accompanying datasets in academic work, please cite:

```
@article{GC-RTS,
  title   = {GC-RTS: A Cascaded Optimization Method for quasi-static Low-Precision GNSS Time Series},
  author  = {Author Names},
  journal = {TBD},
  year    = {2025}
}
```

Update bibliographic fields once the article is formally published.

## Contact

For questions or suggestions, open an issue or contact the authors of the GC-RTS paper. Contributions (new station configurations, alternative noise models, etc.) are welcome via pull requests.
