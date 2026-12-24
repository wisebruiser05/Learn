# Part 2: Git aur GitHub best practices

## 6. Git andar se: photo, dabba aur parchi

### Kahani
Dadi ki almaari mein parivaar ke album hain. Har photo ke peeche likha hai: kisne kheenchi, kab, aur **isse pehle wali photo kaunsi thi**. Purani photo koi badalta nahi, bas nayi jodte hain. Album par ek parchi chipki hai: "sabse nayi yeh hai". Git bilkul yahi album hai. Commit = photo, branch = parchi.

### Matlab kya hai
- **Repository** (repo) = project ka folder aur uska poora itihaas. Itihaas `.git` folder mein.
- **Commit** = us pal ke poore project ki photo, message aur maa-commit (**parent**) ke naam ke saath.
- **Blob** = ek file ke andar ka maal. **Tree** = folder: kis naam par kaunsa blob.
- **Hash** = maal se nikla 40 akshar ka naam. Ek bhi akshar badla to naam badla. Isliye itihaas chupke se nahi badal sakta.
- **Branch** = sirf ek chalti parchi, jo ek commit par ungli rakhti hai.
- **HEAD** = "main abhi kahan hoon". Aam taur par kisi branch par.
- **Index** (**staging area**) = agli photo mein kya-kya aayega, uski taiyaari ki mez.
- **Reflog** = HEAD kahan-kahan gaya, uski nijee diary.

```text
working folder  --git add-->  index  --git commit-->  itihaas (.git)
  (likh rahe ho)             (mez par)                (album mein)
```

### Code
Is part mein baar-baar nayi repo banegi. Yeh chhota script wahi karta hai. Naam sirf **is repo** ke liye rakha hai, tumhare computer ki apni setting nahi chhedta:

```bash lib=nayi-repo.sh
# aise chalao:  . ./nayi-repo.sh dukaan
git init -q -b main "$1" && cd "$1"
git config user.name "Riya"
git config user.email "riya@example.com"

likho() {               # likho <file> <line> <commit message>
  echo "$2" >> "$1"
  git add "$1"
  git commit -q -m "$3"
}
```

Ab dabbon ke andar jhaankte hain:

```sh
. ./nayi-repo.sh dukaan
mkdir menu && echo "dosa 80" > menu/naashta.txt
git add .
git commit -q -m "Menu jodo"
git cat-file -p HEAD
git cat-file -p HEAD^{tree}
git cat-file -p HEAD:menu
git cat-file -p HEAD:menu/naashta.txt
```

Branch aur HEAD sach mein kya hain? Chhoti text files:

```sh
cd dukaan
cat .git/HEAD
cat .git/refs/heads/main
git switch -q -c naya-bhaav
cat .git/HEAD
git log --oneline --all --decorate
```

Index yaani mez. Ek hi file do haalat mein ho sakti hai:

```sh
cd dukaan
echo "idli 40" >> menu/naashta.txt
git add menu/naashta.txt
echo "vada 30" >> menu/naashta.txt
git status --short
git diff --staged | tail -2
git diff | tail -1
git commit -q -m "Idli jodo"
git status --short
```

Reflog, tumhari nijee diary:

```sh
cd dukaan
git commit -qam "Vada jodo"
git switch -q main
git reflog
```

Aur `.gitignore`: jo album mein kabhi nahi jaana chahiye:

```text file=ignore-namoona
# secrets
.env
.env.*
!.env.example
# machine ki banayi cheezein
__pycache__/
node_modules/
dist/
*.log
# editor aur computer
.idea/
.DS_Store
```

```sh
. ./nayi-repo.sh app
cp ../ignore-namoona .gitignore
touch .env .env.example app.log main.py
git status --short
git check-ignore -v .env app.log
echo "raaz" > purana.env && git add purana.env && git commit -q -m "x"
echo "purana.env" >> .gitignore
echo "badla" > purana.env
git status --short
git rm -q --cached purana.env
git status --short
```

### Line by line
- Commit ke andar sirf: ek `tree`, likhne wala, tareekh, message. Doosre commit mein `parent` bhi hoga. Poori photo ka naam hai, badlaav ka nahi. Badlaav (`git diff`) git do photo mila kar nikaalta hai.
- `tree` mein `menu` ek aur tree hai, uske andar blob. Do file ka maal same ho to blob ek hi banta hai.
- `.git/HEAD` mein likha tha `ref: refs/heads/main`, yaani "main wali parchi dekho". Branch banane se sirf ek 41 byte ki file bani. Isliye branch banana muft hai, khoob banao.
- `MM`: pehla M mez par (idli), doosra M sirf folder mein (vada). Commit mein sirf idli gaya. `git add` ke baad file phir badli to dobara `add` chahiye.
- Reflog sabse naya upar dikhata hai. `HEAD@{1}` = ek kadam pehle. Yeh sirf tumhare computer par hai, push nahi hota. Khoya commit yahin se milega (Chapter 8).
- `!.env.example` = "isko mat chhodo". `check-ignore -v` batata hai kis line ne roka.
- `purana.env` ignore mein daalne par bhi `M` dikhta raha, kyunki git use pehle se jaanta tha. `git rm --cached` ne git se hataya, folder mein file bachi. Par purane commit mein raaz abhi bhi hai.

### Galti mat karna
- `git add .` bina dekhe. Pehle `git status`, phir `git diff --staged`. `git add -p` har tukda dikha kar poochhta hai, yeh aadat sabse kaam ki hai.
- 200 MB ki file commit karna. Mita doge tab bhi itihaas mein rahegi aur har clone mein aayegi. Badi file bahar rakho (S3 jaisi jagah) ya **Git LFS** lo.
- "detached HEAD" dekh kar ghabrana. Matlab HEAD kisi branch par nahi, seedha commit par hai. Wahan kaam kiya ho to `git switch -c naya-naam`, bas.

### Yaad rakho
Commit poori photo hai, branch ek parchi hai. Jo commit ho gaya woh lagbhag kabhi nahi khota.

### Practice
Q6.1 Do alag naam ki files mein same text daal kar commit karo. Dikhao ki dono ka blob hash ek hi hai.
Q6.2 `git add` ke baad galat file mez par aa gayi. Use mez se hatao, par badlaav mat khona.
Q6.3 `node_modules/` pehle se commit ho chuka hai. Kadam likho aur chala kar dikhao.
Q6.4 `HEAD~2`, `HEAD^`, `main@{1}` ka matlab batao.
Q6.5 Branch ko mita diya (`git branch -D`). Kya commit mit gaye? Saabit karo.

## 7. Branch, merge, rebase, squash: kaun kab

### Kahani
Riya aur Aman ek hi kahani likh rahe hain, alag copy mein. Jodne ke teen tareeke: (1) dono copy waisi hi rakho aur ek panna jodo "yahan dono mile", (2) Aman apne panne phir se likhe, jaise usne Riya ke baad shuru kiya ho, (3) Aman ke 9 kachche panne phenk kar ek saaf panna jodo. Yahi **merge**, **rebase** aur **squash** hain.

### Matlab kya hai
- **Fast-forward** = main kahin gaya hi nahi tha, bas parchi aage khiska do. Koi naya commit nahi.
- **3-way merge** = dono taraf badla. Git teen photo dekhta hai: tumhari, unki, aur jahan se alag hue (**merge base**). Ek **merge commit** banta hai jiske do parent hain.
- **Rebase** = mere commits uthao, unki nakal main ke sabse naye commit ke baad laga do. Itihaas seedhi line. Hash naye.
- **Squash** = poori branch ka kaam ek hi commit mein.
- **Cherry-pick** = kisi branch se sirf ek commit ki nakal yahan lao.

| | Itihaas | Hash badle? | Kab |
|---|---|---|---|
| Fast-forward | seedha | nahi | branch chhoti, main ruka hua |
| Merge commit | shaakha dikhti hai | nahi | bada kaam jiska itihaas rakhna hai, release branch jodna |
| Rebase | seedha | haan | apni nijee branch ko taaza karna |
| Squash | seedha, 1 PR = 1 commit | haan | GitHub par roz ke PR, "wip", "typo" wale commits |
| Cherry-pick | seedha | haan | ek hi fix ko release branch mein |

