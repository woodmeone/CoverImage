#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup script for UI/UX Pro Max Skill
Copies all data files from source to skill directory
Run this once to make the skill self-contained
"""

import shutil
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
SKILL_DIR = SCRIPT_DIR.parent
DATA_DIR = SKILL_DIR / "data"
STACKS_DIR = DATA_DIR / "stacks"
TEMPLATES_DIR = SKILL_DIR / "templates"

# Try to find source data directory
POSSIBLE_SOURCE_DIRS = [
    SCRIPT_DIR.parent.parent.parent.parent.parent / "src" / "ui-ux-pro-max" / "data",
    Path(__file__).parent.parent.parent.parent.parent / "src" / "ui-ux-pro-max" / "data",
]

def find_source_dir():
    for dir_path in POSSIBLE_SOURCE_DIRS:
        if dir_path.exists() and (dir_path / "styles.csv").exists():
            return dir_path
    return None

def main():
    print("=" * 60)
    print("UI/UX Pro Max Skill Setup")
    print("=" * 60)
    
    source_dir = find_source_dir()
    if not source_dir:
        print("ERROR: Could not find source data directory!")
        print("Please ensure the original src/ui-ux-pro-max/data folder exists.")
        return False
    
    print(f"Source: {source_dir}")
    print(f"Target: {DATA_DIR}")
    print()
    
    # Create directories
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STACKS_DIR.mkdir(parents=True, exist_ok=True)
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    (TEMPLATES_DIR / "base").mkdir(parents=True, exist_ok=True)
    (TEMPLATES_DIR / "platforms").mkdir(parents=True, exist_ok=True)
    
    # CSV files to copy
    csv_files = [
        "styles.csv",
        "colors.csv", 
        "typography.csv",
        "charts.csv",
        "landing.csv",
        "products.csv",
        "ux-guidelines.csv",
        "icons.csv",
        "react-performance.csv",
        "web-interface.csv",
        "ui-reasoning.csv"
    ]
    
    # Copy CSV files
    print("Copying CSV files...")
    for csv_file in csv_files:
        src = source_dir / csv_file
        dst = DATA_DIR / csv_file
        if src.exists():
            shutil.copy2(src, dst)
            print(f"  ✓ {csv_file}")
        else:
            print(f"  ✗ {csv_file} (not found)")
    
    # Copy stacks
    print("\nCopying stack files...")
    source_stacks = source_dir / "stacks"
    if source_stacks.exists():
        for stack_file in source_stacks.glob("*.csv"):
            dst = STACKS_DIR / stack_file.name
            shutil.copy2(stack_file, dst)
            print(f"  ✓ stacks/{stack_file.name}")
    else:
        print("  ✗ stacks directory not found")
    
    # Copy templates
    print("\nCopying templates...")
    source_templates = source_dir.parent / "templates"
    if source_templates.exists():
        # Base templates
        source_base = source_templates / "base"
        if source_base.exists():
            for template_file in source_base.glob("*"):
                dst = TEMPLATES_DIR / "base" / template_file.name
                shutil.copy2(template_file, dst)
                print(f"  ✓ templates/base/{template_file.name}")
        
        # Platform templates
        source_platforms = source_templates / "platforms"
        if source_platforms.exists():
            for template_file in source_platforms.glob("*"):
                dst = TEMPLATES_DIR / "platforms" / template_file.name
                shutil.copy2(template_file, dst)
                print(f"  ✓ templates/platforms/{template_file.name}")
    else:
        print("  ✗ templates directory not found")
    
    print("\n" + "=" * 60)
    print("Setup complete!")
    print(f"Skill directory: {SKILL_DIR}")
    print("=" * 60)
    
    # Verify
    print("\nVerifying...")
    required_files = ["styles.csv", "colors.csv", "typography.csv"]
    all_ok = all((DATA_DIR / f).exists() for f in required_files)
    
    if all_ok:
        print("✓ All required files present. Skill is ready to use!")
        return True
    else:
        print("✗ Some required files are missing.")
        return False

if __name__ == "__main__":
    main()
