import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
import pandas as pd 

monthly_df = pd.read_csv("../data/processed/monthly_statistics.csv")
fytd_df = pd.read_csv("../data/processed/fytd_statistics.csv")

conn = snowflake.connector.connect(
    user="USERNAME",
    account="ACCOUNT_NAME",
    authenticator="SNOWFLAKE_JWT",
    private_key_file="rsa_key.p8",
    private_key_file_pwd="YOUR_PRIVATE_KEY_PASSPHRASE",
    warehouse="SNOWFLAKE_LEARNING_WH",
    database="SFO_AIRPORT_DB",
    schema="RAW",
    role="ACCOUNTADMIN"
)

try:
    monthly_result = write_pandas(
        conn=conn,
        df=monthly_df,
        table_name="MONTHLY_AIR_TRAFFIC_STATISTICS",
        database="SFO_AIRPORT_DB",
        schema="RAW",
        auto_create_table=True
    )

    print("Monthly upload:", monthly_result[0])
    print("Monthly rows:", monthly_result[2])

    fytd_result = write_pandas(
        conn=conn,
        df=fytd_df,
        table_name="FYTD_AIR_TRAFFIC_STATISTICS",
        database="SFO_AIRPORT_DB",
        schema="RAW",
        auto_create_table=True
    )

    print("FYTD upload:", fytd_result[0])
    print("FYTD rows:", fytd_result[2])

finally:
    conn.close()