### Code
Fast-forward aur 3-way merge:

```sh
. ./nayi-repo.sh ek
likho menu.txt "dosa" "Menu"
git switch -q -c chai
likho chai.txt "chai 10" "Chai jodo"
git switch -q main
git merge chai | head -2
git log --oneline --graph
```

```sh
. ./nayi-repo.sh do
likho menu.txt "dosa" "Menu"
git switch -q -c chai
likho chai.txt "chai 10" "Chai jodo"
likho chai.txt "adrak chai 15" "Adrak chai"
git switch -q main
likho pata.txt "Jaipur" "Pata likho"
git merge -q chai -m "chai branch jodi"
git log --oneline --graph
git log -1 --format="merge ke parent: %p"
```

Wahi kaam rebase se. Hash par nazar rakho:

```sh
. ./nayi-repo.sh teen
likho menu.txt "dosa" "Menu"
git switch -q -c chai
likho chai.txt "chai 10" "Chai jodo"
likho chai.txt "adrak chai 15" "Adrak chai"
git switch -q main
likho pata.txt "Jaipur" "Pata likho"
git switch -q chai
git log --oneline -2
git rebase -q main
git log --oneline --graph
git switch -q main && git merge --ff-only chai | head -1
```

Squash aur cherry-pick:

```sh
. ./nayi-repo.sh chaar
likho menu.txt "dosa 80" "Menu"
git switch -q -c offer
likho offer.txt "10%" "wip"
likho offer.txt "15%" "typo theek"
likho menu.txt "idli 40" "Idli jodo"
git switch -q main
git cherry-pick offer | head -1
git merge --squash offer
git commit -q -m "Offer page jodo (#12)"
git log --oneline --graph
git branch -d offer 2>&1 | head -1 || true
```

Ab **golden rule**: jo commits doosron ke paas pahunch gaye, unhe rebase mat karo. Iske liye team chahiye. Yeh script ek bare repo ko GitHub bana deta hai:

```bash lib=nakli-github.sh
# github.git = nakli GitHub. riya/ aur aman/ = do laptop
git init -q --bare -b main github.git
for n in riya aman; do
  git clone -q github.git "$n" 2>/dev/null
  git -C "$n" config user.name "$n"
  git -C "$n" config user.email "$n@example.com"
  git -C "$n" config advice.diverging false
done
echo "# Dukaan" > riya/README.md
git -C riya add . && git -C riya commit -q -m "Shuruaat"
git -C riya push -q -u origin main
git -C aman pull -q
```

```sh fail
. ./nakli-github.sh
cd riya && git switch -q -c login
echo "login" > login.txt && git add . && git commit -qm "Login"
git push -q -u origin login
cd ../aman && git fetch -q && git switch -q login
echo "otp" > otp.txt && git add . && git commit -qm "OTP (Aman)"
git push -q
cd ../riya
git commit -q --amend -m "Login page"
git push 2>&1 | grep '\[rejected'
git push --force-with-lease 2>&1 | grep rejected
git fetch -q && git log --oneline --graph --all
```

### Line by line
- Fast-forward mein koi merge commit nahi bana, `main` ki parchi bas aage gayi.
- 3-way merge ke `%p` mein do parent hain. `git log --first-parent` sirf main ki line dikhata hai, bheed mein bahut kaam ka.
- Rebase ke baad "Chai jodo" ka hash badal gaya: parent badla, to photo ka naam bhi badla. Maal wahi, commit naya.
- `--squash` sirf mez par saamaan rakhta hai, commit tum karte ho. Itihaas mein "wip" aur "typo theek" kabhi nahi dikhenge. Git ko yaad nahi rehta ki branch jud gayi, isliye `branch -d` ne mana kiya. `-D` se mitao.
- Idli wala badlaav cherry-pick se pehle hi main mein tha. Dono taraf bilkul same badlaav ho to git ladta nahi, isliye squash aaram se hua.
- `--amend` bhi purana commit badalna hai. Riya ka push ruka, kyunki GitHub par Aman ka OTP wala commit tha jo uske paas nahi. `--force` kar deti to Aman ka kaam gayab. `--force-with-lease` ne bhi roka: "GitHub waisa nahi jaisa tumne aakhri baar dekha tha".

**GitHub par button kaunsa dabayein?** PR band karte waqt teen button hote hain: *Create a merge commit*, *Squash and merge*, *Rebase and merge*. Zyada tar teams ek hi chunti hain. Aasaan shuruaat: **sirf squash**. Main par har commit = ek PR, aur ulta karna (`revert`) ek command. Repo ki settings mein baaki do band kar do.

Roz ka tareeka, apni branch par:

```sh norun
git fetch origin
git rebase origin/main          # apni nijee branch taaza karo
git push --force-with-lease     # sirf apni branch par
git config --global pull.rebase true     # bekaar "Merge branch main" band
```

### Galti mat karna
- `main` par `git push --force`. Kabhi nahi. Chapter 11 mein is par taala lagayenge.
- Jis branch par do log kaam kar rahe hain use rebase karna. Wahan merge karo, ya pehle baat karo.
- 3 hafte purani branch ko ek din mein jodna. Roz `main` se taaza karo, ya kaam ko chhota todo.
- `git fetch` ke turant baad bina dekhe `--force-with-lease`: ab git samjhega tumne dekh liya. `--force-if-includes` saath lagao to woh yeh bhi jaanchta hai ki naya kaam sach mein tumhari branch mein aaya.

### Yaad rakho
Apna nijee kaam rebase, sabke saath wala kaam merge, PR squash.

### Practice
Q7.1 `git merge --no-ff` se fast-forward wali haalat mein bhi merge commit banao. Iska fayda kya hai?
Q7.2 Teen kachche commits ko push se pehle ek banao, bina `rebase -i` ke.
Q7.3 `main` par ek commit galti se kar diya, `feature` branch par hona tha. Theek karo.
Q7.4 `git log --oneline main..feature` aur `main...feature` mein farak dikhao.
Q7.5 Team ke liye likho: squash, merge ya rebase? Tumhara chunaav aur 3 kaaran, aur ek nuksaan bhi.

## 8. Conflict aur galti sudharna: undo ka dabba

### Kahani
Ek hi bill par Riya ne likha "Rs 90" aur Aman ne "Rs 85". Munshi khud faisla nahi kar sakta, woh dono parchi saamne rakh kar poochhta hai: "sahi kaunsa?" Yeh **conflict** hai: jhagda nahi, sawaal. Aur agar galat bill chhap gaya? Phaadna hai, ulta bill banana hai, ya register se panna nikaalna hai? Teeno alag cheezein hain.

### Matlab kya hai
- **Conflict** = dono taraf ek hi jagah alag badla. Git insaan se poochhta hai.
- **rerere** = "reuse recorded resolution": ek baar suljhaya, agli baar git khud wahi kare.
- **stash** = adhoora kaam almaari mein rakh do, baad mein nikaal lo.
- **bisect** = aadha-aadha karke dhoondna ki kis commit ne bug laaya.

| Kya karna hai | Command | Itihaas badla? |
|---|---|---|
| File ka badlaav phenkna (commit nahi hua) | `git restore file` | nahi |
| File ko mez se utaarna | `git restore --staged file` | nahi |
| Aakhri commit kholna, kaam rakhna | `git reset --soft HEAD~1` | haan, sirf nijee branch par |
| Commit aur kaam dono phenkna | `git reset --hard HEAD~1` | haan, **khatarnaak** |
| Push ho chuke commit ko ulta karna | `git revert <hash>` | nahi, naya ulta commit |

### Code
Conflict banate aur suljhate hain. `zdiff3` beech mein asli purani line bhi dikhata hai:

```sh fail
. ./nayi-repo.sh dukaan
git config merge.conflictStyle zdiff3
git config rerere.enabled true
likho menu.txt "dosa 80" "Menu"
git switch -q -c aman
echo "dosa 85" > menu.txt && git commit -qam "Dosa 85"
git switch -q main
echo "dosa 90 (ghee)" > menu.txt && git commit -qam "Ghee dosa 90"
git merge aman
cat menu.txt
git status --short
```

