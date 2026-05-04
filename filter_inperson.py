#!/usr/bin/env python3
import csv
import sys
from collections import defaultdict

INPUT = "plr_registration.csv"
OUTPUT = "nametags.csv"


def is_unnormalized(s: str) -> bool:
    if s != s.strip():
        return True
    if "  " in s:
        return True
    if s and (s.islower() or s.isupper()):
        return True
    return False


def main() -> int:
    with open(INPUT, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["I will be attending"].strip() == "In-person"]
        fieldnames = list(csv.DictReader(open(INPUT, newline="")).fieldnames)

    issues: list[tuple[int, str]] = []

    for i, r in enumerate(rows):
        for col in ("First Name", "Last Name", "University/Institution"):
            v = r.get(col, "") or ""
            if is_unnormalized(v):
                issues.append((i, f"unnormalized {col!r}: {v!r}"))

    groups: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        key = (
            (r["First Name"] or "").strip().lower(),
            (r["Last Name"] or "").strip().lower(),
            (r["University/Institution"] or "").strip().lower(),
        )
        groups[key].append(i)
    duplicates = {k: v for k, v in groups.items() if len(v) > 1}

    if not issues and not duplicates:
        print("No issues found.")
    else:
        if issues:
            print(f"\n=== {len(issues)} unnormalized field(s) ===")
            for i, msg in issues:
                r = rows[i]
                print(f"  row {i}: {r['First Name']} {r['Last Name']} ({r['University/Institution']}) - {msg}")

        if duplicates:
            print(f"\n=== {len(duplicates)} duplicate name+institution group(s) ===")
            for key, idxs in duplicates.items():
                print(f"\n  group: {key}")
                for i in idxs:
                    r = rows[i]
                    print(f"    [{i}] pronouns={r['Preferred Pronouns']!r} email={r['Email']!r} timestamp={r['Timestamp']!r}")
                keep = input(f"  Keep which row index? (comma-separated, or 'all'): ").strip()
                if keep.lower() != "all":
                    keep_idxs = {int(x) for x in keep.split(",") if x.strip()}
                    for i in idxs:
                        if i not in keep_idxs:
                            rows[i] = None  # type: ignore

        rows = [r for r in rows if r is not None]

        ans = input("\nHave you reviewed the flagged issues above? Type 'yes' to write output: ").strip().lower()
        if ans != "yes":
            print("Aborted; no output written.")
            return 1

    with open(OUTPUT, "w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {len(rows)} rows to {OUTPUT}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
