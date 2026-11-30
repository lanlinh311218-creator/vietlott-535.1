import argparse
import sys
from pathlib import Path

from vietlott.analysis import (chi_square_uniform, current_gaps, frequency,
                               odd_distribution, special_frequency,
                               sum_percentiles, top_pairs)
from vietlott.backtest import run_backtest, theoretical
from vietlott.generator import STRATEGIES, generate_tickets
from vietlott.parser import load_draws, parse_text, save_csv


def cmd_parse(a):
    text = Path(a.input).read_text(encoding="utf-8")
    draws, warnings = parse_text(text)
    save_csv(draws, a.output)
    print(f"Đã đọc {len(draws)} kỳ (kỳ {draws[0].ky:05d} -> {draws[-1].ky:05d}), lưu vào {a.output}")
    print("Cảnh báo:" if warnings else "Dữ liệu sạch, không có cảnh báo.")
    for w in warnings:
        print(" -", w)


def cmd_stats(a):
    d = load_draws(a.data)
    freq, gap = frequency(d), current_gaps(d)
    print(f"Tổng số kỳ: {len(d)}")
    print("\nTop 10 số ra nhiều nhất:")
    for n, c in sorted(freq.items(), key=lambda x: -x[1])[:10]:
        print(f"  {n:02d}: {c} lần")
    print("\nTop 10 số ít ra nhất:")
    for n, c in sorted(freq.items(), key=lambda x: x[1])[:10]:
        print(f"  {n:02d}: {c} lần")
    print("\nTop 10 số lâu chưa ra (gap, tính bằng kỳ):")
    for n, g in sorted(gap.items(), key=lambda x: -x[1])[:10]:
        print(f"  {n:02d}: {g} kỳ")
    print("\nTop 10 cặp số đi cùng nhau:")
    for (x, y), c in top_pairs(d):
        print(f"  {x:02d}-{y:02d}: {c} lần")
    print("\nPhân bố số lẻ trong 5 số:", odd_distribution(d))
    lo, hi = sum_percentiles(d)
    print(f"Khoảng tổng 5 số phổ biến (P10-P90): {lo} - {hi}")
    sf = special_frequency(d)
    print("Số đặc biệt:", ", ".join(f"{n:02d}:{c}" for n, c in sf.items()))
    stat, crit = chi_square_uniform(d)
    verdict = "KHÔNG khác đều có ý nghĩa" if stat < crit else "có khác đều"
    print(f"\nKiểm định đều: chi2={stat:.1f} (ngưỡng 5% = {crit}) -> tần suất {verdict}.")
    print(NOTE)


def cmd_generate(a):
    d = load_draws(a.data)
    tickets = generate_tickets(d, a.n, a.strategy, not a.no_filter, a.seed)
    print(f"Chiến lược: {a.strategy}, lọc: {'tắt' if a.no_filter else 'bật'}")
    for i, (nums, sp) in enumerate(tickets, 1):
        print(f"  Bộ {i}: {' '.join(f'{x:02d}' for x in nums)} | {sp:02d}")
    print(NOTE)


def cmd_backtest(a):
    d = load_draws(a.data)
    split, rows = run_backtest(d, a.test_ratio, a.tickets)
    mean, ge3 = theoretical()
    print(f"Train: {split} kỳ đầu | Test: {len(d) - split} kỳ cuối | {a.tickets} vé/kỳ")
    print(f"Lý thuyết (ngẫu nhiên): TB trùng {mean:.3f} số/vé, tỉ lệ >=3 số = {ge3 * 100:.2f}%\n")
    print(f"{'Chiến lược':<14}{'Số vé':>8}{'TB trùng':>10}{'±SE':>8}{'>=3 số':>9}")
    for name, n, m, se, g in rows:
        print(f"{name:<14}{n:>8}{m:>10.3f}{se:>8.3f}{g * 100:>8.2f}%")
    print("\nNếu chênh lệch so với random nhỏ hơn ~2 lần SE thì chỉ là nhiễu ngẫu nhiên.")
    print(NOTE)


def main():
    p = argparse.ArgumentParser(description="Vietlott 5/35 - thống kê & sinh số (giải trí)")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("parse", help="chuyển file thô .txt thành CSV")
    s.add_argument("--input", default="data/raw.txt")
    s.add_argument("--output", default="data/results.csv")
    s.set_defaults(f=cmd_parse)
    s = sub.add_parser("stats", help="thống kê")
    s.add_argument("--data", default="data/results.csv")
    s.set_defaults(f=cmd_stats)
    s = sub.add_parser("generate", help="sinh bộ số")
    s.add_argument("--data", default="data/results.csv")
    s.add_argument("--n", type=int, default=5)
    s.add_argument("--strategy", choices=STRATEGIES, default="mix")
    s.add_argument("--no-filter", action="store_true")
    s.add_argument("--seed", type=int, default=None)
    s.set_defaults(f=cmd_generate)
    s = sub.add_parser("backtest", help="kiểm tra trên dữ liệu quá khứ")
    s.add_argument("--data", default="data/results.csv")
    s.add_argument("--test-ratio", type=float, default=0.2)
    s.add_argument("--tickets", type=int, default=10)
    s.set_defaults(f=cmd_backtest)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