```sh
cd dukaan
echo "dosa 85 (ghee)" > menu.txt
git diff --check && echo "koi nishaan nahi bacha"
git add menu.txt && git commit -q -m "aman joda: 85, ghee ke saath"
git log --oneline --graph
git reset -q --hard HEAD~1
git merge aman 2>&1 | tail -2 || true
cat menu.txt
```

Ab revert aur reset:

```sh
. ./nayi-repo.sh ulta
likho a.txt "ek" "Ek"
likho a.txt "do" "Do (bug hai)"
likho b.txt "teen" "Teen"
git revert --no-edit HEAD~1 | head -1
git log --oneline
cat a.txt
git reset -q --soft HEAD~1
git status --short
```

Khoya hua commit wapas:

```sh
. ./nayi-repo.sh khoya
likho a.txt "ek" "Ek"
likho a.txt "3 ghante ka kaam" "Bada kaam"
git reset -q --hard HEAD~1
cat a.txt
git reflog -2
git branch bachao HEAD@{1}
git show bachao:a.txt
```

Stash: beech mein boss bola "pehle yeh theek karo":

```sh
. ./nayi-repo.sh adhoora
likho a.txt "ek" "Ek"
echo "aadha kaam" >> a.txt && echo "nayi file" > naya.txt
git stash push -q -u -m "bill page aadha"
git status --short && git stash list
likho fix.txt "theek" "Zaroori fix"
git stash pop -q
git status --short
```

Bisect: 60 commits, bug kahin beech mein. Git khud test chalaye:

```sh
. ./nayi-repo.sh bug
for i in $(seq 1 60); do n=$i; [ $i -ge 43 ] && n="bug $i"; \
  echo "$n" > n.txt; git add .; git commit -q -m "Commit $i"; done
git bisect start HEAD HEAD~59 > ../bisect.log
git bisect run sh -c '! grep -q bug n.txt' >> ../bisect.log
grep -c "running" ../bisect.log
git log -1 --format="pakda gaya: %s" refs/bisect/bad
git bisect reset 2>&1 | tail -1
```

**Secret leak ho gaya.** Pehle dekho kahan-kahan hai:

```sh
. ./nayi-repo.sh leak
likho app.py "print('hi')" "App"
likho config.py "KEY='NAKLI-raaz-123'" "Config"
likho config.py "# saaf" "Aur kaam"
echo "import os; KEY=os.environ['KEY']" > config.py
git commit -qam "Key hatayi"
grep -r NAKLI . --include='*.py' || echo "folder mein nahi"
git log --all --oneline -S "NAKLI-raaz-123"
```

Is kram mein chalo:

1. **Chaabi badlo** (rotate), abhi, sabse pehle. Leak hui chaabi jal chuki hai, mitane se theek nahi hoti.
2. Provider ke log mein dekho: kisi ne use ki?
3. Code ko environment ya secret manager se padhne wala banao.
4. Itihaas saaf karna ho to `git filter-repo`. Isse saare hash badalte hain, sabko dobara clone karna padega.
5. Aage ke liye push protection aur pre-commit jaanch (Chapter 11).

```sh norun
pip install git-filter-repo
git clone --mirror git@github.com:riya/dukaan.git saaf && cd saaf
echo 'NAKLI-raaz-123==>HATAYA' > ../badlo.txt
git filter-repo --replace-text ../badlo.txt
git push --force --mirror origin       # team ko pehle bata kar
```

### Line by line
- `<<<<<<<` se `|||||||` tak tumhara (HEAD), `|||||||` se `=======` tak asli purana, neeche `>>>>>>>` tak unka. Purana dekh kar pata chala: Aman ne daam badla, Riya ne daam aur ghee. Sahi jawab dono ko mila kar bana, kisi ek ko chun kar nahi.
- `UU` = dono ne badla, abhi suljha nahi. `git diff --check` bache hue nishaan pakadta hai.
- Doosri baar merge kiya to `rerere` ne purana hal khud laga diya. File sahi thi, bas `add` aur `commit` baaki.
- `revert` ne "do" ko hataya par itihaas mein teeno rahe, upar ek ulta commit juda. Push ho chuki cheez ka yahi ek tareeka hai. `reset --soft` ne commit khola, badlaav mez par bacha.
- `reset --hard` ke baad bhi `HEAD@{1}` se kaam wapas aaya. Jo **commit hi nahi hua tha** woh wapas nahi aata.
- `-u` ne nayi file bhi stash mein rakhi, warna `naya.txt` peeche chhoot jati.
- 60 commits mein bug dhoondne ko sirf 6 test lage, kyunki har baar aadhe chhante. Script ka exit code 0 = achha, 1 = bura.
- `-S` ne woh saare commit dikhaye jahan woh text juda ya hata. Folder saaf hai, par itihaas mein raaz abhi bhi hai.

Rebase mein conflict aaye to ek ulti baat: wahan `ours` = main, `theirs` = **tumhara** commit, kyunki git main par khada ho kar tumhare commits laga raha hai. Suljhao, `git add`, `git rebase --continue`. Uljhe to `git rebase --abort`, sab pehle jaisa.

### Galti mat karna
- Conflict mein bina padhe "accept mine". Doosre ka kaam chupchap gaya, aur test bhi shayad na pakde. Suljhane ke baad tests **zaroor** chalao.
- `git restore .` ya `reset --hard` se pehle `git status` na dekhna. Bina commit wala kaam reflog mein nahi hota. Shak ho to `git stash`.
- Stash ko almaari samajh kar mahine bhar rakhna. Ek ghante se zyada ho to branch bana kar commit karo.
- Merge commit ko revert karna ho to `git revert -m 1 <hash>`. Baad mein wahi branch phir jodni ho to pehle us revert ko revert karna padta hai.
- Leak hui chaabi ko "repo private hai" bol kar chhod dena.

### Yaad rakho
Push nahi hua: reset chalega. Push ho gaya: sirf revert. Kuch khoya: reflog. Raaz leak: pehle chaabi badlo.

### Practice
Q8.1 Do branch ek hi list mein alag-alag nayi line jodti hain. Conflict suljhao, dono line rakho.
Q8.2 Conflict wali file mein poori "unki" copy lena ho to command kya hai? Chala kar dikhao.
Q8.3 Galti se mitayi file (commit ho chuki thi, 2 commit pehle mitayi) wapas lao.
Q8.4 `git blame` se batao ek line kisne likhi. Iska sahi use kya hai, galat kya?
Q8.5 Kisi ne raat ko GitHub par AWS key daal di. Pehle 10 minute ka plan likho.

## 9. Team ka tareeka: branch strategy

### Kahani
Ek sadak par gaadiyan kaise chalein? Gaon mein ek hi sadak: sab dheere, dhyan se, par seedha pahunchte hain. Railway mein alag patri, signal, time table: bhaari maal ke liye theek, par ek dabba jodne mein do din. Code ke liye bhi "trafik ke niyam" chahiye. Inhe **branch strategy** kehte hain.

### Matlab kya hai
- **Trunk-based** = sab ek hi `main` (trunk) mein, din mein ek-do baar. Branch kuch ghante ki. Adhoora kaam **feature flag** ke peeche.
- **GitHub Flow** = `main` hamesha deploy layak. Har kaam ki chhoti branch, PR, review, merge, deploy.
- **GitFlow** = `main` + `develop` + `feature/*` + `release/*` + `hotfix/*`. Kai lambi branch.
- **Release branch** = `release/1.4`: is version ko sambhalna hai, naya feature isme nahi aayega.
- **Feature flag** = code mein switch: naya hissa deploy ho gaya, par abhi band hai.
- **Monorepo** = kai apps ek hi repo mein. **Polyrepo** = har app ki apni repo.

| | Trunk-based | GitHub Flow | GitFlow |
|---|---|---|---|
| Lambi umar wali branch | sirf main | sirf main | main, develop |
| Branch ki umar | ghante | 1-3 din | hafte |
| Kiske liye | mazboot tests, din mein kai deploy | zyada tar web teams | jo version bech kar purane bhi sambhalte hain |
| Dard | bina tests ke toot jata hai | PR atak gaye to der | merge ka bojh, der se deploy |

