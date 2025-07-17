import pandas as pd

def read_recipient_data(file_path):
    df = pd.read_csv(file_path)
    return df.to_dict(orient="records")
