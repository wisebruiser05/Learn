### Q6.1
```sh
. ./nayi-repo.sh ek
echo "dosa 80" > a.txt && cp a.txt b.txt
git add . && git commit -q -m "do file"
git ls-tree HEAD
```
Hash sirf maal se banta hai, naam se nahi. Naam `tree` mein rehta hai. Isliye 1000 same files bhi ek hi baar rakhi jaati hain.
### Q6.2
```sh
. ./nayi-repo.sh mez
likho a.txt "ek" "Ek"
echo "galat" >> a.txt && git add a.txt
git restore --staged a.txt
git status --short && tail -1 a.txt
```
M ab doosre khaane mein hai: mez se utar gaya, folder mein bacha hai. `--staged` bhool jaate to badlaav hi mit jata.
### Q6.3
```sh
. ./nayi-repo.sh nm
mkdir node_modules && echo x > node_modules/a.js && echo app > app.js
git add . && git commit -q -m "galti se sab"
echo "node_modules/" > .gitignore
git rm -r -q --cached node_modules
git add .gitignore && git commit -q -m "chore: node_modules hatao"
git ls-files
ls node_modules
git status --short && echo "saaf"
```
Purane commit mein woh abhi bhi hai. Repo bahut badi ho gayi ho tabhi `git filter-repo` socho, kyunki usse sabke hash badalte hain.
### Q6.4
- `HEAD~2`: do kadam peeche, pehli maa ki line par.
- `HEAD^`: seedhi maa, `HEAD~1` jaisa. Merge commit mein `HEAD^2` = doosri maa.
- `main@{1}`: `main` ki parchi ek badlaav **pehle** kahan thi (reflog se). Maa-commit se iska lena-dena nahi.
### Q6.5
```sh
. ./nayi-repo.sh mita
likho a.txt "ek" "Ek"
git switch -q -c kaam && likho b.txt "do" "Bada kaam"
git switch -q main && git branch -q -D kaam
git reflog | grep "Bada kaam"
git branch wapas HEAD@{1}
git log --oneline wapas
```
Sirf parchi miti thi. Jis commit tak koi parchi nahi pahunchti use git kaafi din baad (aam taur par 30 ya zyada) safai mein hatata hai.
### Q7.1
```sh
. ./nayi-repo.sh noff
likho a.txt "ek" "Ek"
git switch -q -c feature && likho b.txt "do" "Kaam 1"
likho b.txt "teen" "Kaam 2"
git switch -q main
git merge -q --no-ff feature -m "feature joda"
git log --oneline --graph
git log --oneline --first-parent
```
Fayda: dikhta hai ki kaunse commits ek hi kaam ke the, aur poora kaam `git revert -m 1` se ek baar mein ulta ho sakta hai.
### Q7.2
```sh
. ./nayi-repo.sh jodo
likho a.txt "0" "Shuru"
likho b.txt "1" "wip"; likho b.txt "2" "wip 2"; likho b.txt "3" "typo"
git reset -q --soft HEAD~3
git commit -q -m "feat: b page"
git log --oneline && wc -l < b.txt | tr -d ' '
```
`--soft` ne sirf parchi peeche ki, saara maal mez par raha. Yeh sirf push se pehle, ya apni akeli branch par.
### Q7.3
```sh
. ./nayi-repo.sh galat
likho a.txt "ek" "Ek"
likho b.txt "do" "Yeh feature par hona tha"
git branch feature
git reset -q --hard HEAD~1
git log --oneline main && git log --oneline -1 feature
```
Pehle nayi parchi lagayi (commit surakshit), phir main ko peeche kiya. `feature` pehle se ho to wahan `git cherry-pick main` karke main peeche karo.
### Q7.4
```sh
. ./nayi-repo.sh dots
likho a.txt "0" "Shuru"
git switch -q -c feature && likho f.txt "f" "Feature"
git switch -q main && likho m.txt "m" "Main ka"
echo "do dot:" && git log --format=%s main..feature
echo "teen dot:" && git log --format=%s main...feature
git diff --stat main...feature | tail -1
```
Do dot = feature mein hai, main mein nahi. Teen dot (`log`) = dono mein se sirf ek taraf. Dhyan: `git diff main...feature` ka matlab alag hai: jahan se alag hue wahan se feature tak. GitHub ka PR yahi diff dikhata hai.
### Q7.5
Ek achha jawab: **squash**. (1) Main par har line = ek PR, padhna aasaan. (2) Ulta karna = ek `git revert`. (3) Log branch mein bejhijhak "wip" commit kar sakte hain. Nuksaan: bade PR ka andar ka itihaas ek commit mein dab jata hai, `bisect` bhi wahin tak pahunchta hai. Ilaaj: PR chhote rakho. Dhyan: squash ke baad usi branch par aage kaam mat karo, nayi branch lo.
### Q8.1
```sh
. ./nayi-repo.sh list
likho l.txt "dosa" "Menu"
git switch -q -c a && likho l.txt "idli" "Idli"
git switch -q main && likho l.txt "vada" "Vada"
git merge a 2>&1 | grep CONFLICT || true
grep -v -E '^(<<<<<<<|=======|>>>>>>>)' l.txt > t && mv t l.txt
cat l.txt
git add l.txt && git commit -q -m "dono rakhe" && git log --oneline -1
```
Sirf nishaan hatane se dono line bach gayin. Yeh tabhi sahi hai jab dono sach mein chahiye.
### Q8.2
```sh
. ./nayi-repo.sh unki
likho a.txt "0" "Shuru"
git switch -q -c a && echo "unki" > a.txt && git commit -qam "unki"
git switch -q main && echo "meri" > a.txt && git commit -qam "meri"
git merge a >/dev/null || true
git checkout --theirs a.txt 2>/dev/null && cat a.txt
git add a.txt && git commit -q -m "unki rakhi" && echo "ho gaya"
```
Lock file jaisi machine ki banayi file mein bhi yeh mat karo. Ek copy lo, phir `npm install` / `uv lock` se dobara banwao. Rebase mein `ours` aur `theirs` ulte hote hain.
### Q8.3
```sh
. ./nayi-repo.sh file
likho nuskha.txt "achaar" "Nuskha"
git rm -q nuskha.txt && git commit -q -m "Safai"
likho a.txt "1" "Aur kaam"
c=$(git log --diff-filter=D --format=%h -1 -- nuskha.txt)
git restore --source "$c^" -- nuskha.txt
cat nuskha.txt && git status --short
```
`--diff-filter=D` ne woh commit dhoondha jisme file miti. `^` = us se ek pehle, jab file thi.
### Q8.4
```sh
. ./nayi-repo.sh blame
likho a.txt "gst = 5" "feat: GST"
echo "gst = 18" > a.txt
git commit -qam "fix: naya rate (#88)" --author "Aman <aman@example.com>"
git blame a.txt | sed 's/ 2026.*)/ ...)/'
git log -1 --format="%an: %s"
```
Sahi use: "yeh line **kyun** aayi?" Commit se PR 88 tak jao, wahan kaaran milega. Galat use: insaan ko pakad kar daantna. Poore folder ki formatting ho gayi ho to `.git-blame-ignore-revs` file se us commit ko chhudwao.
### Q8.5
1. (0-2 min) AWS mein woh key **deactivate**. Mitane se pehle band, taaki kuch zaroori toote to pata chale.
2. (2-4) Team lead / security ko batao. Chhupana sabse badi galti.
3. (4-7) CloudTrail mein us key ke kaam dekho: naye user, naye server, ajeeb region?
4. (7-10) Nayi key ya behtar, role. App ko us par lao, purani mitao.
5. Baad mein: itihaas ki safai, push protection, aur CI mein OIDC taaki key ho hi nahi.

