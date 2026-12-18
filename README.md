# NEXT GIT

A small Git written in plain Python to learn how Git works
No outside packages

## Read in this order

1. [Plan](docs/PLAN.md) for the goal and the questions
2. [Learning](docs/LEARNING.md) for the answers in simple words
3. [Results](docs/RESULTS.md) for the proof

## Try it

Run this inside this folder to add a short command

```bash
alias nextgit="PYTHONPATH=$PWD python3 -m nextgit"
```

Then in an empty folder

```bash
nextgit init
echo hello > a.txt
nextgit add .
nextgit commit "first"
nextgit log
```

## Test it

```bash
python3 -m unittest
```

## Where things are

| File | What it does |
|---|---|
| nextgit/objects.py | Saves blobs and trees and commits by hash |
| nextgit/repo.py | Staging and commits and branches and merge |
| nextgit/diff.py | Compares lines |
| nextgit/merge.py | Three way merge |
| nextgit/remote.py | Clone fetch push pull |
| nextgit/__main__.py | The commands |
