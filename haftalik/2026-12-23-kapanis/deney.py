"""Kapanış deneyleri: seyrek müdahale ve örnek 13'te bağımsız kontrol."""
import argparse
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
previous = here.parent / "2026-12-23"
if not previous.is_dir():
    previous = here.parent / "ilerleme_2026_12_23"
sys.path.insert(0, str(previous / "02_tam_kosu"))
import tam_kosu
import sabit_durum


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["sparse", "independent"])
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "sparse":
        tam_kosu.main(args.weights.resolve(), args.output, interval=25)
    else:
        sabit_durum.main(args.weights.resolve(), args.output, instance=13)