Repo ko private karna pehla kadam nahi. Robots public GitHub ko har waqt dekhte rehte hain, key jaa chuki maan lo.
### Q9.1
(a) GitHub Flow. (b) Release branches chahiye: GitHub Flow + `release/x`, ya GitFlow. (c) Trunk-based, flags aur merge queue ke saath.
### Q9.2
```python file=flags.py
import hashlib
FLAGS = {"upi": {"chalu": True, "percent": 0, "log": {"riya"}}}

def on(flag, user):
    f = FLAGS.get(flag)
    if not f or not f["chalu"]:
        return False
    n = hashlib.sha256(f"{flag}:{user}".encode()).digest()
    return user in f["log"] or \
        int.from_bytes(n[:4], "big") % 100 < f["percent"]
```
```python pytest
from flags import FLAGS, on

def test_anjaan_flag_band():
    assert on("nahi-hai", "riya") is False

def test_list_wala_zero_par_bhi():
    assert on("upi", "riya")
    assert not any(on("upi", f"u{i}") for i in range(200))

def test_switch_sabse_upar(monkeypatch):
    monkeypatch.setitem(FLAGS["upi"], "chalu", False)
    assert not on("upi", "riya")
```
### Q9.3
```bash file=purani.sh
had=$(( $(date +%s) - ${1:-7} * 86400 ))
git for-each-ref --format='%(committerdate:unix) %(refname:short)' \
  refs/heads | while read -r kab naam; do
  [ "$naam" = main ] || [ "$kab" -ge "$had" ] || echo "purani: $naam"
done
```
```sh
. ./nayi-repo.sh saaf
likho a.txt 1 "Ek" && git branch bhooli-hui
git switch -q -c nayi
GIT_COMMITTER_DATE="$(date +%s) +0000" git commit -q --allow-empty -m "Aaj"
bash ../purani.sh
```
Mitane se pehle maalik se poochho. Asli repo mein `refs/remotes/origin` par chalao.
### Q9.4
1. `git switch release/1.4` aur `git cherry-pick -x <hash>`.
2. Conflict: aksar isliye ki fix main ke naye code par tika hai. Sirf fix wala hissa rakho, naya feature mat laao.
3. `git add`, `git cherry-pick --continue`. Ulajh jao to `--abort`.
4. Release branch ke **apne** tests chalao. Fix bahut alag ho gaya ho to alag PR banao aur likho kyun.
### Q9.5
1. Pata karo kya-kya `develop` se juda hai: CI, deploy, khule PR.
2. `develop` ko `main` mein jod do, dono barabar.
3. Deploy ko `main` se karo, naye PR ka base `main`, default branch `main`.
4. `develop` par push band karo. Do hafte baad mita do. README aur CONTRIBUTING usi din badlo.
### Q10.1
```bash file=size.sh
n=$(git diff --numstat "${1:-main}...HEAD" -- . ':!*.lock' |
    awk '{s += $1 + $2} END {print s + 0}')
echo "badli lines: $n"
[ "$n" -le 300 ] || { echo "WARN: PR bada hai, todo"; exit 1; }
```
```sh
. ./nayi-repo.sh size
likho a.txt 1 "Ek"
git switch -q -c kaam
seq 1 120 > b.txt && seq 1 900 > x.lock && git add . && git commit -qm "b"
bash ../size.sh
seq 1 400 > c.txt && git add . && git commit -qm "c"
bash ../size.sh || echo "exit $?"
```
Lock file ko nahi gina, woh machine likhti hai.
### Q10.2
`web/payment/upi.ts` ab sirf `@dukaan/frontend` ka ho gaya, suraksha team chhoot gayi. `web/report.sql` bhi database team se frontend ke paas chala gaya. Aakhri milne wali line jeetti hai, isliye **aam upar, khaas neeche**.
### Q10.3
- "Yeh loop har item par database jaata hai. 100 item par 100 query. Ek hi query mein la sakte hain? Example chahiye to bolo."
- "Mujhe yeh hissa samajhne mein 5 minute lage. Do chhote function mein todein?"
- "zaroori: rakam 0 ho to yahan ZeroDivisionError aayega. Ek test ke saath jaanch jod do."

