# Style guide for writers

Audience: a class-5 level reader who must be real-project ready at the end. Read `agents-2-llm.md` chapters 5-7, `agents-2-solutions.md` start, and `node-4-production.md` chapter 19 before you write: match their voice exactly.

## Language
- Simple Hinglish in Roman letters. Short sentences. English only for technical words, each explained the first time in one plain line.
- No em dashes, no hype, no filler, no emojis. Never invent facts, numbers, benchmarks or outputs.
- Indian daily-life stories (tiffin, cricket, mela, school). A new story for every chapter, and it must really map to the idea.
- Address the reader as "tum". Names in examples: Riya, Aman, Dadi and so on.
- Say when something is simplified. Say "nakli" when a model, price or service is fake.

## Files for file number N of book `<prefix>` (N = part number, except in the old books: see OUTLINE.md)
- `<prefix>-N-<word>.md`            chapters
- `<prefix>-N-solutions.md`         `### Q51.1`, `### R10.1`, `### P10` then the answer
- `<prefix>-hints-N.md`             one line each: `Q51.1: hint words`. For a project `P10: hint || hint || hint` (4-7 hints)
  Hints are words only, no code. Backticks in hints may hold a single word only.
Touch only the files of your own parts. Never edit build.py, the HTML files or other parts.

## Shape
```
# Part 10: Title
## 51. Chapter title: chhota sa kahani wala subtitle
### Kahani            2-5 sentences
### Matlab kya hai    bold terms in bullets, a table when comparing
### Code              real runnable blocks, short text between them
### Line by line      explain the important lines AND the real output
### Galti mat karna   a mistake people truly make at work
### Yaad rakho        1-2 lines
### Practice          4-5 questions, each on one line: Q51.1 text
...
## Revision Test 10   6-8 questions R10.1 ...
## Project 10: Title  **Goal:** **Kaise dikhega:** **Niyam:** **Steps:** **Extra challenge:**  (all five needed; see agents-2-llm.md)
```
All seven `###` names are checked by the build. Chapter numbers and titles come from OUTLINE.md: numbers are fixed.
Depth: explain the idea simply but do not stop at the simple version. Each chapter ends where a junior engineer could use the thing at work: what breaks in production, how to choose, how to test. 90-170 lines per chapter is normal. Cover EVERY term listed for the chapter in OUTLINE.md, in bold where it is explained.

## Code blocks (see the top of build.py for all types)
- ```python runs in .tools/venv and its real output is printed in the book. Output is required. ` fail` = must raise, ` norun` = shown only, ` file=x.py` saves a file for later blocks of the chapter, ` pytest` runs tests, ` lib=x.py` shares a file with the whole book.
- ```ml same but with numpy/pandas/sklearn/torch/transformers/xgboost/mlflow... ; ```ml fig also shows the matplotlib plots (then a print is optional). No network inside ml blocks.
- ```redis real redis-cli; ```redis start only starts it. After it, REDIS_URL is in the env for python/ts/try blocks of the chapter. `# ruko 1.2` waits.
- Spring chapters (Spring Boot 4.2.1): libraries are added when the code mentions them: springdoc 3.3.1 (`springdoc` or `io.swagger`), Redis cache/session (`data.redis`, `spring.session`; run ```redis start first and set `spring.data.redis.url=${REDIS_URL}`), OAuth2 client (`oauth2.client`, `oauth2Login`), Prometheus (`prometheus` in the actuator exposure list), tracing with Brave (`management.tracing`). Bucket4j is not installed. The HTTP client in try blocks follows redirects.
- Java blocks that contain the word `logback`, or chapters with a `logback.xml`, run with Logback 1.6.8; all others keep the silent SLF4J.
- ```sh, ```vsh (sh plus venv tools, terraform, actionlint, redis). ```text for drawings. ```yaml/```dockerfile/```hcl etc. need `norun` or `file=...`.
- DATABASE_URL / MONGO_URL in the code of a block starts a real database.
- Lines at most 80 characters in code, output lines at most 74. Blocks finish in a few seconds (training under 20 s), fixed seeds, no output that changes between runs (no timings, dates, memory addresses).
- The computer has 8 GB RAM. Keep models and data tiny. Never download big models. No paid APIs, no real accounts.
- What cannot run here (Docker, Kubernetes, GPU servers, cloud) goes in `norun` blocks, and the text says that no output is shown. Never write a made-up output. Validate config files with a tool when one exists.

## Facts
Check anything that changes (API names, versions, model names, limits, laws) in official docs using WebSearch or a web-fetch agent, not memory. If you cannot confirm it, leave it out. Prefer ideas over version numbers.

## Done means
`.tools/venv/bin/python build.py <prefix> --check --part=N` prints PROBLEMS: 0. Then read the real outputs with
`.tools/venv/bin/python .tools/peek.py <prefix> '<regex of chapter title>'` and make sure every sentence about an output is true.
Report back in under 200 words: what you wrote, terms from the outline you could not cover, facts you were unsure of.