**Shuru kahan se?** GitHub Flow. Tests mazboot ho jayein to branch aur chhoti karo, apne aap trunk-based ban jayega. GitFlow sirf tab jab ek waqt mein kai version zinda hon. Us tareeke ko likhne wale ne bhi baad mein apne lekh par note joda ki lagataar deploy hone wali web app ke liye GitHub Flow jaisa saral tareeka lo.

### Code
GitHub Flow ka ek poora din. `github.git` hamara nakli GitHub hai:

```sh
. ./nakli-github.sh && cd riya
git switch -q -c feat/12-upi-payment
echo "upi" > upi.txt && git add . && git commit -qm "feat: UPI payment"
git push -q -u origin feat/12-upi-payment
cd ../aman
echo "pata" > pata.txt && git add . && git commit -qm "docs: pata"
git push -q
cd ../riya && git fetch -q
git log --oneline --graph --all
git rebase -q origin/main && git push -q --force-with-lease
git switch -q main && git pull -q
git merge -q --squash feat/12-upi-payment >/dev/null
git commit -q -m "feat: UPI payment (#12)" && git push -q
git push -q origin --delete feat/12-upi-payment
git branch -q -D feat/12-upi-payment
git log --oneline
```

Asli GitHub par beech ka squash tum nahi, "Squash and merge" button karta hai.

Version 1.4 grahakon ke paas hai, main aage badh gaya. Ab ek suraksha fix dono jagah chahiye. Pehle main mein, phir release mein cherry-pick (**backport**):

```sh
. ./nayi-repo.sh dukaan
likho app.txt "v1.4 ka code" "feat: bill page"
git tag -a v1.4.0 -m "1.4.0" && git branch release/1.4
likho naya.txt "2.0 ka kaam" "feat: naya design"
likho bill.txt "check lagaya" "fix: bill minus nahi hoga"
git switch -q release/1.4
git cherry-pick -x main | head -1
git tag -a v1.4.1 -m "1.4.1"
git log --oneline --graph --all
git log -1 --format=%B
```

Feature flag. Naya code live hai par sirf kuch logon ko dikhta hai:

```python file=flags.py
import hashlib

FLAGS = {
    "upi": {"chalu": True, "percent": 20, "log": {"riya"}},
    "dark": {"chalu": False, "percent": 100, "log": set()},
}

def on(flag: str, user: str) -> bool:
    f = FLAGS.get(flag)
    if not f or not f["chalu"]:             # anjaan flag = band
        return False
    if user in f["log"]:
        return True
    n = hashlib.sha256(f"{flag}:{user}".encode()).digest()
    return int.from_bytes(n[:4], "big") % 100 < f["percent"]
```

```python
from flags import FLAGS, on

users = [f"user{i}" for i in range(1000)]
print("riya:", on("upi", "riya"), "| dark:", on("dark", "riya"))
pehle = {u for u in users if on("upi", u)}
print("20% par:", len(pehle), "log")
FLAGS["upi"]["percent"] = 50
baad = {u for u in users if on("upi", u)}
print("50% par:", len(baad), "| purane sab andar:", pehle <= baad)
FLAGS["upi"]["chalu"] = False
print("switch band:", sum(on("upi", u) for u in users))
```

Monorepo mein sawaal hota hai: is PR se kaunsi app badli? Sirf uske test chalao:

```sh
. ./nayi-repo.sh mono
mkdir -p apps/api apps/web libs/paisa
likho apps/api/a.py "api" "api"
likho apps/web/w.ts "web" "web"
likho libs/paisa/p.py "paisa" "paisa"
git switch -q -c badlaav
likho apps/web/w.ts "naya" "feat(web): button"
git diff --name-only main...HEAD | cut -d/ -f1-2 | sort -u
likho libs/paisa/p.py "naya" "fix(paisa): round"
git diff --name-only main...HEAD | cut -d/ -f1-2 | sort -u
```

### Line by line
- Branch ka naam: `feat/12-upi-payment` = kism, issue number, kaam. Dekhte hi samajh aata hai.
- Riya ne push se pehle `origin/main` par rebase kiya, isliye Aman ka commit uske neeche aa gaya. Squash ke baad `main` seedhi line hai.
- Kaam khatam, branch bhi khatam. GitHub ki settings mein "Automatically delete head branches" chalu kar do.
- `-x` ne message mein likh diya ki yeh kis commit ki nakal hai. Mahine baad "yeh fix 1.4 mein gaya tha?" ka jawab yahi deta hai. Hamesha pehle `main`, phir release. Ulta kiya to agle version mein bug laut aayega.
- Flag mein hash se tay hota hai, `random` se nahi. Isliye ek user ko har baar wahi dikhta hai, aur 20 se 50 karne par purane log bahar nahi hue.
- "Switch band" mein ek line badli, deploy nahi. Yeh sabse tez rollback hai.
- Libs badli to un sab apps ke test bhi chalne chahiye jo use karti hain. Yeh naksha Nx, Turborepo, Bazel jaise auzaar rakhte hain.

**Monorepo ya alag repo?** Monorepo: ek PR mein API aur website dono badlo, par CI ko samajhdaar banana padega. Alag repo: har team azaad, par ek badlaav ke liye teen PR aur version ka hisaab. Chhoti team, judi hui apps: monorepo aasaan rehta hai.

**Submodule** = ek repo ke andar doosri repo ka **bookmark**. Code copy nahi hota, sirf "us repo ka yeh commit" likha jata hai:

```sh
. ./nayi-repo.sh paisa
likho p.py "v1" "paisa v1"
cd .. && . ./nayi-repo.sh dukaan2
git -c protocol.file.allow=always submodule --quiet add ../paisa libs/paisa
git commit -qm "paisa ko joda"
cat .gitmodules
git ls-tree HEAD libs/
```

`160000 commit` ka matlab: yahan folder nahi, ek commit ka number rakha hai. Nayi clone mein folder khaali milta hai, isliye `git clone --recurse-submodules`. Zyada tar teams ke liye package (npm, PyPI) ya monorepo aasaan hai. Submodule tab lo jab doosri repo ka **pakka** commit chahiye.

### Galti mat karna
- `dev`, `staging`, `prod` naam ki teen branch bana kar unke beech merge karna. Dheere-dheere teeno alag ho jaati hain. Ek hi `main`, ek hi build, aur wahi build teeno **environment** mein (Chapter 16).
- Flag laga kar bhool jana. 40 purane flag = koi nahi jaanta kaunsa raasta chal raha hai. Flag ke saath hi use hatane ka issue banao.
- Hotfix seedha release branch par karke main mein lana bhool jana.
- Bina tests ke trunk-based. Pehle CI, phir raftaar.

### Yaad rakho
Ek main, chhoti branch, adhoora kaam flag ke peeche. Jitni lambi branch, utna bada dard.

### Practice
Q9.1 Kaunsi strategy: (a) 4 logon ki web app, din mein 3 deploy, (b) mobile app jiske 3 purane version zinda hain, (c) 200 log, ek repo, mazboot tests.
Q9.2 `on()` ka test likho: anjaan flag band hai, aur `percent` 0 par bhi list wale user ko milta hai.
Q9.3 Script likho jo batae kaunsi branch 7 din se purani hai.
Q9.4 Release branch par conflict aaya cherry-pick mein. Kadam likho.
Q9.5 Team mein `develop` branch hai aur koi nahi jaanta kyun. Ise hatane ka plan 4 kadam mein.

## 10. Pull Request aur review: do aankhon ka niyam

### Kahani
Bank mein bada cheque ek clerk nahi, do log dekhte hain. Doosra clerk dushman nahi, saathi hai: "yahan zero zyada to nahi?" Par koi 400 panne ki file rakh de aur bole "dekh lo", to doosra bas mohar laga dega. **Pull Request** wahi doosri nazar hai, aur chhota rakhna uski jaan hai.

