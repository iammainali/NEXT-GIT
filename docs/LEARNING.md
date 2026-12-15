# What I learned about Git

## 1 What Git is

Git is a tool that remembers every saved version of a project

Underneath it is very small

- A box of saved things where each thing is named by its content
- A few small files that point at things in the box

Commands like add and commit and merge only put things in the box and move the pointers

## 2 The box and the hash

A hash is a fingerprint of some content

- Same content gives the same fingerprint
- Change one letter and the fingerprint changes completely

Git uses the fingerprint as the file name

This gives three things for free

- The same content is saved only once
- Damage is noticed because the content no longer matches its name
- Two computers can tell what the other is missing by comparing names

## 3 Three kinds of saved things

| Thing | What it holds | Like |
|---|---|---|
| blob | The inside of one file | A page |
| tree | A list of names pointing to blobs and other trees | A folder |
| commit | One tree plus the commit before it plus author and message | A photo of the project with a label |

A commit is a full picture of the project and not a list of changes

It stays cheap because unchanged files point to the same old blob

In my test 100 files made 102 saved things
Changing one file added only 3 which were one blob and one tree and one commit

## 4 Data structures I used

| Data structure | Where | Why |
|---|---|---|
| Hash map | The object box | Find anything by its fingerprint |
| Merkle tree | Trees and blobs | One top fingerprint covers every file |
| Directed graph with no loops | Commits and their parents | History that can split and join |
| Pointer | Branches and HEAD | A branch is just a file holding one fingerprint |
| Dictionary | The staging area | Which version of each file goes in the next commit |
| Queue | Walking history | Visit commits from newest to older |
| Table for dynamic programming | Comparing files | Find the most lines two files share |

No outside packages were used
Only tools that come with Python such as hashlib and zlib

## 5 The three places a file lives

1. The working folder where I edit
2. The staging area where I choose what to save using add
3. The history where commit saves it for good

## 6 Branches

A branch is a name pointing to one commit

Making a branch writes one tiny file and copies nothing
That is why branches in Git are fast

HEAD says which branch I am on

## 7 How a merge works

Git looks at three versions

- Base is the last commit both sides share
- Ours is my version
- Theirs is the other version

| What happened to a part | Result |
|---|---|
| Only I changed it | Keep mine |
| Only they changed it | Take theirs |
| Both made the same change | Keep it |
| Both changed it differently | Conflict |

Without the base Git could not know who changed what

If my branch has nothing new Git just moves the pointer forward
This is called fast forward

## 8 Why conflicts happen

A conflict means two people changed the same place in different ways
Git will not guess which one is right

It can also happen when

- The two changes are on lines right next to each other
- One person deletes a file while the other edits it

Git marks the place like this

```
<<<<<<< HEAD
my line
=======
their line
>>>>>>> other
```

To fix it

1. Open the file
2. Keep what is right and delete the marker lines
3. Run add
4. Run commit

A clean merge only means the lines did not clash
The program can still be broken so test after merging

## 9 How many people work together

Each person clones the project and gets the whole history

1. Work and commit on your own copy
2. Pull to get what others did
3. Fix any conflict
4. Push to share

If someone pushed first your push is refused
This stops you from erasing their work

Common ways teams arrange this

| Way | How it works |
|---|---|
| One shared copy | Everyone pushes to the same place |
| Fork and pull request | You push to your own copy and a maintainer pulls it in |
| Lieutenants | Very large projects like Linux pass work up through trusted people |

## 10 From one central server to many full copies

### First only your own computer

Old tools such as RCS kept history on one machine
Nobody else could join

### Then one central server

CVS and Subversion kept the history on a server
People downloaded the latest files

Good

- Many people could work together
- One place to control who can do what

Bad

- If the server was down nobody could save a version or share
- If the server disk was lost and there was no backup the history was gone
- Most actions needed the network

### Then every copy is complete

Git and Mercurial give every person the full history

- Commit and view history with no network
- Every copy is a backup
- Branch and experiment in private
- Share with whoever you like

The costs

- Every clone downloads all of history
- Large binary files make this heavy
- There are more steps to learn

### Why Git was made

The Linux kernel team used a tool called BitKeeper which was not free software
It was already a distributed tool
In 2005 the free use was taken away
Linus Torvalds then wrote Git

The goals were speed and simple design and many parallel branches and being fully distributed and handling a very large project

So Git was not the first distributed tool
It was one that met the needs of Linux

Teams still often use a site like GitHub as a central meeting place
That is a habit the team chooses and not something Git requires

## 11 How my version differs from real Git

| Real Git | My version |
|---|---|
| Packs objects and stores small differences to save space | Keeps every object whole |
| Uses a faster way to compare files | Uses a simple table that is slow on huge files |
| Combines several bases when history crosses over | Picks one base |
| Works over a network | Copies between folders |
| Moving to a stronger hash called SHA 256 as an option | Uses SHA 1 only |
| Has rebase and tags and much more | Does not |

## 12 Sources

- [Pro Git on objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects)
- [Pro Git on version control](https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control)
- [Pro Git on the history of Git](https://git-scm.com/book/en/v2/Getting-Started-A-Short-History-of-Git)
- [Pro Git on branching and merging](https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging)
- [Pro Git on team workflows](https://git-scm.com/book/en/v2/Distributed-Git-Distributed-Workflows)
- [Git docs on merge strategies](https://git-scm.com/docs/merge-strategies)