Teeno mein: kya, kyun, aur aage ka raasta.
### Q10.4
Chaar PR, isi kram mein:

1. Sirf naam badalna, koi bartaav nahi badla. Jaldi review hota hai.
2. Naya table (migration), abhi koi use nahi karta.
3. API + tests, flag ke peeche.
4. Page. Aakhir mein flag kholo.

Har PR akela main mein ja sakta hai aur kuch nahi todta.
### Q10.5
Aaj: reviewer ko naam lekar pyaar se poochho, "10 minute hain? sabse mushkil file `bill.py` hai". Dekho PR bahut bada to nahi, description saaf hai? Koi aur dekh sakta hai?

Team ke liye: "naya kaam uthane se pehle ek review", pehla jawab ek din ke andar, aur CODEOWNERS mein akela insaan nahi, team.
### Q11.1
```bash file=pre-receive
#!/usr/bin/env bash
set -euo pipefail
while read -r purana naya ref; do
  case "$ref" in
    refs/heads/main|refs/heads/feat/*|refs/heads/fix/*) ;;
    refs/heads/docs/*|refs/tags/*) ;;
    *) echo "naam aisa rakho: feat/..., fix/..., docs/..."; exit 1 ;;
  esac
done
```
```sh
. ./nakli-github.sh
cp pre-receive github.git/hooks/ && chmod +x github.git/hooks/pre-receive
cd riya && git switch -q -c mera-kaam
git push -u origin mera-kaam 2>&1 | grep remote: | sed 's/ *$//'
git branch -m feat/mera-kaam
git push -q -u origin feat/mera-kaam && echo "chala gaya"
```
Asli GitHub par ruleset ka "restrict creations" rule naam ke pattern par lagakar yeh kaam karta hai.
### Q11.2
(a) Do log: 1 review rakho, code owner wali shart hata sakte ho. Ek chhutti par ho to bypass kaun dega, yeh likh lo.
(b) Paisa: `required_approving_review_count: 2`, code owner zaroori, dastakhat zaroori, deploy par alag manzoori.
(c) Open source: baahar walon ke workflow bina manzoori na chalein, token sirf padhne wala, secrets PR ko kabhi nahi, `CODEOWNERS` mein `.github/` maintainers ka.
### Q11.3
```json file=r.json
{"name": "main", "enforcement": "active", "rules": [
  {"type": "non_fast_forward"},
  {"type": "pull_request",
   "parameters": {"required_approving_review_count": 1}}]}
```
```python
import json

r = json.load(open("r.json"))
rules = {x["type"]: x.get("parameters", {}) for x in r["rules"]}
print("chalu:", r["enforcement"] == "active")
print("force push band:", "non_fast_forward" in rules)
print("review:", rules.get("pull_request", {}).get(
    "required_approving_review_count", 0))
```
`enforcement` bhi dekho. `disabled` ruleset kaagaz par sakht dikhta hai, rokta kuch nahi.
### Q11.4
1. Organization se hatao (saari repo ki pahunch khatam).
2. Uske banaye tokens, deploy keys, GitHub App, webhook dekho. Kya koi pipeline uske nijee token par chal rahi hai?
3. Jo saanjhe secrets usne dekhe the unhe badlo.
4. CODEOWNERS, environment ke reviewer, admin list se naam badlo.
5. Uske khule PR aur issue kisi ko do. Cloud, database, chat ki pahunch bhi band karo.