### Matlab kya hai
- **Pull Request (PR)** = "meri branch ko main mein jodo, pehle dekh lo". Isme badlaav, baat-cheet aur CI ka nateeja ek saath.
- **Draft PR** = "abhi bana raha hoon, disha dekh lo". Merge nahi ho sakta, code owners ko review ki request bhi nahi jaati.
- **CODEOWNERS** = file jo batati hai kis folder ka maalik kaun. PR khulte hi usse review maanga jata hai.
- **Auto-merge** = "saari sharten poori hote hi khud jod dena".
- **Merge queue** = line. Har PR ko main **aur line mein aage walon** ke saath jaanch kar hi jodta hai.
- **Stacked PRs** = bada kaam 3 chhote PR mein, ek ke upar ek.

Achhe PR ke niyam:

| Baat | Kitna |
|---|---|
| Size | 200-300 line ke aas-paas socho. Zyada ho to todo. Yeh kanoon nahi, andaza hai |
| Kaam | ek hi. "Bug fix + poore folder ka naam badla" = 2 PR |
| Pehla review | team tay kare, jaise ek din ke andar |
| Title | aisa ki squash ke baad `main` ka message bane |

### Code
Template. Yeh file repo mein ho to har naya PR isi se khulta hai:

```text file=.github/pull_request_template.md
**Kya aur kyun**
<!-- 2-3 line. Kaunsi dikkat, kiske liye. Closes #12 -->

**Kaise jaancha**
- [ ] Naye tests
- [ ] Khud chala kar dekha (screen badli ho to photo)

**Khatra aur wapsi**
<!-- Kya toot sakta hai? Wapas kaise lenge? Migration hai? -->

**Reviewer kahan dhyan de**
<!-- sabse mushkil file ka naam -->
```

```sh norun
gh auth login
git push -u origin feat/12-upi-payment
gh pr create --draft --title "feat: UPI payment" --body-file pr.md
gh pr ready                                 # draft se bahar
gh pr edit --add-reviewer aman
gh pr checks --watch                        # CI ka haal live
gh pr checkout 12                           # doosre ka PR apne yahan
gh pr diff 12
gh pr review 12 --approve
gh pr review 12 --request-changes --body "minus rakam par test?"
gh pr merge 12 --squash --auto --delete-branch
```

CODEOWNERS. **Aakhri** milne wali line jeetti hai:

```text file=CODEOWNERS
# sabka default
*                       @dukaan/backend
/web/                   @dukaan/frontend
*.sql                   @dukaan/database
/.github/               @dukaan/platform
/web/payment/           @dukaan/frontend @dukaan/suraksha
```

GitHub kaise padhta hai, uska chhota (sirf in patterns jitna) namoona:

```python
from fnmatch import fnmatch

rules = [l.split() for l in open("CODEOWNERS")
         if l.strip() and not l.startswith("#")]

def milta(pattern, path):
    if pattern.startswith("/"):              # folder
        return path.startswith(pattern[1:])
    return fnmatch(path.split("/")[-1], pattern)

def maalik(path):
    mile = [who for pattern, *who in rules if milta(pattern, path)]
    return " ".join(mile[-1]) if mile else "koi nahi"

for p in ["api/bill.py", "web/home.tsx", "web/payment/upi.ts",
          "db/004.sql", "web/report.sql", ".github/workflows/ci.yml"]:
    print(f"{p:<26} {maalik(p)}")
```

Merge queue kyun? Dekho: do PR, **dono akele hare**, jodo to laal, aur git ko koi conflict nahi dikhta:

```sh fail
. ./nayi-repo.sh queue
echo 'def total(x): return sum(x)' > bill.py
echo 'from bill import total; assert total([1, 2]) == 3' > test_a.py
git add . && git commit -qm "Bill"
git switch -q -c pr1
echo 'def total(x, gst): return sum(x) * (1 + gst)' > bill.py
echo 'from bill import total; assert total([1, 2], 0) == 3' > test_a.py
git commit -qam "total ab gst leta hai"
python3 test_a.py && echo "PR 1 hara"
git switch -q main && git switch -q -c pr2
echo 'from bill import total; assert total([5]) == 5' > test_b.py
git add . && git commit -qm "Naya test"
python3 test_a.py && python3 test_b.py && echo "PR 2 hara"
git switch -q main && git merge -q pr1 && git merge -q pr2 -m "dono jode"
python3 test_b.py 2>&1 | tail -1
```

Stacked PR. Neeche wali branch badli to upar wali bhi khisakni chahiye. `--update-refs` ek hi baar mein sab khiska deta hai:

```sh
. ./nayi-repo.sh dher
likho app.txt "app" "Shuru"
git switch -q -c 1-table && likho t.sql "table" "Table banao"
git switch -q -c 2-api && likho api.py "api" "API banao"
git switch -q -c 3-page && likho page.html "page" "Page banao"
git switch -q main && likho x.txt "x" "Main aage badha"
git switch -q 3-page
git rebase -q --update-refs main 2>/dev/null
git log --oneline --graph --all --decorate
```

### Line by line
- Template ka sabse kaam ka hissa "Khatra aur wapsi" hai. Likhte waqt hi pata chal jata hai ki wapsi ka raasta nahi socha.
- `Closes #12` likha to PR default branch mein judte hi issue 12 band.
- `web/report.sql` ko frontend nahi, database team mili, kyunki `*.sql` wali line `/web/` ke **neeche** hai. `/web/payment/` sabse neeche, isliye wahan do maalik. Code owner review zaroori ho to **kisi ek** ki haan kaafi hai.
- GitHub CODEOWNERS ko teen jagah dhoondta hai: `.github/`, root, `docs/`. Woh PR ki **base** branch wali file padhta hai. Team ke paas repo par write ijazat honi chahiye.
- PR 1 aur 2 alag files chhoote the, isliye git khush. Par total ko ab `gst` chahiye tha. Merge queue dono ko jod kar CI chalati hai aur doosre ko line se bahar kar deti hai.
- Merge queue ke liye workflow mein `merge_group` event bhi likhna padta hai (Chapter 13), warna check kabhi aata hi nahi. Yeh har plan aur har repo mein nahi milti, apne repo ki settings mein dekho.
- Rebase ke baad teeno branch ki parchi sahi jagah hai. GitHub ka apna `gh stack` extension bhi hai jo yeh dher banata aur khiskata hai.

**Review kaise karein:** pehle title aur "kyun" padho, phir tests, phir code. Checklist:

- [ ] Kaam sahi hai? Khaali, zero, bahut bada, do baar aaya to?
- [ ] Test us bug ko sach mein pakadta hai?
- [ ] Doosre user ka data to nahi dikh jayega? Secret, log?
- [ ] Database: migration purane code ke saath chalega? Query dheemi?
- [ ] Toota to pata kaise chalega, wapas kaise lenge?
- [ ] Agla insaan 6 mahine baad samjhega?

**Kaise bolein:** code par bolo, insaan par nahi. Kaaran do. Aur bataao ki kitna zaroori hai:

```text
zaroori: rakam minus aa sakti hai, yahan jaanch chahiye. Test bhi.
sawaal : timeout 30 second kyun? Kya 5 kaafi nahi?
nit    : naam `x` ki jagah `kul` padhna aasaan hoga. (mano ya na mano)
achha  : yeh test bahut saaf likha hai, main bhi aise likhunga.
```

Space aur quotes par behes mat karo, woh kaam formatter ko do. PR likhne wale: har comment ka jawab do, "kiya" ya "nahi, kyunki". Aur dhanyavaad bolo.

**Codespaces** = GitHub ka cloud computer, jisme repo pehle se khuli milti hai. `.devcontainer/devcontainer.json` mein likho kya-kya chahiye, phir naye saathi ko "mere computer par nahi chalta" nahi bolna padta. Personal account mein har mahine thoda muft milta hai, uske baad paisa, isliye kaam ke baad band karo.

