# Results

Run these again with

```bash
python3 -m experiments.run
```

## What the experiments showed

| Question | Test | Result |
|---|---|---|
| Is my storage the same as Git | Hash the same text in both | Same fingerprint |
| Does a commit copy everything | Change 1 file out of 100 | Only 3 new objects |
| Does my merge behave like Git | 500 random merges in both | Same conflict or clean answer 500 times |
| Are clean merges equal | The 288 merges clean in both | Same text 288 times |
| What if two people push | Asha pushes then Ben | Ben is refused until Ben pulls |
| What if the server dies | Delete the server folder | Ben still has all 5 commits |

The random test uses short files where every starting line is different
Files with many repeated lines could give different answers from real Git

The tests also check that real Git can read a repository made by my program

## Raw output

```
1. Same hash as real Git
  mine 8d0e41234f24b6da002d962a26c2495ea16a425f
  git  8d0e41234f24b6da002d962a26c2495ea16a425f
  equal: True
2. New objects made by each commit
  first commit with 100 files: 102
  change one of them: 3
3. Random merges compared with real Git
  trials: 500
  same answer on conflict or clean: 500
  both clean: 288
  identical result when both clean: 288
4. Two people push to one server
  asha push: accepted
  ben push: push rejected: the remote has work you do not have (pull first)
  ben pull: merged
  ben push: accepted
5. The server is deleted
  commits on server before: 5
  commits still in ben copy: 5
```
