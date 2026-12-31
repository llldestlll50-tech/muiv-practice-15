"""Загрузка и первичная статистика варианта 15."""
from pathlib import Path
from io import StringIO
import pandas as pd

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "dataset.csv")
CATEGORIES = ["ip_type", "source", "classification"]
NUMBERS = [name for name in df.columns[1:] if name not in CATEGORIES]


def report():
    stream = StringIO()
    print(df.shape, file=stream)
    df.info(buf=stream, show_counts=True)
    print("\nПропуски", df.isna().sum().to_string(), sep="\n", file=stream)
    print("\nКолонка>\tсреднее\tмедиана\tотклонение", file=stream)
    for name in NUMBERS:
        col = df[name]
        print(f"{name}>\t{col.mean():.2f};\t{col.median():.2f};\t{col.std():.2f}", file=stream)
    for name in CATEGORIES:
        print("\n" + df[name].value_counts().to_string(name=True, dtype=True), file=stream)
    return stream.getvalue()


def main():
    text = report()
    (ROOT / "report.txt").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