### Galti mat karna
- 2000 line ka PR dekh kar "LGTM". Bolo: "ise todna padega". Yeh badtameezi nahi, zimmedari hai.
- Review ke beech force-push. Reviewer ko pata nahi chalta kya naya hai. Naye commits jodo, squash ant mein ho hi jayega.
- Apna PR sabse pehle khud na dekhna. GitHub par "Files changed" khol kar ek baar khud padho.
- AI se likha code bina samjhe PR mein. Naam tumhara hai, jawab tum doge.
- CODEOWNERS mein ek hi insaan sab jagah. Woh chhutti par gaya to team band. Team ka naam likho.

### Yaad rakho
Chhota PR, ek kaam, kyun likha hua. Review code ka, insaan ka nahi.

### Practice
Q10.1 Shell se batao ki tumhari branch mein `main` se kitni line badli. 300 se zyada ho to warning.
Q10.2 CODEOWNERS mein `/web/` wali line sabse neeche le jao. Kin files ka maalik badla?
Q10.3 In comments ko behtar likho: "Yeh bekaar hai", "Aisa kaun likhta hai?", "Galat".
Q10.4 Ek 900 line ka PR hai: naya table, API, page, aur purane code ka naam badalna. Kaise todoge?
Q10.5 Tumhara PR 3 din se bina review ke pada hai. Kya karoge? Team ke liye kya niyam sujhaoge?

## 11. GitHub ko surakshit rakho: darwaze aur taale

### Kahani
Dukaan ka shutter band karna sabko yaad rehta hai, jab tak ek raat koi nahi bhoolta. Isliye achhi dukaan mein shutter khud band hota hai aur alarm lagta hai. "Main par seedha push mat karna" bolna yaad dilana hai. Niyam GitHub mein lagana shutter hai.

### Matlab kya hai
- **Protected branch** / **ruleset** = branch par niyam jo GitHub khud lagata hai. Ruleset naya tareeka hai: kai ek saath lag sakte hain, sabse sakht wala jeetta hai, aur repo padh sakne wala har insaan dekh sakta hai ki kaunse niyam hain.
- **Required status check** = CI ka yeh kaam hara nahi to merge band.
- **Signed commit** = commit par digital dastakhat. Git mein naam koi bhi likh sakta hai, dastakhat nahi.
- **Dependabot** = robot jo purani packages dhoond kar khud PR kholta hai.
- **Secret scanning** = GitHub code mein chaabiyan dhoondta hai. **Push protection** = chaabi wala push darwaze par hi rok deta hai.
- **CodeQL** = code ko padh kar suraksha ke chhed dhoondne wala auzaar (**code scanning**).
- **2FA** = password ke baad doosri jaanch. **Passkey** ya chaabi wala tareeka SMS se mazboot.
- **Least privilege** = utni hi ijazat jitna kaam. Token mein bhi, insaan mein bhi.
- **Environment** = `production` jaisi jagah ka naam GitHub mein, apne secrets aur manzoori ke saath.

### Code
Pehle samjho ki "GitHub mana karta hai" kaise hota hai. Git server par **hook** hote hain. Hamare nakli GitHub par do niyam: main par seedha push nahi, aur raaz jaisi cheez nahi:

```bash file=pre-receive
#!/usr/bin/env bash
# git har push par ek line deta hai: purana naya ref
set -euo pipefail
zero=0000000000000000000000000000000000000000
while read -r purana naya ref; do
  if [ "$ref" = refs/heads/main ]; then
    echo "main par seedha push band hai. PR kholo."; exit 1
  fi
  [ "$naya" = "$zero" ] && continue            # branch mitana theek
  if git log -p "$naya" --not --all | grep -qE '^\+.*NAKLI_KEY_[0-9]{4}'
  then echo "push roka: secret jaisa kuch mila"; exit 1; fi
done
```

```sh fail
. ./nakli-github.sh
cp pre-receive github.git/hooks/ && chmod +x github.git/hooks/pre-receive
cd riya && echo "jaldi" > a.txt && git add . && git commit -qm "Jaldi"
git push 2>&1 | grep -E "remote|rejected" | sed 's/ *$//'
git switch -q -c theek-raasta && git push -q -u origin theek-raasta
echo "push hua: $(git ls-remote --heads origin | wc -l | tr -d ' ') branch"
echo "key=NAKLI_KEY_4821" > c.txt && git add . && git commit -qm "Config"
git push 2>&1 | grep "remote" | sed 's/ *$//'
```

Asli GitHub par yeh hook tum nahi likhte, **ruleset** banate ho. Settings → Rules → Rulesets, ya is file se:

```json file=main-ruleset.json
{
  "name": "main ki raksha",
  "target": "branch",
  "enforcement": "active",
  "conditions": {
    "ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}
  },
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "required_linear_history"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 1,
      "dismiss_stale_reviews_on_push": true,
      "require_code_owner_review": true,
      "require_last_push_approval": true,
      "required_review_thread_resolution": true,
      "allowed_merge_methods": ["squash"]
    }},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": true,
      "required_status_checks": [{"context": "jaanch"}]
    }}
  ]
}
```

```sh norun
gh api repos/OWNER/dukaan/rulesets --method POST --input main-ruleset.json
gh ruleset list
gh ruleset check main              # is branch par kya-kya lagega
```

Dastakhat. SSH chaabi se bhi ho jaata hai, GPG ki zaroorat nahi:

```sh
. ./nayi-repo.sh dastakhat
ssh-keygen -q -t ed25519 -N "" -f ../sign_key
git config gpg.format ssh
git config user.signingkey ../sign_key.pub
echo "riya@example.com $(cat ../sign_key.pub)" > ../bharosa
git config gpg.ssh.allowedSignersFile ../bharosa
echo a > a.txt && git add . && git commit -q -S -m "Dastakhat wala"
echo b > a.txt && git commit -q -a -m "Bina dastakhat" \
  --author "Sachin Tendulkar <sachin@example.com>"
git log --format="%G? | %an | %s"
```

Dependabot aur CodeQL:

```yaml file=.github/dependabot.yml
version: 2
updates:
  - package-ecosystem: pip
    directory: /
    schedule:
      interval: weekly
    cooldown:
      default-days: 7
    groups:
      chhoti-cheezein:
        update-types: [minor, patch]
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

```yaml file=.github/workflows/codeql.yml
name: codeql
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  schedule:
    - cron: "30 1 * * 1"
permissions:
  contents: read
jobs:
  jaanch:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    permissions:
      contents: read
      security-events: write
    steps:
      # v7.0.1
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      - uses: github/codeql-action/init@v4
        with:
          languages: python
          build-mode: none
      - uses: github/codeql-action/analyze@v4
