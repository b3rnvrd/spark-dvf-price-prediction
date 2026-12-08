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

## Notebooks

| # | Notebook | Content |
|---|---|---|
| 01 | `01_ingestion.ipynb` | Download, Spark read, first look, partitioned Parquet |

## Results

To be completed.
