# ACF-MAAR

**Autocorrelation-guided multi-window and AutoML-based adaptable regression**

Code and results for the paper

> S. Palathingal and E. D. Raj, *Autocorrelation-Based Sequential Change-Point Detection and Model Adaptation in Data Streams*, submitted to *Sequential Analysis* (revision, manuscript SQA-267778185).

The paper has two parts:

1. **A monitoring chart for changes in dependence.** For each window of a stream (one week on the real data), the statistic $D^2$ compares the sample autocorrelation profile with a Phase I reference, using Bartlett weights. Its null limit is a weighted sum of chi-square variables (Proposition 3.1). The control limit is a scaled chi-square limit, calibrated conditionally on Phase I in one of three ways: sieve bootstrap, Phase I subsampling or a pooled reference. A self-starting version confirms a change after two consecutive signals and then re-estimates Phase I.
2. **ACF-MAAR, a decision rule for updating a forecaster.** The forecasting model is level-free, and its lags are chosen from the sample ACF. A tiered AutoML search picks the model, first from 8 linear models and then from 4 nonlinear ones. A confirmed change of dependence triggers a quick refit at once (Tier 1), and a full re-selection of lags and model class after 12 weeks of post-change data (Tier 2, "the gate"). ADWIN, run on daily errors, triggers Tier 1 only.

## Repository layout

```
notebooks/
  1_simulation/     Section 5: simulation study (Tables 1 to 5)
  2_real_data/      Section 6: data, monitoring and forecasting (Tables 6 and 7, Figure 1)
results/
  simulation/       CSV files behind Tables 1 to 5
  monitoring/       CSV files behind Table 6 and Figure 1, and Figure 1 itself
  forecasting/      CSV files behind Table 7 and the text of Section 6.3
scripts/
  make_figure1.py   redraws Figure 1 from results/monitoring
```

## Where each result in the paper comes from

| Paper | Notebook | Result files |
|---|---|---|
| Table 1 (size of a single comparison) | `1_simulation/01_Part1_Simulation.ipynb`, `02_Part1b_ARL.ipynb` | `S1b_chi2_vs_bootstrap.csv` (chi-square column), `S1c_block_bootstrap_size.csv` (scaled chi-square column; also the 0.01 and 0.05 levels in Section 5.2), `S1a_size_single_boundary.csv` (plug-in full matrix, Section 5.2) |
| Table 2 (in-control ARL), unconditional and sieve bootstrap columns | `1_simulation/03_Part1c_ARL_conditional.ipynb` | `S2a_in_control_ARL_conditional_vs_unconditional.csv` |
| Table 2, subsampling column | `1_simulation/06_Part1f_Subsampling.ipynb` | `S2a_in_control_ARL_subsampling.csv` |
| Table 2, pooled reference column | `1_simulation/07_Part1g_PooledReference.ipynb` | `S2a_pooled_reference_subsampling.csv` |
| Table 3 (detection delay) | `1_simulation/04_Part1d_Delay_KM.ipynb` | `S2b_out_of_control_delay_conditional_KM.csv` |
| Table 4 (comparison with residual charts) | `1_simulation/05_Part1e_Comparison_MackeyGlass.ipynb` | `S2c_comparison_residual_charts.csv` |
| Table 5 (Mackey–Glass) | `1_simulation/05_Part1e_Comparison_MackeyGlass.ipynb`, `06_Part1f_Subsampling.ipynb` | `S3_mackey_glass.csv`, `S3_mackey_glass_calibrations.csv` |
| Section 6.1 (data) | `2_real_data/2a_Data.ipynb` | |
| Table 6 and Section 6.2 (monitoring) | `2_real_data/2b_ACF_chart.ipynb` | `R1_alert_summary.csv`, `R1_calibration.csv`, `R1_phase1_sensitivity.csv`, `R2_event_alignment.csv`, `R3_residual_chart_comparison.csv`, `R3_residual_chart_signals.csv`, `R4_self_starting_changes.csv`, `R4_self_starting_weekly.csv` |
| Figure 1 | `2_real_data/2b_ACF_chart.ipynb`, then `scripts/make_figure1.py` | `R1_<stream>_weekly.csv`, `R4_self_starting_changes.csv`, `Figure1_weekly_D2.pdf` |
| Table 7 and Section 6.3 (forecasting) | `2_real_data/2c_Adaptation.ipynb` | `R6_forecast_summary.csv` (errors, numbers of updates, fitting time), `R6_dm_tests.csv` (Diebold–Mariano tests), `R6_after_changes.csv` (12 weeks after each change), `R6_automl_choices.csv` (models chosen), `R6_triggers.csv`, `R6_adaptation_events.csv`, `part2c_config.json` (settings) |