```

```vsh
actionlint .github/workflows/codeql.yml && echo "codeql.yml: theek"
yamllint -d relaxed .github/dependabot.yml && echo "dependabot.yml: theek"
```

### Line by line
- `[remote rejected]` = server ne mana kiya, tumhare computer ne nahi. Local hook (`pre-commit`) ko `--no-verify` se koi bhi chhod sakta hai, server wale ko nahi. Isliye asli niyam hamesha server par.
- Secret wala push ruka, par commit tumhare computer par hai. Use `reset --soft` se kholo, secret nikaalo, dobara commit karo.
- Ruleset mein: `deletion` main mit nahi sakta, `non_fast_forward` force push band, `required_linear_history` merge commit band. `require_last_push_approval`: jisne aakhri push kiya, uski apni haan nahi ginegi.
- `context: "jaanch"` CI ke **job ka naam** hai. Naam badla to yahan bhi badlo, warna PR hamesha intezaar karega.
- `strict...: true` = PR ko main ke saath taaza hona chahiye. Bheed wali repo mein iski jagah merge queue.
- `G` = dastakhat sahi, `N` = nahi hai. Doosre commit mein likhne wala "Sachin" hai, kisi ne roka nahi! Isliye naam par bharosa nahi, dastakhat par. GitHub par sahi dastakhat ke saath **Verified** likha aata hai.
- CodeQL mein `checkout` ke aage lamba hash hai, `@v4` nahi. Hash zyada pakka hai, kyun, yeh Chapter 15 mein. CodeQL wali do line yahan chhoti rakhne ke liye tag se likhi hain.
- `cooldown` 7 din: naya version aate hi mat lo. Zahreela package aksar shuru ke dinon mein pakda jaata hai. GitHub ke docs ke hisaab se bina likhe bhi 3 din ka intezaar hota hai. Suraksha wale update par yeh rok nahi lagti.
- `groups` = 15 PR ki jagah ek.

**Kis plan mein kya?** GitHub ke docs (December 2026) ke hisaab se: public repo mein secret scanning aur code scanning muft hain. Private repo mein yeh alag se kharidne padte hain, aur Free plan ki private repo mein protected branches nahi milti. Plan badalte rehte hain, apne repo ki settings mein dekh lo.

**Tokens:**

| Kiske liye | Kya lo |
|---|---|
| Workflow apni hi repo mein | `GITHUB_TOKEN`, apne aap milta hai, kaam ke baad khatam |
| Tumhara script | **fine-grained** personal token: ek repo, kam ijazat, chhoti umar |
| Company ka robot | GitHub App |
| Cloud (AWS wagairah) | OIDC, koi rakhi hui chaabi nahi (Chapter 15) |

**Nayi repo ki 10 minute wali checklist:**

- [ ] Main par ruleset: PR, 1 review, CI, force push band
- [ ] Sirf squash merge, branch apne aap mite
- [ ] CODEOWNERS, aur us file ka bhi maalik
- [ ] Dependabot alerts + updates, secret scanning, push protection
- [ ] `production` environment, manzoori ke saath
- [ ] Actions ka default token sirf padhne wala
- [ ] Sabka 2FA. Admin 2-3 se zyada nahi. Gaye hue log hataye?

### Galti mat karna
- Niyam laga kar har admin ko bypass de dena. Bypass sirf emergency ke liye, aur uske baad baat ho.
- Dependabot ke PR 60 din tak padhe rehne dena. Tests achhe hain to chhote update auto-merge karo.
- Classic token "repo" ki poori ijazat ke saath, kabhi khatam na hone wala. Ek leak, sab repo gaye.
- CodeQL ne kuch nahi bola to "hum surakshit hain" maan lena. Woh aam galtiyan pakadta hai, "Riya Aman ka bill dekh sakti hai" jaisi soch wali galti aksar nahi.

### Yaad rakho
Niyam yaad mat dilao, laga do. Server par, sab ke liye, admin ke liye bhi.

### Practice
Q11.1 `pre-receive` mein ek niyam jodo: branch ka naam `feat/`, `fix/` ya `docs/` se shuru ho.
Q11.2 Ruleset mein kya badloge: (a) 2 log ki team, (b) paise wala code, 2 review chahiye, (c) open source jahan koi bhi PR bhejta hai.
Q11.3 Python script likho jo `main-ruleset.json` padh kar bataye ki force push band hai ya nahi, aur kitne review chahiye.
Q11.4 Ek saathi company chhod raha hai. GitHub par kya-kya karoge?
Q11.5 Dependabot ne `major` version ka PR khola aur CI hara hai. Merge kar doge? Pehle kya dekhoge?

## 12. Commit, version, release: dibbe par label

### Kahani
Dawai ke dibbe par likha hota hai: naam, batch number, kab bani, kya badla. Dukaandaar ko "nayi wali do" se kaam nahi chalta. Aur Dadi ke achaar par? "Shayad pichhle saal ka." Software ka dibba bhi grahak tak jaata hai. Uska label **version** hai, aur batch ki diary **changelog**.

### Matlab kya hai
- **Conventional Commits** = message ka tay dhaancha: `kism(jagah): kya kiya`. Machine bhi padh sakti hai.
- **SemVer** = `MAJOR.MINOR.PATCH`, jaise `2.4.1`.

| Kya badla | Commit | Version |
|---|---|---|
| Bug theek | `fix: ...` | PATCH: 2.4.1 → 2.4.2 |
| Naya feature, purana chalta rahe | `feat: ...` | MINOR: 2.4.1 → 2.5.0 |
| Purana tootega | `feat!: ...` ya neeche `BREAKING CHANGE:` | MAJOR: 2.4.1 → 3.0.0 |
| Andar ki safai | `docs`, `test`, `chore`, `ci`, `refactor` | kuch nahi |

- **Tag** = commit par pakka naam, `v2.4.1`. Branch khisakti hai, tag nahi khisakna chahiye.
- **Release** = GitHub par tag + notes + files (assets).
- **Changelog** = `CHANGELOG.md`: har version mein grahak ke liye kya badla.
- **Issue** = kaam ya bug ki parchi. **Label** = us par rang. **Milestone** = kaunse version tak. **Project** = parchiyon ka board (karna hai, chal raha, ho gaya).
- **ADR** (Architecture Decision Record) = ek panna: kya faisla liya, **kyun**, aur kya chhoda.

### Code
Achha commit message:

```text
fix(bill): GST ke baad paisa gol karo

Har item par gol karne se 3 item ke bill mein 1 paisa ka farak
aata tha. Ab sirf kul par gol hota hai.

Closes #57
```

Pehli line "kya", neeche "kyun". "Kya badla" to diff dikha hi deta hai. Ab robot bane jo commits padh kar agla version nikaale:

```python file=version.py
import re, subprocess, sys

DHAANCHA = re.compile(
    r"^(feat|fix|docs|test|chore|ci|refactor|perf|build|style|revert)"
    r"(\([\w./-]+\))?(!)?: .{3,72}$")
NAAM = {"feat": "Naya", "fix": "Theek kiya", "perf": "Tez kiya"}

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True,
                          check=True).stdout.strip()

def agla(tag, commits):
    a, b, c = map(int, tag.lstrip("v").split("."))
    toda = any("BREAKING CHANGE:" in body or re.match(r"\w+(\(.*?\))?!:", t)
               for t, body in commits)
    kism = {re.match(r"\w+", t)[0] for t, _ in commits}
    if toda:
        return f"v{a}.{b + 1}.0" if a == 0 else f"v{a + 1}.0.0"
    if "feat" in kism:
        return f"v{a}.{b + 1}.0"
    if kism & {"fix", "perf"}:
        return f"v{a}.{b}.{c + 1}"
    return None                       # release ki zaroorat nahi

def commits_baad(tag):
    raw = git("log", f"{tag}..HEAD", "--format=%s%x01%b%x02")
    return [tuple(x.strip("\n").split("\x01"))
            for x in raw.split("\x02") if x.strip()]

def notes(commits):
    out = []
    for kism, naam in NAAM.items():
        mile = [t.split(": ", 1)[1] for t, _ in commits
                if re.match(rf"{kism}\b", t)]
        if mile:
            out += [f"### {naam}", *(f"- {m}" for m in mile), ""]
    return "\n".join(out).strip()

if __name__ == "__main__":
    tag = git("describe", "--tags", "--abbrev=0", "--match", "v*")
    cs = commits_baad(tag)
    for t, _ in cs:
        if not DHAANCHA.match(t):
            sys.exit(f"message galat: {t!r}")
    print(f"## {agla(tag, cs)}\n\n{notes(cs)}")
```

```sh
. ./nayi-repo.sh dukaan
likho a.txt 1 "feat: pehla bill"
git tag -a v1.4.0 -m "Dukaan 1.4.0"
likho a.txt 2 "fix(bill): GST ke baad gol karo (#57)"
likho a.txt 3 "docs: README mein photo"
python3 ../version.py | head -1
likho a.txt 4 "feat(upi): QR code dikhao (#61)"
python3 ../version.py
git tag -a v1.5.0 -m "Dukaan 1.5.0"
likho a.txt 5 "feat(api)!: /bill ab /bills hai (#70)"
python3 ../version.py | head -1
git describe
```

Galat message ko commit hone se pehle roko:

```bash file=commit-msg
#!/usr/bin/env bash
if ! head -1 "$1" | grep -qE \
  '^(feat|fix|docs|test|chore|ci|refactor|perf|build)(\(.+\))?!?: .{3,}'
