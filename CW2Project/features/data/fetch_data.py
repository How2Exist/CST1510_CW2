import io

import pandas as pd
import requests


def fetch_csv(url: str, timeout: int = 15) -> pd.DataFrame:
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return pd.read_csv(io.StringIO(response.text))
