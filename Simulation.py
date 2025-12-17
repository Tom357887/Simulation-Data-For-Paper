import numpy as np
import pandas as pd
import os

# -----------------------------------------------------------------------------
# 1) Global configuration describing the geodetic simulation scenario.
#    These constants act as physical assumptions that stay fixed across runs.
# -----------------------------------------------------------------------------
WORK_DIR = r"C:\Users\23858\Desktop\test"
if not os.path.exists(WORK_DIR):
    os.makedirs(WORK_DIR)

# Reference Earth-Centered Earth-Fixed (ECEF) positions (meters) for each
# simulated station. They represent the "truth" that the GNSS solution should
# converge to in the absence of noise and environmental errors.
stations_info = {
    'TA0': np.array([-2364335.6607, 4870281.4902, -3360806.4321]),
    'TB0': np.array([-2364333.7761, 4870287.3700, -3360809.2451])
}

# Target RMS noise levels (meters) that define different instrument qualities.
# These mimic common horizontal/vertical accuracies of GNSS positioning products.
noise_levels = [3, 5, 8]

# Number of observation epochs and the sampling interval (seconds).
# 300 samples spaced 30 s apart approximate a 2.5 hour static GNSS session.
num_epochs = 300
dt = 30


def generate_colored_noise(n_samples, target_std, drift_factor=0.3):
    """
    Create colored noise that superimposes thermal noise and low-frequency drift.

    Parameters
    ----------
    n_samples : int
        Length of the time series to simulate.
    target_std : float
        Desired standard deviation (meters) of the resulting noise.
    drift_factor : float
        Fraction of the power assigned to the drift (0=white noise, 1=pure drift).

    Physical meaning
    ----------------
    White-noise component represents high-frequency receiver/thermal noise.
    Random-walk component stands for slowly varying effects such as tropospheric
    delay mis-modelling and multipath. The mixture reproduces realistic GNSS
    coordinate trajectories where both phenomena coexist.
    """
    # High-frequency fluctuations centered on zero, similar to thermal noise.
    white_noise = np.random.normal(0, 1, n_samples)

    # Brownian motion capturing atmospheric/multipath drifts (integrated noise).
    random_walk = np.cumsum(np.random.normal(0, 1, n_samples))

    # Remove linear trend to keep the drift bounded and oscillating around zero.
    x = np.arange(n_samples)
    fit = np.polyfit(x, random_walk, 1)
    random_walk = random_walk - (fit[0] * x + fit[1])

    # Normalize drift variance so that drift_factor strictly controls its weight.
    std_rw = np.std(random_walk)
    if std_rw != 0:
        random_walk = random_walk / std_rw

    # Weighted sum: drift_factor regulates the amount of low-frequency wander.
    mixed_noise = (1 - drift_factor) * white_noise + drift_factor * random_walk

    # Enforce the desired physical noise level (meters).
    current_std = np.std(mixed_noise)
    if current_std == 0:
        return mixed_noise
    final_noise = mixed_noise / current_std * target_std

    return final_noise


print(f"Generating physically motivated synthetic data under {WORK_DIR} ...\n")

# -----------------------------------------------------------------------------
# 2) Iterate over stations and noise regimes to build independent CSV datasets.
# -----------------------------------------------------------------------------
for station_name, true_pos in stations_info.items():
    for noise_std in noise_levels:

        # Observation timeline expressed as seconds since the beginning.
        t = np.arange(num_epochs) * dt

        # True (noise-free) ECEF coordinates repeated for every epoch.
        X_true = np.full(num_epochs, true_pos[0])
        Y_true = np.full(num_epochs, true_pos[1])
        Z_true = np.full(num_epochs, true_pos[2])

        # ---------------------------------------------------------------------
        # Generate axis-dependent stochastic errors. Horizontal directions are
        # typically more stable, while the vertical axis is more sensitive to
        # atmosphere and satellite geometry, hence a higher drift_factor.
        # ---------------------------------------------------------------------
        noise_x = generate_colored_noise(num_epochs, noise_std, drift_factor=0.1)
        noise_y = generate_colored_noise(num_epochs, noise_std, drift_factor=0.1)
        noise_z = generate_colored_noise(num_epochs, noise_std, drift_factor=0.2)

        # ---------------------------------------------------------------------
        # Add quasi-static biases to mimic antenna calibration offsets or local
        # environmental effects. Scaling them by noise_std preserves realism:
        # noisier scenarios also tend to exhibit larger constant offsets.
        # ---------------------------------------------------------------------
        bias_x = np.random.uniform(-1, 1) * (noise_std * 0.5)
        bias_y = np.random.uniform(-1, 1) * (noise_std * 0.5)
        bias_z = np.random.uniform(-1, 1) * (noise_std * 0.7)

        # Observed coordinates equal truth + stochastic noise + deterministic bias.
        X_obs = X_true + noise_x + bias_x
        Y_obs = Y_true + noise_y + bias_y
        Z_obs = Z_true + noise_z + bias_z

        # Package everything into a tidy table ready for analysis or plotting.
        df = pd.DataFrame({
            't': t,
            'X_true': X_true, 'Y_true': Y_true, 'Z_true': Z_true,
            'X_obs': X_obs, 'Y_obs': Y_obs, 'Z_obs': Z_obs
        })

        # Persist the dataset for later comparison or model training.
        filename = f"{station_name}_dataset_{noise_std}m.csv"
        filepath = os.path.join(WORK_DIR, filename)
        df.to_csv(filepath, index=False)
        print(f"[OK] {filename} | Drift injected | Bias injected")
