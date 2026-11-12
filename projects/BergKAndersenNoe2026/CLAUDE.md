# BergKAndersenNoe2026 — Research Project

## Project overview
The project develops a CGE model with the purpose of studying material rebound effects. The model is a multi-sector dynamic CGE model of an open economy with waste generation and waste treatment firms, among other things.

## Structure
The project is not self-contained in the current repository. The project is one of several that implements CGE models using a combination of Python and GAMS. The main Github repository is `CGE_Generator`:
- `CGE_Generator/py/` - contains the Python implementation of projects.
- `CGE_Generator/work_folder/`- repository for temporary GAMS files created during simulations.
- `CGE_Generator/projects/` - contains all projects.  
- `CGE_Generator/projects/BergKAndersenNoe2026` - current project implementation. 

Structure under current project repo `CGE_Generator/projects/BergKAndersenNoe2026`:
- Various implementations in ipynb notebooks. Main implementation for instance, goes through `Main_x` with x∈{1,2,3,4,5}. 
- `data/` - raw and processed data (not results).
- `py/` - python files relevant for the current project only.
- `results` - output tables, figures, and model instances and solution databases.
- `notes` - use this for smaller tasks and working notes.
- `writing/` - the local copy of the paper draft, kept in sync with Overleaf (see below). 

The final output from the project is a research paper in Overleaf that can be accessed here: https://da.overleaf.com/project/66f6a0c95234298b663ddf58.

## Paper draft and Overleaf sync
`writing/Material_flows__recycling__and_the_macroeconomy/` is the local copy of the draft *"Is Recycling
Wasted? Circular Economy and the Material Rebound Effect"*. It is a plain folder in this repository, and
`writing/overleaf.py` moves files between it and the Overleaf project
https://da.overleaf.com/project/6aa7ba626726dc27c0d81a5b through that project's git remote:

    python writing/overleaf.py pull paper --dry-run   # what Overleaf would change here
    python writing/overleaf.py pull paper             # bring co-authors' edits down
    python writing/overleaf.py push paper             # send this folder up

Edit the draft here, `push` when done; `pull` before editing if someone has been writing online. A clone
of the Overleaf project lives in `writing/exports/` and is gitignored -- this repository's own git
history never talks to Overleaf, so a `push` is not a commit here and a `pull` is not a merge here.
`pull` never deletes a local file and never overwrites one whose first line carries a `%% GENERATED`
banner; run it with `--dry-run` first. The script is standard-library only, so any python runs it.

`paper`, the separate project above, stays the default: pull and push there unless asked to use the
coauthors' shared project https://da.overleaf.com/project/66f6a0c95234298b663ddf58 (the one linked under
Structure). The shared project is reached the same way under the name `shared`. It uses the same local
folder, with its own clone, URL and push record under `writing/exports/git-shared*`:

    python writing/overleaf.py pull shared --dry-run  # what the shared project would change here
    python writing/overleaf.py push shared            # send this folder up to the shared project

Peter and Thor write in the shared project, so run `pull shared --dry-run` before pushing there. A push
refuses when a file has been edited online since the last push. `--force` overwrites those edits, so use it
only when asked. On 2026-11-12 this folder replaced the shared project in full, after checking that it held
nothing unmerged.

## Current status
We have finished a draft, submitted, and received referee reports under `review_september2026/`.

## Key conventions
- Language: Python / GAMS (whichever applies)
- Always commit working changes before major edits
- After each working session, append a short entry to `RESEARCH_LOG.md` summarizing what we did and what's next.
