#!/usr/bin/env python3

from pathlib import Path
import sys


decoded = Path(sys.argv[1])
class_dirs = sorted(decoded.glob("smali*/com/raincat/dolby_beta"))
if not class_dirs:
    raise SystemExit("Could not find the module's smali classes")

target = (
    "Lde/robv/android/xposed/XposedHelpers;->findClassIfExists("
)
replacement = (
    "Lcom/raincat/dolby_beta/SafeXposedHelpers;->findClassIfExists("
)
replacements = 0

for class_dir in class_dirs:
    for smali_file in class_dir.rglob("*.smali"):
        source = smali_file.read_text()
        replacements += source.count(target)
        if target in source:
            smali_file.write_text(source.replace(target, replacement))

if replacements == 0:
    raise SystemExit("Could not find Xposed findClassIfExists calls to guard")

safe_helper = """\
.class public final Lcom/raincat/dolby_beta/SafeXposedHelpers;
.super Ljava/lang/Object;

.method public static findClassIfExists(Ljava/lang/String;Ljava/lang/ClassLoader;)Ljava/lang/Class;
    .locals 1

    if-eqz p0, :empty

    invoke-virtual {p0}, Ljava/lang/String;->isEmpty()Z
    move-result v0
    if-eqz v0, :lookup

    :empty
    const/4 v0, 0x0
    return-object v0

    :lookup
    invoke-static {p0, p1}, Lde/robv/android/xposed/XposedHelpers;->findClassIfExists(Ljava/lang/String;Ljava/lang/ClassLoader;)Ljava/lang/Class;
    move-result-object v0
    return-object v0
.end method
"""

helper_file = class_dirs[0] / "SafeXposedHelpers.smali"
if helper_file.exists():
    raise SystemExit(f"Refusing to overwrite existing file: {helper_file}")
helper_file.write_text(safe_helper)
print(f"Guarded {replacements} Xposed class lookups")
