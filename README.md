# Spark DVF Price Prediction

End-to-end machine learning project on French real estate transactions (DVF), built with Apache Spark.
Goal: predict the price per square metre of apartments and houses from 2021-2025 sales.

Course project for CSC 5066 (Big Data Platforms), Télécom SudParis.

## Data

[DVF géolocalisées](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees), French open data published by the DGFiP (Etalab geolocated version).
Raw data is not versioned: notebook `01_ingestion` downloads it to `data/raw/` (git-ignored).

## Stack

| Layer | Tools |
|---|---|
| Processing | Apache Spark (PySpark), Parquet |
| Privacy | GDPR-oriented anonymisation, k-anonymity checks |
| Storage | MongoDB (transactions as documents), PostgreSQL (reference data, final table) |
| Vector search | pgvector (comparable sales, kNN baseline) |
| ML | Spark MLlib (Linear Regression, Random Forest, GBT, cross-validation) |
| MLOps | MLflow (tracking, model registry) |
| GPU | Google Colab + RAPIDS (cuDF, cuML) |

## Local stack

Everything runs locally with Docker, except the RAPIDS GPU benchmark (Google Colab):

| Service | Image | URL |
|---|---|---|
| PostgreSQL + pgvector | `pgvector/pgvector:pg17` | `localhost:5432` |
| MongoDB | `mongo:8` | `localhost:27017` |
| MLflow tracking server | `ghcr.io/mlflow/mlflow` | http://localhost:5001 (5000 is taken by AirPlay on macOS) |
| Jupyter + PySpark (Java 17) | `quay.io/jupyter/pyspark-notebook` | http://localhost:8888 (Spark UI on :4040) |

```bash
cp .env.example .env        # then edit the passwords
docker compose up -d
```

Optional local virtual environment (database clients, quick checks, plots):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Spark runs inside the Jupyter container, so no local Java or Python setup is needed. The repo is mounted at `/home/jovyan/work`: open the notebooks from Jupyter (http://localhost:8888), they write their outputs to `data/parquet/` (git-ignored).
Spark driver memory is set by `SPARK_DRIVER_MEMORY` in `.env` (default 4g). The whole stack fits in about 11 GB of Docker memory; run one notebook at a time (each one stops its Spark session at the end).

## Project layout

```
├── 0X_*.ipynb          notebooks, run in order
├── src/session.py      shared paths and Spark session
├── infra/postgres/     database init script
├── data/               raw files and Parquet outputs (git-ignored)
└── secrets/            hashing salt (git-ignored)
```

## Notebooks

| # | Notebook | Content |
|---|---|---|
| 01 | `01_ingestion.ipynb` | Download, Spark read, first look, partitioned Parquet |
| 02 | `02_pseudonymization.ipynb` | Data minimization: identifier suppression, salted hash of the transaction ID |
| 03 | `03_cleaning.ipynb` | One row per dwelling sale, price per m², outlier filtering |
| 04 | `04_anonymization.ipynb` | Local generalization, k-anonymity (k = 5), commune aggregate table |
| 05 | `05_storage.ipynb` | Transactions as documents in MongoDB, anonymous dataset and communes in PostgreSQL (JDBC), pushed-down queries |
| 06 | `06_modeling.ipynb` | Spark MLlib: Linear Regression, Random Forest, GBT with cross-validation, MLflow tracking and model registry |
| 07 | `07_vector_search.ipynb` | pgvector: comparable sales with an HNSW index, kNN price estimate compared with the GBT model |
| 08 | `08_rapids_benchmark.ipynb` | Google Colab (T4 GPU): Spark vs pandas / scikit-learn vs RAPIDS cuDF / cuML |
| 09 | `09_visualizations.ipynb` | Charts of prices, communes, departments and model errors (Spark aggregations, matplotlib), saved to `figures/` |

Notebook 08 runs on Google Colab. Export the anonymized dataset to a single Parquet file (`data/dvf_anon.parquet`), upload it to a `spark-dvf-price-prediction` folder in Google Drive, then open the notebook in Colab with a GPU runtime.

## Results

### Data preparation

| Step | Rows |
|---|---:|
| Raw DVF rows (2021-2025) | 18,367,240 |
| Distinct transactions | 6,683,966 |
| Single-dwelling sales after cleaning | 3,523,766 |
| After k-anonymity (k = 5, suppression) | 3,459,453 |

Cleaned data: 1,787,154 house sales (median 2,155 €/m², 91 m²) and 1,736,612 apartment sales (median 3,375 €/m², 56 m²).
Anonymization: location generalized to the commune (at least 500 sales) or the department, year of sale, 25 m² area bins; records in groups smaller than 5 are suppressed (1.83%).

### Price per m² prediction (test set: 691,742 sales)

| Model | RMSE (€/m²) | MAE (€/m²) | MAPE | R² | Training time |
|---|---:|---:|---:|---:|---:|
| GBT | 1,174 | 781 | 33.9% | 0.751 | 76 s |
| Random Forest | 1,205 | 803 | 34.9% | 0.738 | 75 s |
| Linear Regression | 1,252 | 841 | 36.5% | 0.717 | 6 s |

The GBT model is registered in MLflow as `dvf-price-m2`. Location (target-encoded) is by far the most important feature (0.72).

### Comparable sales with pgvector (2,000 sales from 2025)

| Method | RMSE (€/m²) | MAE (€/m²) | MAPE |
|---|---:|---:|---:|
| kNN on comparables (K = 10, HNSW) | 1,155 | 775 | 33.3% |
| GBT | 1,109 | 753 | 31.3% |

1,087,723 vectors, HNSW index built in 36 s; a filtered query runs in about 2 ms.

### Spark vs pandas vs RAPIDS (same Colab T4 machine, seconds)

| Task | Spark (CPU) | pandas / scikit-learn (CPU) | cuDF / cuML (GPU) |
|---|---:|---:|---:|
| Read parquet | 25.06 | 2.08 | 0.35 |
| Group-by: stats per location | 8.91 | 0.50 | 0.19 |
| Target encoding (group-by + join) | 9.11 | 1.26 | 0.14 |
| Random forest: fit + predict | 206.33 | 71.89 | 4.99 |

Same accuracy for the three random forests (MAE 796, 798 and 809 €/m²). On a single machine with data that fits in memory, Spark is the slowest; its value lies in the full pipeline on 18M raw rows and in scaling out on a cluster.
