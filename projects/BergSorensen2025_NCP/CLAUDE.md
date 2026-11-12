# BergSorensen2025_NCP — Research Project

## Project overview
The project develops a CGE model with the purpose of studying the economic and welfare consequences of alternative time paths towards net zero CO2 emissions. The model is a multi-sector dynamic CGE model of an open economy with heterogeneity in abatement costs across sectors and firms and installation costs in the adoption of new abatement technologies and investments more broadly.

## Structure
The project is not self-contained in the current repository. The project is one of several that implements CGE models using a combination of Python and GAMS. The main Github repository is `CGE_Generator`:
- `CGE_Generator/py/` - contains the Python implementation of projects.
- `CGE_Generator/work_folder/`- repository for temporary GAMS files created during simulations.
- `CGE_Generator/projects/` - contains all projects.  
- `CGE_Generator/projects/BergSorensen2025_NCP` - current project implementation. 

Structure under current project repo `CGE_Generator/projects/BergSorensen2025_NCP`: 
- Various implementations in ipynb notebooks. Main implementation for instance, goes through `Main_x` with x∈{1,2,3,4}. 
- `data/` - raw and processed data (not results).
- `py/` - python files relevant for the current project only.
- `results` - output tables, figures, and model instances and solution databases.
- `notes` - use this for smaller tasks and working notes. 
- `writing/` - the local copy of the paper draft, kept in sync with Overleaf (see below).
- `local/` - gitignored scratch: older snapshots of the draft (`NCP_0909_0826`, `refereeing`), backups, logs. Never the current draft.

The final output from the project is a research paper in Overleaf that can be accessed here: https://da.overleaf.com/project/6847da83a33f87fb1c52de52.   

## Paper draft and Overleaf sync
`writing/paper/` is the local copy of the draft *"The National Carbon Price and Welfare on Alternative
Paths to Net Zero Emissions: Simple Versus Optimal Policy Rules"*. It is a plain folder in this
repository, and `writing/overleaf.py` moves files between it and the Overleaf project
https://da.overleaf.com/project/6847da83a33f87fb1c52de52 through that project's git remote:

    python writing/overleaf.py pull paper --dry-run   # what Overleaf would change here
    python writing/overleaf.py pull paper             # bring co-authors' edits down
    python writing/overleaf.py push paper             # send this folder up

Overleaf is the master copy: co-authors edit there. `pull` (dry-run first) before editing here, `push`
when done. A clone of the Overleaf project lives in `writing/exports/` and is gitignored -- this
repository's own git history never talks to Overleaf, so a `push` is not a commit here and a `pull` is
not a merge here. `pull` never deletes a local file, never writes figures unless `--all`, and never
overwrites a file whose first line carries a `%% GENERATED` banner. `push` refuses if a file was edited
online since the last push; then `pull`, resolve, push again -- do not `--force`. The script is
standard-library only, so any python runs it. Same arrangement as `projects/BergKAndersenNoe2026`.

## Current status
The final model is up and running, and we have a working paper version here: https://www.ifo.de/cesifo/482. We are revising the paper based on various feedback. 

## Key conventions
- Language: Python / GAMS (whichever applies)
- Always commit working changes before major edits
- After each working session, append a short entry to `RESEARCH_LOG.md` summarizing what we did and what's next.
