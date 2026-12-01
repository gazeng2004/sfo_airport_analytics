import pdfplumber
from pathlib import Path
import pandas as pd
import re
from datetime import datetime
import time

class SFOAirportStatistics:

    def __init__(self, pdf_path, report_date):
        self.pdf_path = Path(pdf_path)
        self.report_date = report_date

        self.monthly_df = pd.DataFrame()
        self.fytd_df = pd.DataFrame()

    def extract_tables(self):
        monthly_records = []
        fytd_records = []
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_number, page in enumerate(pdf.pages, start=1):
                page_clean = page.dedupe_chars()
                tables = page_clean.extract_tables()
                for table_number, table in enumerate(tables, start=1):
                    for row in table:
                        if not row or not row[0]:
                            continue
                        if len(row) < 8:
                            continue
                        monthly_records.append({
                            "Metric_Raw": row[0],
                            "Current": row[1],
                            "Previous": row[2],
                            "Change": row[3],
                            "Report_Date": self.report_date,
                            "Source_File": self.pdf_path.name,
                            "Page_Number": page_number,
                            "Table_Number": table_number
                        })

                        fytd_records.append({
                            "Metric_Raw": row[0],
                            "Current": row[5],
                            "Previous": row[6],
                            "Change": row[7],
                            "Report_Date": self.report_date,
                            "Source_File": self.pdf_path.name,
                            "Page_Number": page_number,
                            "Table_Number": table_number
                        })
        self.monthly_df = pd.DataFrame(monthly_records)
        self.fytd_df = pd.DataFrame(fytd_records)
        self._basic_data_cleaning()
        return self.monthly_df, self.fytd_df

    def _basic_data_cleaning(self):
        for df in [self.monthly_df, self.fytd_df]:
            for col in ["Current", "Previous"]:
                df[col] = pd.to_numeric(
                    df[col]
                    .astype("string")
                    .str.replace(",", "", regex=False)
                    .str.replace(" ", "", regex=False),
                    errors="coerce"
                )
            df["Change"] = pd.to_numeric(
                df["Change"]
                .astype("string")
                .str.replace("%", "", regex=False)
                .str.replace(",", "", regex=False)
                .str.replace(" ", "", regex=False),
                errors="coerce"
            ) / 100

    @property
    def monthly_data(self):
        return self.monthly_df

    @property
    def fytd_data(self):
        return self.fytd_df

def validate_metrics(df, expected_metrics):
    actual_metrics = set(
        df["Metric_Raw"].dropna().unique()
    )
    missing = expected_metrics - actual_metrics
    unexpected = actual_metrics - expected_metrics
    return {
        "passed": len(unexpected) == 0,
        "missing": missing,
        "unexpected": unexpected
    }

def validate_numeric(df):
    invalid_current = df[df["Current"].isna()]
    invalid_previous = df[df["Previous"].isna()]
    invalid_change = df[df["Change"].isna()]

    return {
        "invalid_current": len(invalid_current),
        "invalid_previous": len(invalid_previous),
        "invalid_change": len(invalid_change),

        "current_details": invalid_current[
            ["Metric_Raw", "Source_File", "Report_Date",
             "Page_Number", "Table_Number"]
        ],

        "previous_details": invalid_previous[
            ["Metric_Raw", "Source_File", "Report_Date",
             "Page_Number", "Table_Number"]
        ],

        "change_details": invalid_change[
            ["Metric_Raw", "Source_File", "Report_Date",
             "Page_Number", "Table_Number"]
        ]
    }

def extract_all_pdfs(pdf_folder):
    monthly_dfs = []
    fytd_dfs = []
    validation_results = []
    start_time = time.time()
    pdf_files = sorted(pdf_folder.glob("*.pdf"))
    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")
        match = re.search(
            r"(\d{4})_([A-Za-z]{3})",
            pdf_path.stem
        )

        if not match:
            print(f"Invalid filename: {pdf_path.name}")
            continue

        year = int(match.group(1))
        month_str = match.group(2)

        report_date = datetime.strptime(
            f"{month_str} {year}",
            "%b %Y"
        )

        try:

            stats = SFOAirportStatistics(
                pdf_path=pdf_path,
                report_date=report_date
            )

            monthly_df, fytd_df = stats.extract_tables()

            if monthly_df.empty or fytd_df.empty:
                raise ValueError("No extracted records")

            monthly_dfs.append(monthly_df)
            fytd_dfs.append(fytd_df)

            validation_results.append({
                "Source_File": pdf_path.name,
                "Status": "Success",
                "Monthly_Rows": len(monthly_df),
                "FYTD_Rows": len(fytd_df),
                "Error": None
            })

        except Exception as e:

            print(f"Error processing {pdf_path.name}: {e}")

            validation_results.append({
                "Source_File": pdf_path.name,
                "Status": "Failed",
                "Monthly_Rows": 0,
                "FYTD_Rows": 0,
                "Error": str(e)
            })

    # Combine extracted datasets
    monthly_all = (
        pd.concat(monthly_dfs, ignore_index=True)
        if monthly_dfs else pd.DataFrame()
    )
    fytd_all = (
        pd.concat(fytd_dfs, ignore_index=True)
        if fytd_dfs else pd.DataFrame()
    )
    validation_df = pd.DataFrame(validation_results)
    elapsed_time = time.time() - start_time
    print("\nExtraction completed.")
    print(f"PDFs found: {len(pdf_files)}")
    print(f"PDFs processed: {(validation_df['Status'] == 'Success').sum()}")
    print(f"PDFs failed: {(validation_df['Status'] == 'Failed').sum()}")
    print(f"Time elapsed: {elapsed_time:.2f} seconds")
    return monthly_all, fytd_all, validation_df

if __name__ == "__main__":
    PDF_FOLDER = Path("../data/raw")
    OUTPUT_FOLDER = Path("../data/processed")
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    
    monthly_all, fytd_all, validation_df = extract_all_pdfs(PDF_FOLDER)
    
    monthly_all.to_csv(
        OUTPUT_FOLDER / "monthly_statistics.csv",
        index=False
    )
    
    fytd_all.to_csv(
        OUTPUT_FOLDER / "fytd_statistics.csv",
        index=False
    )
    
    validation_df.to_csv(
        OUTPUT_FOLDER / "extraction_validation.csv",
        index=False
    )