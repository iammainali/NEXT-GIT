# NEXT GIT plan

## The goal

I want to find out what Git really is and how it works
Then I want to prove that I understand it by building a small Git myself

## Questions I want to answer

1. What is Git underneath the commands
2. Which data structures does it use
3. Why does a merge conflict happen
4. How can many people work on the same project
5. Why did version control move from one central server to many full copies

## Rules for this project

- Use Python and only what comes with it
- No outside packages
- Keep the code simple enough to read in one sitting
- Write every document in plain words
- No commas or extra punctuation in the writing
- Code and commands keep the symbols they need to run

## Steps

| Step | What I do | How I know it worked |
|---|---|---|
| 1 | Read about Git from the official book | I can list the main parts |
| 2 | Store files by their hash | Real Git gives the same hash |
| 3 | Add staging and commits | Real Git can read my history |
| 4 | Add branches and switching | Files change when I switch |
| 5 | Compare files line by line | Changed lines show up |
| 6 | Merge two branches | Clean merges finish and clashes are marked |
| 7 | Clone fetch push and pull | Two people can share work |
| 8 | Run experiments and write results | Every question above has an answer |

## What I will not build

- Network access because copying between folders shows the same idea
- Pack files and compression between versions
- Rebase and tags and submodules
