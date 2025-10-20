# 🎧 Spotify AWS Airflow Data Pipeline

End-to-end data pipeline orchestrated with **Apache Airflow on EC2**, ingesting a Spotify user's top-listened tracks and storing them in a scalable AWS data lake (S3) for further analysis. The solution leverages multiple AWS services, including **S3, Lambda, Glue, and Athena**, to enable a clean and queryable dataset.

---

## 🚀 **Architecture Overview**

This pipeline runs on a **monthly schedule**:

1. **Airflow (EC2)** calls the **Spotify API** and stores the raw JSON response in **Amazon S3 (Raw Zone)**.
2. The file creation event in S3 **triggers an AWS Lambda function**.
3. **Lambda performs ETL**, cleaning and transforming the data, then writes the processed output to **S3 (Processed Zone)**.
4. A **Glue Data Catalog table** is created/updated over the processed data.
5. The curated dataset can be queried using **Amazon Athena**.

---

## 🏗️ **Architecture Diagram**

### PNG Diagram (recommended for GitHub)
![Architecture Diagram](assets/architecture.png)

### ASCII fallback (for text-only viewers)

Spotify API
│
▼
EC2 (Airflow, Monthly Trigger)
│
▼
S3 Raw Zone ──► S3 Event Trigger ──► Lambda ETL
│
▼
S3 Processed Zone
│
▼
Glue Data Catalog
│
▼
Athena

---

## 🧰 **AWS Services Used**

| Service | Purpose |
|---------|---------|
| **EC2** | Hosts Airflow (scheduler & webserver) |
| **Airflow** | Orchestrates the monthly ingestion |
| **S3** | Data Lake (Raw + Processed zones) |
| **Lambda** | ETL transformation triggered by S3 events |
| **Glue Catalog** | Metadata layer for Athena |
| **Athena** | SQL query engine |
| **CloudWatch** | Logs & monitoring |

---

## 📌 **Data Flow Summary**

Spotify API → Airflow (EC2) → S3 Raw → Lambda ETL → S3 Processed → Glue Catalog → Athena


---

## 📁 **Folder Structure**

spotify-aws-data-pipeline/
│
├── airflow/
│ ├── spotify_top_tracks_dag.py
│ └── spotify_utils.py
│
├── token_spotify.py ← (script used once for refresh token)
│
├── assets/
│ ├── architecture.png
│ └── airflow_dag_view.png
└── README.md


---

## ⚙️ **Airflow DAG (Logic Summary)**

| Task | Description |
|--------|------------|
| `get_spotify_token` | Refreshes Spotify token |
| `get_top_tracks` | Calls Spotify API and retrieves user top tracks |
| `save_raw_to_s3` | Writes JSON file to S3 (Raw zone) |

> After `save_raw_to_s3`, an **S3 event triggers Lambda**, continuing the ETL flow.

---

## 📌 **Airflow DAG (Graph View)**

Below is the execution flow as seen in the Airflow UI:

![Airflow DAG](assets/airflow_dag_view.png)

**Task flow:**  
`get_spotify_token → get_top_tracks → save_raw_to_s3`

---

## ▶️ **How to Run**

### **Prerequisites**
- AWS Account + IAM Role with S3/Lambda/Glue/Athena access
- EC2 Ubuntu instance with Airflow installed
- Spotify API credentials

### **Execution**
1. Upload the DAG to your Airflow `airflow/` folder
2. Ensure environment variables are loaded via `.env` or system environment
3. Trigger the DAG manually or wait for the monthly schedule
4. Lambda handles ETL automatically after S3 upload
5. Query results from Athena

---

## 🚧 **Future Improvements**
- Add CI/CD with GitHub Actions
- Create Quality Checks with AWS Deequ or Great Expectations
- Add a Data Quality step in Airflow
- Connect processed data to QuickSight or Power BI dashboards

---

## 📄 **License**
MIT License

---

### ✅ *Pipeline ready for cloud-scale analytics.*
