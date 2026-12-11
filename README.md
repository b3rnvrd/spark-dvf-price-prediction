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

## Results

To be completed.
