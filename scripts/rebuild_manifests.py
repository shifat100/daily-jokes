import os
import json
import re
from datetime import datetime, timezone

DATA_ROOT = "data"


def natural_sort_key(s: str):
    """1.txt, 2.txt, 10.txt যাতে সঠিক ক্রমানুসারে সর্ট হয়"""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]


def main():
    if not os.path.isdir(DATA_ROOT):
        print(f"⚠️ '{DATA_ROOT}' ফোল্ডারটি পাওয়া যায়নি।")
        os.makedirs(DATA_ROOT, exist_ok=True)
        return

    languages = []
    total_jokes = 0

    for entry in sorted(os.scandir(DATA_ROOT), key=lambda e: e.name):
        if not entry.is_dir() or entry.name.startswith("."):
            continue

        lang_code = entry.name
        txt_files = []
        max_num = 0

        with os.scandir(entry.path) as it:
            for f in it:
                if f.is_file() and f.name.lower().endswith(".txt") and not f.name.startswith("."):
                    txt_files.append(f.name)
                    stem = os.path.splitext(f.name)[0]
                    if stem.isdigit():
                        n = int(stem)
                        if n > max_num:
                            max_num = n

        if not txt_files:
            print(f"⏩ {lang_code}: কোনো .txt ফাইল নেই, স্কিপ করা হলো।")
            continue

        txt_files.sort(key=natural_sort_key, reverse=True)
        count = len(txt_files)

        # ১. meta.json তৈরি (ফ্রন্টএন্ডের ফাস্ট রেঞ্জ ডিটেকশনের জন্য)
        meta = {
            "total": count,
            "max": max_num if max_num > 0 else count,
            "updated": datetime.now(timezone.utc).isoformat()
        }
        with open(os.path.join(entry.path, "meta.json"), "w", encoding="utf-8") as mf:
            json.dump(meta, mf, indent=2)

        # ২. manifest.json তৈরি
        manifest = {
            "language": lang_code,
            "count": count,
            "max": max_num if max_num > 0 else count,
            "files": txt_files,
            "updated": datetime.now(timezone.utc).isoformat(),
        }
        with open(os.path.join(entry.path, "manifest.json"), "w", encoding="utf-8") as mp:
            json.dump(manifest, mp, ensure_ascii=False, indent=2)

        languages.append({"code": lang_code, "count": count})
        total_jokes += count
        print(f"✅ {lang_code}: {count} file(s) indexed (max: {max_num})")

    # ৩. রুট languages.json তৈরি
    root_index = os.path.join(DATA_ROOT, "languages.json")
    with open(root_index, "w", encoding="utf-8") as fp:
        json.dump(
            {
                "languages": languages,
                "total_jokes": total_jokes,
                "updated": datetime.now(timezone.utc).isoformat()
            },
            fp,
            ensure_ascii=False,
            indent=2,
        )

    print(f"\n🌍 সম্পন্ন! মোট ভাষা: {len(languages)}, মোট জোকস: {total_jokes} → {root_index}")


if __name__ == "__main__":
    main()
