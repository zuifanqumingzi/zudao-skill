import os


def get_data_dir() -> str:
    base_dir = os.getenv("DATA_DIR") or os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "data")
    )
    os.makedirs(base_dir, exist_ok=True)
    return base_dir