## Data

All three streams used in the paper are public. Notebook `2a_Data.ipynb` downloads and prepares them.

| Stream | Source | Period | Resolution |
|---|---|---|---|
| AEMO NSW | Australian Energy Market Operator, aggregated price and demand data, region NSW1 | Jan 2023 to Dec 2025 | 5-minute values averaged to 30 minutes |
| Household | UCI Machine Learning Repository, *Individual Household Electric Power Consumption* (doi:10.24432/C58K54) | Dec 2006 to Nov 2010 | 1-minute values averaged to 15 minutes |
| ETTm1 | ETDataset, oil temperature of an electricity transformer (Zhou et al., 2021) | Jul 2016 to Jun 2018 | 15 minutes |

The Household file is read from Google Drive. Download `household_power_consumption.zip` from the UCI repository and place it at `MyDrive/AFC_MAAR/household_power_consumption.zip`, or change the path in the notebook.

The notebooks also prepare a fourth stream, hourly air temperature from the MPI-BGC weather station in Jena (2024 to 2025). It was explored during the revision but is not used in the paper. Some monitoring result files contain rows for it (`Jena_weather`).

## Running the notebooks

The notebooks were run in Google Colab (CPU runtime). Open a notebook in Colab and choose **Runtime → Run all**. The notebooks mount Google Drive and write their results to `MyDrive/ACF_MAAR_SQA/results/`. The exception is `07_Part1g_PooledReference.ipynb`, which writes to `results/simulation/` in the working folder. The files in `results/` of this repository are the outputs of the runs reported in the paper.

Each simulation notebook also loads the results of the earlier ones, so run them in numbered order. Approximate run times on a Colab CPU runtime: each simulation notebook takes from a few minutes to about half an hour; `2b_ACF_chart` takes a few minutes; `2c_Adaptation` takes about two hours. Run the Part 2 notebooks in order (2a, 2b, 2c): 2c reads the change weeks found by 2b.

For a local run:

```bash
pip install -r requirements.txt
```

The Colab-specific lines (`from google.colab import drive` and the `/content/drive/...` paths) must then be replaced by local paths.

## Main settings

| Setting | Value | Paper |
|---|---|---|
| Monitoring window $n$ | one calendar week | Section 2.1 |
| Number of lags $L$ | one day ($L \le n/4$) | Sections 3.1 and 6.1 |
| Phase I | 12 weeks, pooled reference | Section 3.4 |
| Level $\alpha$ | 0.01 per window | Section 6.1 |
| Confirmation | 2 consecutive signals | Section 3.5 |
| Tier 1 refit window | 2 weeks | Section 4.2 |
| Tier 2 re-selection | 12 weeks after a confirmed change | Section 4.3 |
| Tier 2a exit rule | best linear CV error at most 0.9 times the naive error | Section 4.1 |
| ADWIN | daily mean absolute error, delta = 0.002 | Section 4.2 |

## Citation

```bibtex
@article{palathingal_acfmaar,
  title   = {Autocorrelation-Based Sequential Change-Point Detection and Model Adaptation in Data Streams},
  author  = {Palathingal, Shahad and Raj, Ebin Deni},
  journal = {Sequential Analysis},
  note    = {Under review},
  year    = {2026}
}
```

## License

MIT License, see [`LICENSE`](LICENSE).
