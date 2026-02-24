#!/usr/bin/env python3
"""Group photos by detected person using face encodings.

Usage:
  python scripts/group_photos.py --input my_photos/ --output grouped/ --tolerance 0.6

Behavior:
- Scans images in `--input` (non-recursive).
- Detects faces and encodings with `face_recognition`.
- Clusters faces incrementally: a face joins an existing person if
  distance to that person's mean encoding <= `--tolerance`, else a new person is created.
- Copies each image into one or more `person_<id>` folders under `--output`.
- Images without faces are copied into `unknown/`.
"""
from pathlib import Path
import argparse
import shutil
import numpy as np
import face_recognition


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def mean_encoding(enc_list):
    return np.mean(enc_list, axis=0)


def group_photos(input_dir: Path, output_dir: Path, tolerance: float):
    persons = []  # list of dicts: {'id': int, 'encodings': [np.array], 'mean': np.array}
    ensure_dir(output_dir)
    unknown_dir = output_dir / 'unknown'
    ensure_dir(unknown_dir)

    files = [p for p in sorted(input_dir.iterdir()) if p.is_file()]
    for img_path in files:
        try:
            img = face_recognition.load_image_file(str(img_path))
            encs = face_recognition.face_encodings(img)
        except Exception as e:
            print(f"Skipping {img_path.name}: load/encode error: {e}")
            continue

        if not encs:
            shutil.copy2(img_path, unknown_dir / img_path.name)
            print(f"No faces in {img_path.name} -> unknown/")
            continue

        assigned_persons = set()
        for enc in encs:
            if not persons:
                pid = 1
                persons.append({'id': pid, 'encodings': [enc], 'mean': mean_encoding([enc])})
                assigned_persons.add(pid)
                continue

            dists = np.array([np.linalg.norm(enc - p['mean']) for p in persons])
            min_idx = int(dists.argmin())
            if dists[min_idx] <= tolerance:
                persons[min_idx]['encodings'].append(enc)
                persons[min_idx]['mean'] = mean_encoding(persons[min_idx]['encodings'])
                assigned_persons.add(persons[min_idx]['id'])
            else:
                pid = max(p['id'] for p in persons) + 1
                persons.append({'id': pid, 'encodings': [enc], 'mean': mean_encoding([enc])})
                assigned_persons.add(pid)

        for pid in assigned_persons:
            person_dir = output_dir / f"person_{pid}"
            ensure_dir(person_dir)
            shutil.copy2(img_path, person_dir / img_path.name)

        print(f"{img_path.name} -> persons: {sorted(assigned_persons)}")

    print(f"Done. Found {len(persons)} persons. Output: {output_dir}")


def main():
    p = argparse.ArgumentParser(description="Group photos by person using face encodings")
    p.add_argument('--input', '-i', default='images', help='Input folder with photos')
    p.add_argument('--output', '-o', default='grouped', help='Output folder for grouped photos')
    p.add_argument('--tolerance', '-t', type=float, default=0.6, help='Distance tolerance (lower = stricter)')
    args = p.parse_args()

    input_dir = Path(args.input)
    if not input_dir.exists():
        print(f"Input folder does not exist: {input_dir}")
        return

    output_dir = Path(args.output)
    group_photos(input_dir, output_dir, args.tolerance)


if __name__ == '__main__':
    main()
