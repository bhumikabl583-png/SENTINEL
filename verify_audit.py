
import json
import hashlib
import sys
from pathlib import Path


def verify_audit(filename):
    path = Path(filename)

    if not path.exists():
        print(f"ERROR: Audit file not found: {path}")
        return 1

    previous_hash = "0" * 64
    count = 0

    try:
        with path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, 1):
                if not line.strip():
                    continue

                record = json.loads(line)

                if not isinstance(record, dict):
                    print(f"ERROR: Invalid record at line {line_number}")
                    return 1

                stored_hash = record.get("event_hash")
                stored_previous = record.get("previous_hash")

                if not stored_hash or not stored_previous:
                    print(f"ERROR: Missing integrity fields at line {line_number}")
                    return 1

                if stored_previous != previous_hash:
                    print(f"CHAIN BROKEN at line {line_number}")
                    return 1

                hash_data = {
                    key: value
                    for key, value in record.items()
                    if key != "event_hash"
                }

                canonical_data = json.dumps(
                    hash_data,
                    sort_keys=True,
                    separators=(",", ":")
                )

                expected_hash = hashlib.sha256(
                    canonical_data.encode("utf-8")
                ).hexdigest()

                if stored_hash != expected_hash:
                    print(f"TAMPERING DETECTED at line {line_number}")
                    return 1

                previous_hash = stored_hash
                count += 1

        if count == 0:
            print("ERROR: Audit log is empty")
            return 1

        print(f"AUDIT LOG VERIFIED: {count} records")
        return 0

    except Exception as error:
        print(f"VERIFICATION ERROR: {error}")
        return 1


if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) > 1 else "audit.jsonl"
    sys.exit(verify_audit(filename))
