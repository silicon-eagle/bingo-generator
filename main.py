import csv
import random
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Union

import pandas as pd


def csv_folder_to_excel(
    folder: Union[str, Path], output_excel: Union[str, Path]
) -> None:
    """
    Read all CSV files in a folder and write them into a single Excel file,
    with one worksheet per CSV file.

    Each sheet is named after the CSV file (without its extension).

    Parameters
    ----------
    folder : str | Path
        Path to the directory containing CSV files.
    output_excel : str | Path
        Path of the Excel file to create (e.g. 'combined.xlsx').
    """
    folder_path = Path(folder)
    if not folder_path.is_dir():
        raise NotADirectoryError(f"{folder_path} is not a directory")

    csv_files = sorted(folder_path.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {folder_path}")

    output_path = Path(output_excel)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for csv_file in csv_files:
            sheet_name = csv_file.stem
            df = pd.read_csv(csv_file, sep=";")
            df.to_excel(writer, sheet_name=sheet_name, index=False)


def build_column_ranges(size: int, total: int) -> List[range]:
    base = total // size
    remainder = total % size
    ranges: List[range] = []
    start = 1
    for idx in range(size):
        span = base + (1 if idx < remainder else 0)
        end = start + span - 1
        ranges.append(range(start, end + 1))
        start = end + 1
    return ranges


def build_column_labels(ranges: List[range]) -> List[str]:
    return [f"{column_range.start}-{column_range.stop - 1}" for column_range in ranges]


def generate_board(
    size: int, total: int, rng: random.Random | None = None
) -> Tuple[List[List[int]], List[str]]:
    if size < 1 or size > total:
        raise ValueError("size must be between 1 and 75")
    rng = rng or random.Random()
    ranges = build_column_ranges(size, total)
    columns: List[List[int]] = []
    for column_range in ranges:
        if len(column_range) < size:
            raise ValueError(
                "Not enough unique numbers remain to fill each column for this size."
            )
        selection = rng.sample(column_range, size)
        columns.append(selection)
    board = [[columns[col][row] for col in range(size)] for row in range(size)]
    labels = build_column_labels(ranges)
    return board, labels


def format_board(board: List[List[int]], labels: List[str], total: int) -> str:
    max_label_width = max((len(label) for label in labels), default=0)
    width = max(len(str(total)), max_label_width)
    header = " ".join(f"{label:>{width}}" for label in labels)
    lines = [" ".join(f"{value:>{width}}" for value in row) for row in board]
    return "\n".join([header, *lines])


def write_board_to_csv(
    board: List[List[int]], labels: List[str], file_path: Path
) -> None:
    with open(file_path, "w", newline="") as csv_file:
        writer = csv.writer(csv_file, delimiter=";")
        writer.writerow(labels)
        writer.writerows(board)


def build_board_filename(path: Path, size: int) -> Path:
    return path / f"bingo_board_{size}.csv"


def main(size: int, path: Path = Path.cwd(), total: int = 75) -> None:
    board, labels = generate_board(size, total)
    print(format_board(board, labels, total))
    write_board_to_csv(board, labels, build_board_filename(path=path, size=size))


if __name__ == "__main__":
    names = ["Veerle", "Tim", "Amber", "Joep"]
    for name in names:
        for size in [(4, 75), (5, 75), (6, 75), (7, 75)]:
            path = (
                Path(
                    r"C:\Users\507126\OneDrive - Stedin Groep\Documenten\2025_Sinterklaas"
                )
                / name
            )
            path.mkdir(parents=True, exist_ok=True)
            main(size[0], total=size[1], path=path)

        csv_folder_to_excel(path, output_excel=path / f"bingokaarten_{name}.xlsx")
