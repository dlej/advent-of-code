# Advent of Code

This repository documents my attempts to solve the [Advent of Code](https://adventofcode.com/) challenges.

Note: I somehow never heard of Advent of Code until 2024, so anything prior to that is me going back and solving previous years' challenges.

In the past, I've used challenges like [Project Euler](https://projecteuler.net/) (where I've solved the first 128 problems 😌) to learn new languages, which I didn't do in 2024 due to time pressure, but I have done in some of my historic backtracking. In particular, I have enjoyed playing around with [Janet](https://janet-lang.org/).

![My Project Euler profile](https://projecteuler.net/profile/dlej.png)

## 2015

Going back to the first year, I've begun solving some problems in Janet.

Day 4 was a bit tricky - MD5 isn't built into Janet. I started trying to leverage the unix `md5` command, but that was incredibly slow, which surprised me. In the end I wrote a [small C extension](2015/4/md5.c) to compute MD5 hashes, which got the answer in a few seconds even for the 6-zero variant.
Day 20 turned out to also be a but too computationally intensive for Janet, so I wrote [another C extension](2015/20/day20.c) for that one, too, for the heavy lifting of computing the divisor function.

## 2016

Continuing onto the second year, I'm doing more Janet.

Day 9 was a particularly fun way to dig deeper into [parsing expression grammars (PEGs)](https://en.wikipedia.org/wiki/Parsing_expression_grammar), which Janet has very nice native support for. I actually always parse my inputs using PEGs in Janet, but for this problem I was able to use PEGs to do all of the heavy lifting - first to perform the decompression in Part 1 and then to parse the nested decompressions as a tree in Part 2. I couldn't figure out a good way to do the recursion in pure PEG for Part 2, so I had to resort to calling a function from the PEG that ran the PEG again, but maybe there is a more clever way to do it?

Day 10 was an opportunity to dig into fibers and Janet's [`ev` module](https://janet-lang.org/api/ev.html) as a way to implement the bot DAG. I'm still not sure if there's a way to properly await a fiber sent to the event loop, but creating a dedicated output fiber for collecting bot outputs was a decent hack that let me avoid writing a polling loop.

## 2023

Before starting Advent of Code 2024, I warmed up on a few problems from 2023 in Python.

## 2024

**Language:** I chose to code all of my solutions in basic "numeric Python" - that is, standard libraries in Python + NumPy.
NumPy just makes working with grid-based data a lot easier, and often faster.

**Timing:** I usually go for speed of implementation rather than speed of execution, but execution time shouldn't be crazy.
If it takes more than a few seconds to run, there's probably a much better way to do it, which I'll try to go for.

## 2025

**Language:** I'm _upping the ante_ this year by doing everything in Janet. Going a step further, I'm trying to get a better mastery of PEGs, and so will try to implement as much as I can in them, as time permits. When PEGs aren't a great solution, I might try leveraging concurrency and fibers.

Day 3 was my first big PEG use case. I was able to write both parts as a generic PEG accepting a number of digits as a parameter, and the PEG computed the entire result including the sum! I also figured out that the `sub` pattern does what I was missing back in 2016 Day 10, so I had no need to hack together an external function to call another PEG.

Day 4 was a fun opportunity for concurrency. For part 2, I created concurrent "bots" at each location waiting for other rolls to be removed. Pretty fun solution, and it was quite a bit faster than my first naive loop of checking all accessibility statuses after removing all accessible rolls, while also feeling like less bookkeeping than updating a set of accessible rolls.

Day 10 was a tough one to do in pure Janet without any linear algebra primitives. After spending way too much time trying to code Gaussian elimination from scratch (and running into some weird behavior in `spork`'s math library?), and then realizing that pure brute force wouldn't cut it for Part 2, I gave up on pure Janet and instead used Janet to call [SCIP](https://scipopt.org/). Fun stuff, and fast! I had never seen the slack variable trick for optimizing over GF(2): $x_1 + x_2 + x_3 = y$ becomes $x_1 + x_2 + x_3 - 2 s = y$ for $s \geq 0$, which makes ordinary addition become XOR when $x_i$ are binary.

## 2026

**Language:** At work this year I found myself solving a lot of constrained integer optimization problems and have done a lot with CP-SAT. I'm going to try to see how much of each problem I can encode as an integer linear program. I'm using Python to parse the input and set up the actual optimization problems, and trying to let CP-SAT do the rest. Sometimes the optimizations are trivial propagations of logical values, but I'm trying to make them as interesting as I can.

Day 3 was my first encounter with combinatorial explosion. I had to pre-filter the optimization variables very aggressively in Python first, and then use CP-SAT to count quartets of trees that form at least 4 pairs from complentary side shapes.

Day 4 really let CP-SAT shine. All I had to do was encode equality constraints on repeated digits for each possible length, and then optimize over lengths. Very straightforward. It took a minute or two to run for part 2, batching possible lengths. Otherwise no major pre-filtering required.

In Day 5 I admittedly could not be bothered to use CP-SAT for Part 1—what is there to solve in an enumeration challenge like that? Part 2 however was a piece of cake with CP-SAT, avoiding any need to iterate recursively myself.

Day 6 was an interesting one; for Part 1 I used CP-SAT to implement shortest path distances from a corner to find the middle defined by local neighborhood rules. I also used local rules for Part 2, but this time defining local topological properties for all nodes with 3 or 4 edges (e.g., there must be a pair of neighbors for x and a different pair for y where the coordinate steps up/down by 1). Funny thing about that is that actually my chosen rules don't uniquely identify the coordinates for the 3x3 test example provided, but it works for larger grids like my actual input.

From looking at Reddit, it seems like Day 7 may have actually required some implicit linear system solving for Part 2. I wouldn't know; with CP-SAT I was throwing ILP at it anyway. Only thing that tripped me up was I was not getting a feasible solution until I adjusted to allow for half values, which the puzzle description hadn't suggested was valid.

Day 9 was surprisingly more difficult for Part 1 with CP-SAT than Part 2, because I had to encode the problem in such a way as to capture which traces were constrained and which were not. But after that I just switched a minimize to a maximize and added a Hamiltonian circuit constraint and Part 2 was easy.

Day 10 couldn't support CP-SAT for Part 2 due to inability to enumerate the search space, but I did use it for Part 1 and for my flood fill heuristic for Part 2.

Sadly Day 11 would not admit a CP-SAT solution for Part 2 that I could think of. I did shoehorn Part 1 into CP-SAT as an exercise.

I had a CP-SAT version of Day 12 going at the start, but it was significantly slower than BFS, so I just switched to that to save time.