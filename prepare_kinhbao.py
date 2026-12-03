#!/usr/bin/env python3
"""Apply Kính Báo branding to the pinned Smart Island GPL-3.0 source."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "source")
gradle = root / "app/build.gradle.kts"
settings = root / "settings.gradle.kts"
if not gradle.is_file() or not settings.is_file():
    raise SystemExit("Smart Island source tree is incomplete")

def replace_once(path: Path, old: str, new: str):
    data = path.read_text(encoding="utf-8")
    if old not in data:
        raise SystemExit(f"Expected text not found in {path}: {old}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8")

# Keep the upstream Kotlin namespace so all original source references remain intact.
replace_once(gradle, 'applicationId = "com.agupta07505.smartisland"',
             'applicationId = "com.duykhanh.kinhbao"')
replace_once(gradle, 'versionCode = 9', 'versionCode = 10')
replace_once(gradle, 'versionName = "7.6.0"', 'versionName = "7.6.0-kb1"')
replace_once(settings, 'rootProject.name = "Smart Island"', 'rootProject.name = "Kính Báo"')

# Change the visible product identity while preserving upstream attribution/license notices.
for path in (root / "app/src/main/res").glob("values*/strings.xml"):
    data = path.read_text(encoding="utf-8")
    data = re.sub(r'(<string name="app_name">).*?(</string>)',
                  r'\1Kính Báo\2', data, count=1)
    data = re.sub(r'(<string name="app_subtitle">).*?(</string>)',
                  r'\1Thông báo thông minh\2', data, count=1)
    data = re.sub(r'(<string name="accessibility_service_label">).*?(</string>)',
                  r'\1Dịch vụ Kính Báo\2', data, count=1)
    path.write_text(data, encoding="utf-8")

print("Kinh Bao branding applied; upstream GPL copyright notices retained.")
