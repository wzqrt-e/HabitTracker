#!/usr/bin/env bash
set -e

python main.py -i data/habits.json -o data/output.json --mode process --min-streak 3
python main.py -i data/habits.json -o data/analyze.json --mode analyze --category здоровье
python main.py -i data/habits.json -o data/stats.json --mode stats
python main.py -i data/habits.json -o data/output.json --mode process --min-per-week 4 --verbose
