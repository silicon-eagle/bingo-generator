import csv
import random
from datetime import datetime
from typing import List, Tuple

TOTAL_NUMBERS = 75


def build_column_ranges(size: int) -> List[range]:
    base = TOTAL_NUMBERS // size
    remainder = TOTAL_NUMBERS % size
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
    size: int, rng: random.Random | None = None
) -> Tuple[List[List[int]], List[str]]:
    if size < 1 or size > TOTAL_NUMBERS:
        raise ValueError("size must be between 1 and 75")
    rng = rng or random.Random()
    ranges = build_column_ranges(size)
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


def format_board(board: List[List[int]], labels: List[str]) -> str:
    max_label_width = max((len(label) for label in labels), default=0)
    width = max(len(str(TOTAL_NUMBERS)), max_label_width)
    header = " ".join(f"{label:>{width}}" for label in labels)
    lines = [" ".join(f"{value:>{width}}" for value in row) for row in board]
    return "\n".join([header, *lines])


def write_board_to_csv(
    board: List[List[int]], labels: List[str], file_path: str
) -> None:
    with open(file_path, "w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(labels)
        writer.writerows(board)


def build_board_filename(size: int, dt: datetime | None = None) -> str:
    dt = dt or datetime.now()
    return f"{dt.strftime('%Y%m%d%H%M')}_board_{size}.csv"


def main(size: int) -> None:
    board, labels = generate_board(size)
    print(format_board(board, labels))
    write_board_to_csv(board, labels, build_board_filename(size))


if __name__ == "__main__":
    main(7)