Yeh sab usi din, jhagde ki wajah se nahi, aadat ki wajah se.
### Q11.5
Seedha nahi. Major = kuch toot sakta hai. Changelog ka "breaking changes" padho, dekho hum woh hissa use karte hain ya nahi, aur kya hamare tests us raaste se guzarte hain. CI hara hona utna hi saboot hai jitne tumhare tests achhe hain. Phir staging par chala kar jodo, akele, doosre updates ke saath nahi.
### Q12.1
(a) `v2.3.5`, (b) `v2.4.0`, (c) release hi nahi, (d) `v3.0.0`. `!` kism se bada hai.
### Q12.2
- "changes" → `refactor(bill): total nikaalne ka code ek jagah`
- "fixed bug" → `fix(login): khaali OTP par 500 ki jagah 400 do (#41)`
- Teesra ek commit nahi, teen hain: `feat(api): /v2/bills jodo`, `feat(api)!: /v1/bill hatao`, `docs: v2 par jaane ka tareeka`
### Q12.3
```python file=version.py
import re

def agla(tag, commits):
    a, b, c = map(int, tag.lstrip("v").split("."))
    toda = any("BREAKING CHANGE:" in body or re.match(r"\w+(\(.*?\))?!:", t)
               for t, body in commits)
    kism = {re.match(r"\w+", t)[0] for t, _ in commits}
    if toda:
        return f"v{a}.{b + 1}.0" if a == 0 else f"v{a + 1}.0.0"
    if "feat" in kism:
        return f"v{a}.{b + 1}.0"
    return f"v{a}.{b}.{c + 1}" if kism & {"fix", "perf"} else None
```
```python pytest
import pytest
from version import agla

@pytest.mark.parametrize("tag, commits, sahi", [
    ("v1.2.3", [("fix: a", "")], "v1.2.4"),
    ("v1.2.3", [("fix: a", ""), ("feat(x): b", "")], "v1.3.0"),
    ("v1.2.3", [("docs: a", "")], None),
    ("v1.2.3", [("feat!: a", "")], "v2.0.0"),
    ("v1.2.3", [("fix: a", "BREAKING CHANGE: b hata")], "v2.0.0"),
    ("v0.4.1", [("feat!: a", "")], "v0.5.0"),
    ("v1.9.9", [("fix: a", "")], "v1.9.10"),
])
def test_agla(tag, commits, sahi):
    assert agla(tag, commits) == sahi
```
`1.9.10` bada hai `1.9.9` se. Text ki tarah milaoge to ulta niklega, isliye `int`.
### Q12.4
```text
# Dukaan
Chhoti dukaanon ke liye bill banane ki API. (1 line: kya, kiske liye)

Shuru karo (5 minute):
  1. Chahiye: Python 3.14, Docker
  2. cp .env.example .env
  3. docker compose up -d
  4. http://localhost:8000/docs kholo

Test        : pytest
Dhaancha    : api/ web/ db/   (har ek par 1 line)
Badlaav     : CONTRIBUTING.md padho
Deploy      : docs/deploy.md
Madad       : #dukaan channel, maalik: backend team
License     : MIT
```
Jaanchne ka tareeka: kisi naye insaan ko do aur chup baitho. Jahan atke, wahan README galat hai.
### Q12.5
1. Pehle production ko v1.4 par wapas (Chapter 16). Label baad ka kaam hai.
2. Tag **mat** khiskao, mat mitao. GitHub release par upar likho: "Galat bill, 1.5.1 lo".
3. `fix(bill): ...` test ke saath, `v1.5.1` nikaalo.
4. Grahak ko saaf batao: kya galat tha, kis tareekh se kis tareekh tak ke bill, kya karein.
5. Library ho to package registry mein us version ko "yank" / "deprecate" karo.
### R2.1
Commit = album ki photo, peeche likha hai kisne, kab, pehle wali kaunsi. Tree = photo mein kaunsi cheez kahan rakhi hai. Blob = khud cheez. Branch = "sabse nayi yeh" wali parchi. HEAD = meri ungli abhi kis parchi par hai.
### R2.2
Merge: dono itihaas waise hi, ek jodne wala commit. Rebase: mere commits ki nakal nayi jagah, naye hash. Squash: sab ek commit mein. Golden rule: jo commits doosron ke paas hain unhe rebase mat karo.
### R2.3
(a) `git revert`, (b) `git restore`, (c) `git reset --soft HEAD~1`.
### R2.4
Taaza main se branch, chhote commits, push aur PR, review + CI, squash merge, deploy aur branch mitao.
### R2.5
Dono ne alag files badli, isliye conflict nahi. Par ek ne function badla aur doosre ne purane tareeke se use kiya. Ilaaj: "branch main ke saath taaza ho" wali shart, ya merge queue, jo jodi hui haalat par CI chalati hai.
### R2.6
`pull_request` (bina review merge), `required_status_checks` (laal CI), `non_fast_forward` (force push), `deletion` (branch mitana), `required_linear_history` (merge commit). `require_code_owner_review` bhi: maalik ki nazar ke bina badlaav.
### R2.7
Chaabi badlo, log mein dekho use hui ya nahi, code ko secret manager par lao, itihaas saaf karo aur push protection lagao.
### R2.8
```sh
. ./nayi-repo.sh r
likho a.txt "0" "Shuru"
git switch -q -c b && echo "b" > a.txt && git commit -qam "B"
git switch -q main && echo "m" > a.txt && git commit -qam "M"
git merge b | grep CONFLICT || true
echo "m aur b" > a.txt
git commit -qam "Dono mila kar" && git log --oneline | head -1
```
### P2
Server ka taala. `MERGE_BUTTON` hamare nakli GitHub ka button hai:
```bash file=pre-receive
#!/usr/bin/env bash
set -euo pipefail
while read -r purana naya ref; do
  if [ "$ref" = refs/heads/main ] && [ "${MERGE_BUTTON:-}" != 1 ]; then
    echo "main par seedha push band hai. PR kholo."; exit 1
  fi
done
```
Merge button. Alag clone mein kaam karta hai, kisi ke laptop ko nahi chhedta:
```bash file=jodo.sh
#!/usr/bin/env bash
# jodo.sh <branch> <squash ka message>
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
branch="$1"; title="$2"
echo "$title" | grep -qE '^(feat|fix|docs|chore)(\(.+\))?!?: .+ \(#[0-9]+\)$' \
  || { echo "title galat: $title"; exit 1; }

kaam="$(mktemp -d)"; trap 'rm -rf "$kaam"' EXIT
git clone -q "$root/github.git" "$kaam/r" && cd "$kaam/r"
git config user.name "merge-button"
git config user.email "button@example.com"
if ! git merge -q --squash "origin/$branch" >/dev/null 2>&1; then
  echo "conflict: $branch ko main par rebase karo"; exit 1
fi
bash test.sh || { echo "CI laal, merge nahi"; exit 1; }
git commit -q -m "$title"
MERGE_BUTTON=1 git push -q origin HEAD:main
git push -q origin --delete "$branch"
echo "joda: $title"
```
Poori rihearsal:
```bash file=rihearsal.sh
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
rm -rf github.git riya aman
. ./nakli-github.sh
g() { git -C "$1" "${@:2}"; }

# shuru ka code aur test
printf 'dosa 80\n' > riya/menu.txt
cat > riya/test.sh <<'T'
# har line: naam daam, aur daam number ho
awk 'NF != 2 || $2 !~ /^[0-9]+$/ {exit 1}' menu.txt
T
g riya add . && g riya commit -q -m "chore: menu aur test"
g riya push -q && g aman pull -q
cp pre-receive github.git/hooks/ && chmod +x github.git/hooks/pre-receive

echo "1. main par seedha push"
g riya commit -q --allow-empty -m "chore: jaldi"
g riya push 2>&1 | grep remote: | sed 's/ *$//' || true
g riya reset -q --hard origin/main

echo "2. riya ka PR"
g riya switch -q -c feat/idli
printf 'idli 40\n' >> riya/menu.txt
g riya commit -qam "feat: idli" && g riya push -q -u origin feat/idli
g aman switch -q -c feat/vada               # aman purane main par
printf 'vada 30\n' >> aman/menu.txt
g aman commit -qam "feat: vada" && g aman push -q -u origin feat/vada
bash jodo.sh feat/idli "feat: idli jodo (#1)"

echo "3. aman ka PR"
bash jodo.sh feat/vada "feat: vada jodo (#2)" || true
g aman fetch -q
g aman rebase origin/main >/dev/null 2>&1 || true
printf 'dosa 80\nidli 40\nvada 30\n' > aman/menu.txt
g aman add menu.txt
GIT_EDITOR=true git -C aman rebase --continue >/dev/null 2>&1
g aman push -q --force-with-lease
bash jodo.sh feat/vada "feat: vada jodo (#2)"

echo "4. release"
g riya switch -q main && g riya pull -q
g riya tag -a v1.0.0 -m "1.0.0"
g riya branch release/1.0
g riya push -q origin v1.0.0 release/1.0

echo "5. aage badhe, phir hotfix"
g riya switch -q -c feat/chai
printf 'chai 10\n' > riya/peena.txt
g riya add . && g riya commit -q -m "feat: chai"
g riya push -q -u origin feat/chai
bash jodo.sh feat/chai "feat: chai jodo (#3)"
g aman switch -q main && g aman pull -q
g aman switch -q -c fix/dosa
printf 'dosa 85\nidli 40\nvada 30\n' > aman/menu.txt
g aman commit -qam "fix: dosa" && g aman push -q -u origin fix/dosa
bash jodo.sh fix/dosa "fix: dosa ka daam sahi (#4)"
g riya switch -q main && g riya pull -q
g riya switch -q release/1.0
g riya cherry-pick -x main >/dev/null
g riya tag -a v1.0.1 -m "1.0.1"
g riya push -q origin release/1.0 v1.0.1

echo "6. jaanch"
hub() { git --git-dir="$root/github.git" "$@"; }
[ -z "$(hub log --merges --oneline main)" ] && echo "main seedhi line"
hub show main:menu.txt     | grep -q "dosa 85" && echo "fix main mein"
hub show v1.0.1:menu.txt   | grep -q "dosa 85" && echo "fix v1.0.1 mein"
hub ls-tree --name-only v1.0.1 | grep -q peena || echo "chai v1.0.1 mein nahi"
```
```sh
bash rihearsal.sh
git --git-dir=github.git log --oneline --graph --all
bash rihearsal.sh > doosri.txt && tail -4 doosri.txt
```
- Pehli baar vada wala PR ruka: Aman ki branch purani thi aur dono ne file ke ant mein likha tha. Aman ne **apni** branch rebase ki, main ko kisi ne nahi chhua.
- `jodo.sh` test **jodne ke baad** wali haalat par chalata hai, branch akeli par nahi. Yahi merge queue ka idea hai.
- Hook environment ka `MERGE_BUTTON` padhta hai kyunki yahan server bhi isi computer par hai. Asli GitHub par yeh kaam uske khaate aur ijazat karte hain, koi env variable nahi.
- Hotfix pehle main (#4), phir `-x` ke saath release par. v1.0.1 mein chai nahi aayi, kyunki release branch par sirf fix laaye.

**Asli GitHub par kadam:**
```sh norun
gh repo create dukaan --public --source . --push
gh repo edit --enable-squash-merge --enable-merge-commit=false \
  --enable-rebase-merge=false --delete-branch-on-merge \
  --enable-auto-merge
gh api repos/OWNER/dukaan/rulesets --method POST --input main-ruleset.json
gh pr create --fill
gh pr merge --squash --auto
gh release create v0.1.0 --generate-notes
```
Akele ho to ruleset mein review ki ginti 0 rakho, warna apna PR khud approve nahi kar paoge. CI wali shart phir bhi rakho.