then echo "message aisa ho:  fix(bill): kya theek kiya"; exit 1; fi
```

```sh fail
. ./nayi-repo.sh hook
cp ../commit-msg .git/hooks/ && chmod +x .git/hooks/commit-msg
echo a > a && git add .
git commit -m "kaam kiya"
git commit -q -m "feat: menu jodo" && git log --oneline
```

GitHub par release. `gh` khud PR ke title se notes bana deta hai:

```yaml file=.github/release.yml
changelog:
  exclude:
    labels: [skip-changelog]
  categories:
    - title: Naya
      labels: [feature]
    - title: Theek kiya
      labels: [bug]
    - title: Baaki
      labels: ["*"]
```

```sh norun
git tag -a v1.5.0 -m "Dukaan 1.5.0" && git push origin v1.5.0
gh release create v1.5.0 --verify-tag --generate-notes --draft
gh release upload v1.5.0 dist/dukaan-1.5.0.tar.gz
gh release edit v1.5.0 --draft=false        # ab sabko dikhega
```

Issue ka form, taaki "nahi chal raha" ke saath kaam ki jaankari bhi aaye:

```yaml file=.github/ISSUE_TEMPLATE/bug.yml
name: Bug
description: Kuch galat ho raha hai
labels: [bug, triage]
body:
  - type: textarea
    id: kadam
    attributes:
      label: Kya kiya, kya hua, kya hona chahiye tha
    validations:
      required: true
  - type: input
    id: version
    attributes:
      label: Version
      placeholder: v1.5.0
```

Aur faisle ka panna:

```text file=docs/adr/0003-postgres.md
# 3. Orders ke liye PostgreSQL

Tareekh: 2026-01-05   Halat: maana gaya

**Haalat:**
Order aur payment ek saath pakke hone chahiye. Team ko SQL aata hai.

**Faisla:**
PostgreSQL. MongoDB par bhi socha.

**Nateeja:**
+ Transaction aur foreign key milte hain.
- Dhaancha badalne ko migration likhna padega.
Phir sochenge jab: ek server par na samaye.
```

### Line by line
- `fix` ke baad `docs` aaya to bhi PATCH bana, kyunki sabse bada badlaav jeetta hai. `feat` aate hi MINOR, aur `!` par MAJOR.
- `0.x` version mein sab kachcha maana jaata hai: SemVer kehta hai kuch bhi kabhi bhi badal sakta hai. Isliye wahan `!` par humne beech wala badhaya, yeh ek aam aadat hai.
- `-a` = **annotated** tag: kisne, kab, message. Release ke liye hamesha yahi. `git push` tag nahi bhejta, alag se bhejo.
- `git describe` = `v1.5.0-1-g...`: v1.5.0 ke baad 1 commit. Build ka naam rakhne mein kaam aata hai.
- Hook ne "kaam kiya" ko roka. Par local hook koi chhod sakta hai. Squash wali team mein asli jaanch **PR title** par lagao, CI mein.
- Release pehle `--draft` mein: files lagao, padho, phir kholo. GitHub mein **immutable releases** chalu ho to khulne ke baad tag aur files badal hi nahi sakte. Yeh achhi baat hai, chalu rakho.
- ADR mein sabse keemti: "MongoDB par bhi socha" aur "phir sochenge jab". Do saal baad koi poochega "yeh kyun kiya", jawab yahan milega.

Apna robot sirf samajhne ke liye tha. Asli mein **release-please** ya **semantic-release** lo. Woh khud changelog, tag aur release PR banate hain.

**Repo ke zaroori panne:**

| File | Kya likhein |
|---|---|
| `README.md` | yeh kya hai, 5 minute mein kaise chalayein, kahan poochhein |
| `CONTRIBUTING.md` | branch, commit, test, PR ke niyam |
| `LICENSE` | doosre use kar sakte hain ya nahi. Na ho to maan lo ki ijazat **nahi** hai |
| `CHANGELOG.md` | grahak ke liye badlaav |
| `SECURITY.md` | suraksha ka chhed mile to chupke se kise batayein |

Label kam rakho: `bug`, `feature`, `docs`, `good first issue`, aur `p1`/`p2`/`p3`. 60 label koi nahi lagata.

### Galti mat karna
- Nikal chuke tag ko khiskana (`git tag -f v1.5.0`). Do logon ke paas do alag "1.5.0". Galti hui to `1.5.1` nikaalo.
- "PATCH hai" bol kar API ka naam badal dena. Kisi ka app raat ko toot jayega. Purana kuch din saath chalao, warning do, phir MAJOR mein hatao.
- Changelog mein 200 commit ki list chipkana. Grahak ko chahiye: naya kya, kya badalna padega.
- README mein aisi install steps jo 6 mahine se kisi ne chalayi nahi. Naye saathi ko pehle din wahi chalane do, jo tootey woh usi din theek.

### Yaad rakho
fix chhota, feat beech ka, toda to bada. Tag kabhi mat khiskao. Kyun likho, kya to dikhta hai.

### Practice
Q12.1 Current `v2.3.4` hai. Agla version: (a) do `fix`, (b) `fix` + `feat`, (c) sirf `docs`, (d) `refactor!`.
Q12.2 Yeh message theek karo: "changes", "fixed bug", "added new api and removed old and docs".
Q12.3 `version.py` ka `agla()` pytest se jaancho, 0.x wali haalat ke saath.
Q12.4 README ka dhaancha likho jo naye saathi ko 5 minute mein app chala de.
Q12.5 `v1.5.0` nikalte hi pata chala bill galat hai. Tag, release aur grahak ke saath kya-kya karoge?

## Revision Test 2

R2.1 Commit, tree, blob, branch, HEAD: ek album ki kahani se paancho samjhao.
R2.2 Merge, rebase, squash: ek-ek line, aur golden rule.
R2.3 `reset`, `revert`, `restore` mein se kaun: (a) push ho chuka galat commit, (b) file ka bina commit wala badlaav, (c) aakhri nijee commit kholna.
R2.4 GitHub Flow ke 6 kadam likho.
R2.5 Do PR akele hare the, jodne par main laal. Kyun, aur ilaaj kya?
R2.6 Main branch ke ruleset mein 5 niyam aur har ek kya rokta hai.
R2.7 Secret push ho gaya. Kram se 4 kadam.
R2.8 Throwaway repo mein conflict banao aur suljhao, 10 command ke andar.

## Project 2: Team Repo Rihearsal

**Goal:** Apne computer par ek poori team ka mahaul banao: nakli GitHub (bare repo), do developer, server par niyam, review se merge, conflict, release aur hotfix. Bina internet ke, ek script mein. Phir wahi niyam asli GitHub repo par lagao.

**Kaise dikhega:**

```text
1. main par seedha push     -> roka gaya
2. riya ka PR joda          -> feat: UPI (#1)
3. aman ka PR, conflict     -> suljha kar joda (#2)
4. release v1.0.0
5. main aage badha, phir hotfix v1.0.1 sirf release branch par
6. jaanch: main seedhi line, dono version mein fix
```

**Niyam:**

- Sab kuch throwaway folder mein. Koi asli remote nahi, `git config --global` nahi.
- `main` par sirf ek raasta: `jodo.sh`, jo GitHub ke "Squash and merge" button ki nakal hai. Woh test chalaye, fail ho to na jode.
- Har commit ka message Conventional Commits mein.
- Hotfix pehle main par, phir `cherry-pick -x`.
- Script do baar chalao to dono baar same nateeja.

**Steps:**

1. `nakli-github.sh` ki tarah bare repo aur do clone.
2. `pre-receive` hook: main par push tabhi jab `MERGE_BUTTON=1` ho.
3. `jodo.sh <branch> <title>`: taaza main par squash, test, commit, push, branch mitao.
4. Dono developer ek hi file badlein. Doosra wala rebase kare aur conflict suljhaye.
5. Tag, release branch, hotfix.
6. Ant mein apne aap jaanch: `git log --merges` khaali hai, fix dono jagah hai.

**Extra challenge:** Ab asli GitHub par ek public repo banao: PR template, CODEOWNERS, ruleset, Dependabot, CodeQL, issue form. Ek dost ko jodo, usse ek PR karwao, review do, squash karo aur `v0.1.0` release nikaalo. Uska link apne resume mein daalo.
