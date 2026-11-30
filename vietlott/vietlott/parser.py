import csv
import re
from dataclasses import dataclass
from pathlib import Path

PATTERN = re.compile(r"(\d{2}/\d{2}/\d{4})\s+(\d{5})\s+(\d{10})\s*\|\s*(\d{2})")


@dataclass
class Draw:
    ky: int
    date: str
    main: list
    special: int


def parse_text(text):
    draws, seen, warnings = [], set(), []
    for m in PATTERN.finditer(text):
        date, ky, nums, sp = m.groups()
        ky = int(ky)
        if ky in seen:
            warnings.append(f"Kỳ {ky:05d} bị trùng, đã bỏ qua bản sau.")
            continue
        seen.add(ky)
        main = sorted(int(nums[i:i + 2]) for i in range(0, 10, 2))
        special = int(sp)
        if len(set(main)) != 5 or not all(1 <= n <= 35 for n in main):
            warnings.append(f"Kỳ {ky:05d}: 5 số chính không hợp lệ {main}.")
        if not 1 <= special <= 12:
            warnings.append(f"Kỳ {ky:05d}: số đặc biệt ngoài 1-12 ({special}).")
        draws.append(Draw(ky, date, main, special))
    draws.sort(key=lambda d: d.ky)
    if draws:
        missing = sorted(set(range(draws[0].ky, draws[-1].ky + 1)) - seen)
        if missing:
            warnings.append(f"Thiếu {len(missing)} kỳ: {missing[:20]}...")
    return draws, warnings


def save_csv(draws, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ky_quay", "ngay", "n1", "n2", "n3", "n4", "n5", "so_dac_biet"])
        for d in draws:
            w.writerow([d.ky, d.date, *d.main, d.special])


def load_csv(path):
    draws = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            main = [int(r[f"n{i}"]) for i in range(1, 6)]
            draws.append(Draw(int(r["ky_quay"]), r["ngay"], main, int(r["so_dac_biet"])))
    draws.sort(key=lambda d: d.ky)
    return draws


def load_draws(path):
    p = Path(path)
    if p.suffix.lower() == ".csv":
        return load_csv(p)
    draws, _ = parse_text(p.read_text(encoding="utf-8"))
    return draws
