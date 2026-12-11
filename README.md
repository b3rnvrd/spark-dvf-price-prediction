# Spark DVF Price Prediction

End-to-end machine learning project on French real estate transactions (DVF), built with Apache Spark.
Goal: predict the price per square metre of apartments and houses from 2021-2025 sales.

Course project for CSC 5066 (Big Data Platforms), Télécom SudParis.

## Data

[DVF géolocalisées](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees), French open data published by the DGFiP (Etalab geolocated version).
Raw data is not versioned: notebook `01_ingestion` downloads it to Google Drive.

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

Notebooks 01 to 04 run on Google Colab (no install needed). The storage, vector search and MLOps layers run locally with Docker:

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

Spark runs inside the Jupyter container, so no local Java or Python setup is needed. The repo is mounted at `/home/jovyan/work`; Parquet outputs from Colab go in `data/parquet/` (git-ignored).

## Notebooks

| # | Notebook | Content |
|---|---|---|
| 01 | `01_ingestion.ipynb` | Download, Spark read, first look, partitioned Parquet |

## Results

To be completed.
