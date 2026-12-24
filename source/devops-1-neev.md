## Is book ko kaise padhein

Yeh book batati hai ki code likhne ke **baad** kya hota hai: GitHub par team ke saath kaam, apne aap jaanch, apne aap deploy, containers, cache, Kubernetes aur live app par nazar. Pehle **Python book** padh lo. **FastAPI** ya **Node** book ek baar padhi ho to aur achha.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice.

**Hints:** har sawaal ke neeche hint hai. Pehle khud socho, phir hint, solution sabse aakhir mein.

**Terminal chahiye.** Is book mein zyada kaam terminal mein hoga. Mac aur Linux par terminal pehle se hai. Windows par **WSL** (Windows ke andar asli Linux) lagao, saari commands wahi chalao. Book ke examples Mac par chale hain. Jo command sirf Linux server par hoti hai, wahan likha hoga aur output nahi dikhega.

**Kya asli hai, kya nahi?** Saaf-saaf:

- Git, shell, Python aur network ke examples sach mein chale hain. Jo output dikhta hai woh asli hai.
- Asli GitHub account par kuch nahi chalaya. GitHub ki jagah hum apne computer par ek **bare repository** rakhte hain, jo git ke liye GitHub jaisa hi kaam karti hai. Website wali cheezein (review, rulesets) files aur `gh` commands se samjhayi hain, bina output ke.
- GitHub Actions ki files `actionlint` naam ke auzaar se jaanchi hain. GitHub par chalayi nahi hain.
- Docker yahan band tha. Dockerfile aur compose files dikhayi hain, unka output nahi.

**Install karo:**

```sh norun
git --version                 # nahi hai to git-scm.com se
python3 -m venv venv
source venv/bin/activate
pip install pyyaml yamllint pytest
```

`gh` (GitHub ka command) Part 2 mein, `actionlint` Part 3 mein, Docker Part 4 mein chahiye hoga. Tab hi lagana.

**Ek aadat:** commands ko copy mat karo, type karo. Ungliyan bhi seekhti hain.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Neev

## 1. DevOps kya hai: rasoi aur parosne wale ki dosti

### Kahani
Shaadi mein halwai khana banata hai aur doosri team parosti hai. Halwai bola "maine to pulao bana diya, thanda ho gaya to tumhari galti". Parosne wale bole "itna garam bhagona hum kaise uthayein?" Mehmaan bhookhe. Agle din dono ne saath plan banaya: chhote bhagone, pahiye wali trolley, aur ek ladka jo mehmaanon se poochhta rahe "khana theek hai?" Yahi **DevOps** hai.

### Matlab kya hai
- **Dev** (development) = code likhne wale. Unhe naya feature jaldi dena hai.
- **Ops** (operations) = server chalane wale. Unhe chahiye ki kuch toote nahi.
- **DevOps** = dono ka ek hi team ki tarah kaam karna, aur beech ka har haath wala kaam machine ko dena. Yeh pehle ek tareeka hai, naukri ka naam baad mein.
- **Production** (prod) = woh jagah jahan asli log app use karte hain.
- **Deploy** = naya code kisi jagah par chalana.
- **Pipeline** = code se production tak ka raasta, jahan har kadam apne aap hota hai.

```text
code -> push -> jaanch -> build -> staging -> production
 ^              (CI)     (ek dabba)  (rihearsal)    |
 |                                                  v
 +--------- seekho, theek karo <------------------ nazar
```

**Environment** = app ki ek alag copy, apne data aur settings ke saath:

| Environment | Kiske liye | Data |
|---|---|---|
| **local** | sirf tum | nakli |
| **dev / test** | team, robot ke tests | nakli |
| **staging** | aakhri rihearsal, prod jaisa | nakli par prod jaisa |
| **production** | asli grahak | asli |

Log kya-kya karte hain:

| Role | Roz ka kaam |
|---|---|
| **DevOps engineer** | pipeline, deploy, server, automation |
| **SRE** (Site Reliability Engineer) | app bharosemand rahe: naap, alarm, incident |
| **Platform engineer** | baaki teams ke liye taiyaar auzaar banana, taaki woh khud deploy kar sakein |

Chhoti company mein teeno ek hi insaan ho sakta hai. Backend developer se bhi aaj itna aana chahiye ki apna app khud live kar sake.

Team kaisi chal rahi hai, yeh **DORA metrics** se naapte hain (DORA ek research team hai). Aaj paanch number hain:

| Number | Sawaal |
|---|---|
| **Change lead time** | commit se production tak kitni der? |
| **Deployment frequency** | kitni baar deploy? |
| **Failed deployment recovery time** | deploy bigda to theek hone mein kitni der? |
| **Change fail rate** | kitne deploy ke baad turant haath lagana pada? |
| **Deployment rework rate** | kitne deploy plan mein nahi the, prod ki gadbad ki wajah se karne pade? |

### Code
Tumhari pehli pipeline, sirf 6 line ka shell script. Pehla toota to agla nahi chalega:

```python file=bill.py
def total(items):
    return sum(items)
```

```python file=test_bill.py
from bill import total

assert total([40, 20]) == 60
print("test pass")
```

```bash file=pipeline.sh
set -e                       # ek bhi kadam fail: yahin ruk jao
echo "1. test"
python3 test_bill.py
echo "2. build";  mkdir -p dabba prod;  cp bill.py dabba/
echo "3. deploy"; cp dabba/bill.py prod/
echo "live hai"
```

```sh
bash pipeline.sh
ls prod
```

Ab Aman ne jaldi mein galti kar di:

```sh fail
echo 'def total(items): return 0' > bill.py
bash pipeline.sh 2>&1 | grep -v File
cat prod/bill.py
```

Ab DORA ke number. Ek hafte ke deploy ki list se:

```python
from statistics import median

# (commit se live: ghante, bigda?, theek hone mein minute, plan tha?)
deploys = [
    (3, False, 0, True), (5, False, 0, True), (30, True, 40, True),
    (1, False, 0, False),                    # upar wale ko theek kiya
    (4, False, 0, True), (6, False, 0, True), (2, True, 10, True),
    (1, False, 0, False),
]
n = len(deploys)
bigde = [d for d in deploys if d[1]]
print("deployment frequency  :", n, "is hafte")
print("change lead time      :", median(d[0] for d in deploys), "ghante")
print("change fail rate      :", f"{len(bigde) / n:.0%}")
print("recovery time         :", median(d[2] for d in bigde), "minute")
print("rework rate           :", f"{sum(not d[3] for d in deploys) / n:.0%}")
```

### Line by line
- `set -e` ka matlab: koi command fail ho to script wahin ruk jaye. Doosri baar test toota, isliye "2. build" tak pahunche hi nahi.
- `prod/bill.py` mein abhi bhi **purana sahi** code hai. Pipeline ka asli kaam yahi hai: galat code ko darwaze par rokna.
- Build ek baar bana kar `dabba` mein rakha, wahi `prod` mein gaya. Prod par dobara build nahi. Yeh baat Chapter 16 mein bahut kaam aayegi.
- Lead time ka **median** liya, average nahi. Ek 30 ghante wala deploy average ko bigaad deta.
- Is team ke 8 mein se 2 deploy bigde, yaani 25%. Agla sawaal "kiski galti" nahi, "kaunsi jaanch ise pakad leti" hona chahiye.

**Chhota deploy kyun behtar?** 1 badlaav bigda to pata hai kya bigda. 60 badlaav ek saath bigde to dhoondte raho. Isliye achhi teams kam nahi, **zyada baar, chhota-chhota** deploy karti hain.

### Galti mat karna
- DORA number ko inaam ya saza mat banao. "Zyada deploy = bonus" kaha to log khaali deploy karenge. Yeh number apni hi team ke pichhle mahine se milao, doosri team se nahi.
- "DevOps team" bana kar saara deploy unhi par daal dena wahi purani deewar hai, naye naam se. Jo code likhe, woh use live chalta hua bhi dekhe.
- Pipeline se bachkar "bas ek baar" seedha server par file badalna. Agla deploy us badlaav ko mita dega, aur kisi ko yaad nahi hoga ki kya badla tha.

### Yaad rakho
Chhota badlaav, apne aap jaanch, jaldi live, turant nazar. Phir se.

### Practice
Q1.1 `pipeline.sh` mein test ke baad ek naya kadam jodo: agar `bill.py` mein `print(` likha mile to pipeline ruk jaye.
Q1.2 Batao kaunsa environment: (a) client ko demo dena, (b) tumhara laptop, (c) asli paise katne wali jagah, (d) har push par robot ka test.
Q1.3 Ek team mahine mein 1 baar deploy karti hai, 40 badlaav ek saath, aur aadhe deploy bigadte hain. Pehle kya badloge? Do kadam likho.
Q1.4 Upar ki list mein ek deploy jodo jisme commit se live 90 ghante lage. Median aur average dono par kya asar hua?
Q1.5 DevOps engineer, SRE aur platform engineer: inme se kaun yeh kaam karega: "har team ek button se naya database bana sake"?

## 2. Linux: server ka ghar

### Kahani
Aman naye hostel mein aaya. Har kamre par naam hai, har almaari par taala, aur warden ke register mein likha hai kaun kab aaya. Kisi kamre mein sirf uska maalik ja sakta hai, kisi mein poora floor, reading room mein sab. Linux server bilkul aisa hostel hai. Duniya ke zyada tar server Linux par chalte hain, isliye uska naksha yaad hona chahiye.

### Matlab kya hai
Linux mein sab kuch `/` (root folder) ke andar hai:

| Jagah | Kya rehta hai |
|---|---|
| `/etc` | settings ki files |
| `/var/log` | **logs**: kya hua, kab hua |
| `/home/riya` | Riya ka ghar |
| `/usr/bin` | programs |
| `/opt`, `/srv` | tumhare apne apps aksar yahan |
| `/tmp` | kachra dabba, kabhi bhi saaf |

- **User** = har insaan aur har program ka ek khaata. **root** = maalik, jise koi nahi rokta. `sudo` = ek command root ban kar.
- **Permission** = har file par teen jaanch: maalik (**u**), uska **group** (**g**), baaki sab (**o**). Har ek ke liye `r` padhna (4), `w` likhna (2), `x` chalana (1).
- **Process** = chalta hua program. Uska number **PID** hai.
- **Signal** = process ko bheja sandesh. `SIGTERM` (15) = "samet kar band ho jao". `SIGKILL` (9) = turant band, samajhne ka mauka nahi. `SIGHUP` (1) = kai servers mein "settings dobara padho".
- **systemd** = Linux ka warden: app ko shuru karta hai, gir jaye to uthata hai, computer khulte hi chala deta hai.
- **cron** = "roz raat 2 baje yeh chala do" wali ghadi.
- **SSH** = doosre computer ke terminal mein taale wala raasta.

### Code
Files aur permissions. `awk` yahan sirf pehla aur aakhri column dikha raha hai:

```sh
mkdir -p app/logs
echo 'echo "dukaan khuli"' > app/chalao.sh
echo 'DB_PASSWORD=nakli' > app/.env
chmod 750 app/chalao.sh
chmod 600 app/.env
ls -lA app | awk 'NR>1 {print substr($1,1,10), $NF}'
./app/chalao.sh
du -sk app | awk '{print ($1 < 100 ? "chhota folder" : "bada folder")}'
```

`chmod` hatao to kya hota hai:

```sh fail
echo 'echo "dukaan khuli"' > chalao.sh
./chalao.sh; echo "exit code: $?"
chmod u+x chalao.sh
./chalao.sh
```

Process aur signal. Yeh chhota server `SIGTERM` sunta hai:

```python file=dukaan.py
import signal, sys, time

def band(signum, frame):
    print("SIGTERM mila: order poore, batti band", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, band)
print("dukaan khuli", flush=True)
while True:
    time.sleep(0.05)
```

```sh
python3 dukaan.py > log.txt &
sleep 1
ps -o stat= -p $! | cut -c1
kill -TERM $!
wait $! && echo "exit code 0: aaram se band"
cat log.txt
```

```sh fail
python3 dukaan.py > log.txt &
sleep 1
kill -KILL $!
wait $! 2>/dev/null; echo "exit code $?"
cat log.txt
```

SSH chaabi banana. Yeh do file deta hai: ek chhupane wali, ek baantne wali:

```sh
ssh-keygen -q -t ed25519 -N "" -C "riya@laptop" -f dukaan_key
ls -l dukaan_key* | awk '{print substr($1,1,10), $NF}'
awk '{print $1, $3}' dukaan_key.pub
```

Ab woh jo sirf Linux server par hota hai. **Yahan nahi chalaya, isliye output nahi:**

```ini file=dukaan.service
[Unit]
Description=Dukaan API
After=network-online.target
Wants=network-online.target

[Service]
User=dukaan
WorkingDirectory=/srv/dukaan
EnvironmentFile=/etc/dukaan/env
ExecStart=/srv/dukaan/venv/bin/uvicorn main:app --port 8000
Restart=on-failure
RestartSec=3
TimeoutStopSec=30
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
```

```sh norun
sudo useradd --system --home /srv/dukaan dukaan   # app ka apna user
sudo cp dukaan.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now dukaan       # abhi chalao, aur har boot par
systemctl status dukaan
journalctl -u dukaan --since "10 min ago" -f      # log, live
df -h ; df -i ; free -h                  # disk, inode, memory
sudo ss -ltnp                            # kaunsa port kiske paas
ssh -i dukaan_key riya@203.0.113.7       # server mein ghuso
```

Cron ki ek line mein paanch khaane hote hain:

```text
# minute ghanta tareekh mahina hafte-ka-din  command
  0      2      *       *      *             /srv/dukaan/backup.sh
  */15   *      *       *      *             /srv/dukaan/jaanch.sh
  30     9      *       *      1-5           /srv/dukaan/report.sh
```

### Line by line
- `750` = maalik 7 (4+2+1, sab), group 5 (4+1, padho aur chalao), baaki 0. `600` = sirf maalik padhe-likhe. Secret wali file par hamesha `600`.
- `Permission denied` aur exit code `126`: file hai, par chalane ki ijazat nahi. `127` ka matlab hota hai command mili hi nahi.
- `&` ne program ko peeche chalaya. `$!` = us aakhri peeche wale ka PID. `S` = so raha hai (kaam ka intezaar).
- `SIGTERM` par dukaan ne khud batti band ki. `SIGKILL` par log mein sirf "dukaan khuli" hai: safai ka mauka hi nahi mila. Exit code `137` = 128 + 9. Yeh number Docker mein baar-baar milega (Chapter 22).
- `dukaan_key` ki permission `ssh-keygen` ne khud `600` rakhi. Zyada khuli hogi to `ssh` use maanega hi nahi. Server par sirf `.pub` wali jaati hai, `~/.ssh/authorized_keys` mein.
- Service file: `User=dukaan` se app root nahi. `Restart=on-failure` se gire to 3 second baad khada. `EnvironmentFile` se secret code se bahar.
- `journalctl` systemd ke saare logs ek jagah dikhata hai. App ko bas screen par print karna hai.

**Disk bhar gayi** yeh server ki sabse aam bimari hai. Kram: `df -h` (kaunsi disk), `du -xh / | sort -h | tail` (kaunsa folder), aksar purane logs ya Docker images. `df -h` mein jagah dikhe par error aaye to `df -i`: chhoti-chhoti files ne **inode** khatam kar diye.

**Env** = process ke saath chalne wali settings. `export NAAM=riya` us terminal aur uske bachchon ke liye hai. Cron ka env bahut chhota hota hai: jo command terminal mein chalti hai woh cron mein `command not found` de sakti hai. Isliye cron mein poora path likho.

### Galti mat karna
- "Permission denied" aaya to `chmod 777` mat karo. Isse server ka har program file badal sakta hai. Pehle dekho maalik kaun hai: `ls -l`, phir `chown` ya sahi group.
- `kill -9` pehla ilaaj nahi, aakhri hai. Pehle `kill`, 10 second ruko.
- Roz `root` se login mat karo. Apna user, zaroorat par `sudo`. SSH mein password band karo, sirf chaabi rakho.
- `rm -rf "$FOLDER/"` mein `FOLDER` khaali hua to? Agle chapter mein bachna seekhenge.
- Do cron ek saath chal pade (pichhla abhi khatam nahi hua)? Linux par `flock` se taala lagao.

### Yaad rakho
Kaun chala raha hai, kis ijazat se, log kahan hai. Server ki 80% uljhan inhi teen sawaalon se khulti hai.

### Practice
Q2.1 `640`, `755`, `400` ko `rwx` mein likho. Private SSH chaabi par kaunsa theek hai?
Q2.2 `dukaan.py` ko aisa banao ki `SIGHUP` aane par "settings dobara padhi" chhape aur program chalta rahe.
Q2.3 Cron line likho: (a) har ravivar subah 4:30, (b) har 5 minute, (c) mahine ki pehli tareekh raat 12.
Q2.4 App `systemd` se chalta hai par "command not found" deta hai, jabki terminal mein theek chalta hai. Kyun?
Q2.5 Server par site band hai. Pehli 6 commands kaunsi chalaoge, aur kis kram mein?

## 3. Shell script: kaam ki parchi

### Kahani
Dadi har subah wahi 8 kaam karti hain. Ek din parchi likh di: "doodh lao, phir chai, phir..." Ab parchi koi bhi padh kar kaam kar sakta hai. Par ek din doodh nahi mila, aur Chhotu ne parchi maan kar khaali bartan gas par rakh diya. Achhi parchi mein likha hota hai: "doodh na mile to **ruk jao**". Shell script wahi parchi hai.

### Matlab kya hai
- **Shell** = terminal mein tumhari command samajhne wala program. **bash** sabse aam.
- **Script** = commands ki file. Pehli line `#!/usr/bin/env bash` (**shebang**) batati hai kaun chalayega.
- **Variable** = `naam="Riya"`, `=` ke dono taraf jagah nahi. Use: `"$naam"`, quotes ke saath.
- **Exit code** = har command ka report card. `0` = sab theek, baaki sab = gadbad. `$?` mein milta hai.
- **Pipe** `|` = ek ka output, doosre ka input.
- **Redirect**: `>` file mein likho, `>>` jodo, `2>` sirf error, `2>&1` error ko bhi usi raaste.
- **Idempotent** = do baar chalao to bhi nateeja wahi jo ek baar mein. Deploy script mein sabse zaroori gun.

`set -euo pipefail`, har script ki doosri line:

| Tukda | Kya karta hai |
|---|---|
| `-e` | command fail hui to ruk jao |
| `-u` | jo variable bana hi nahi, uske naam par error |
| `-o pipefail` | pipe mein beech wala fail hua to poora pipe fail |

### Code
Pehle dekho ki bina `pipefail` ke galti kaise chhup jaati hai:

```sh fail
cat nahi-hai.txt | wc -l | tr -d ' '; echo "exit code: $?"
set -o pipefail
cat nahi-hai.txt | wc -l | tr -d ' '; echo "exit code: $?"
```

Ab `-u`. `FOLDR` mein spelling galat hai:

```bash file=khatra.sh
FOLDER="purane-log"
echo "mitaunga: /srv/$FOLDR/"
```

```sh fail
bash khatra.sh
bash -u khatra.sh
```

Log padhna, server par roz ka kaam:

```text file=access.log
10.0.0.4 GET /menu 200 31
10.0.0.9 GET /menu 200 28
10.0.0.4 POST /order 500 912
10.0.0.7 GET /menu 304 4
10.0.0.9 POST /order 500 875
10.0.0.4 POST /order 201 120
10.0.0.2 GET /admin 404 3
```

```sh
grep -c ' 500 ' access.log
grep -E ' (4|5)[0-9]{2} ' access.log | awk '{print $3, $4}'
awk '{print $4}' access.log | sort | uniq -c | sort -rn
awk '$5 > 500 {n++; s += $5} END {print n, "dheemi,", s/n, "ms"}' access.log
sed 's/^10\.0\.0\.[0-9]*/IP/' access.log | head -2
```

Ek asli script. Yeh app ka folder taiyaar karta hai, aur kitni bhi baar chalao, nuksaan nahi:

```bash file=taiyaari.sh
#!/usr/bin/env bash
set -euo pipefail

APP="${1:?folder ka naam do: taiyaari.sh <folder>}"
PURANE_RAKHO="${PURANE_RAKHO:-2}"

log() { echo "[taiyaari] $*"; }

KAAM="$(mktemp -d)"
trap 'rm -rf "$KAAM"' EXIT          # kaise bhi khatam ho, safai

mkdir -p "$APP"/{releases,logs}     # pehle se ho to bhi theek

line="LOG_LEVEL=info"
touch "$APP/env"
if ! grep -qxF "$line" "$APP/env"; then
  echo "$line" >> "$APP/env"
  log "env mein line jodi"
fi

for r in "$APP"/releases/*/; do
  [ -d "$r" ] || continue
  log "mila: $(basename "$r")"
done

# sabse naye N chhod kar baaki release hatao
ls -1 "$APP/releases" | sort -r | tail -n +"$((PURANE_RAKHO + 1))" |
while read -r r; do
  rm -rf "${APP:?}/releases/${r:?}"
  log "hataya: $r"
done
log "taiyaar"
```

```sh
mkdir -p dukaan/releases/{v1,v2,v3}
bash taiyaari.sh dukaan
bash taiyaari.sh dukaan
cat dukaan/env
ls dukaan/releases
```

```sh fail
bash taiyaari.sh; echo "exit code: $?"
```

### Line by line
- `cat` fail hua, par bina `pipefail` ke exit code `0` aaya, kyunki aakhri `tr` theek chala. CI isse "pass" samajhta. `pipefail` ke baad `1` aaya.
- `khatra.sh` ne bina `-u` ke `/srv//` chhapa. Wahan `rm -rf` hota to? `-u` ne wahin rok diya.
- `sort | uniq -c | sort -rn` = "kaunsi cheez kitni baar". Yeh jodi yaad kar lo, roz kaam aati hai.
- `awk '{print $4}'` chautha column. `$5 > 500 {...}` = sirf un lines par kaam.
- `${1:?message}` = pehla argument nahi mila to message ke saath ruk jao. `${X:-2}` = X nahi hai to 2.
- `trap ... EXIT` = script kaise bhi khatam ho, yeh chalega. Kachchi files wahin saaf.
- `grep -qxF` = chupchap, poori line, waisi ki waisi. Isliye doosri baar line nahi judi. Yahi **idempotent** hai.
- Pehli baar `v1` hata, doosri baar hatane ko kuch tha hi nahi. Nateeja same.
- `${APP:?}` `rm -rf` ke andar bhi likha: variable khaali hua to script rukegi, server nahi mitega.

**shellcheck** ek muft auzaar hai jo script padh kar galtiyan batata hai: bina quotes wala variable, galat `if`, bekaar `cat`. Yeh Python nahi hai, alag se lagta hai. Is computer par nahi tha, isliye output nahi:

```sh norun
brew install shellcheck        # Linux: apt install shellcheck
shellcheck taiyaari.sh
```

Lagaoge to `ls` ko loop mein padhne par tokega, kyunki naam mein ajeeb akshar ho sakte hain. Yahan naam humne khud rakhe hain (`v1`, `v2`).

**Kab shell, kab Python?** 50 line tak, zyada tar commands jodni hain: shell. Data badalna, JSON, retry, test chahiye: Python.

### Galti mat karna
- `$naam` bina quotes ke. Naam mein space hua to do tukde. Hamesha `"$naam"`.
- `set -e` ke bharose sab mat chhodo. `if`, `||`, `&&` ke andar woh kaam nahi karta. Zaroori jagah khud jaancho.
- Secret ko command mein likhna: `mysql -pSecret`. Woh `ps` mein aur history mein sabko dikhta hai. File ya env se do.
- `curl ... | bash` internet ki script bina padhe chalana. Pehle file mein lo, padho, phir chalao.

### Yaad rakho
`set -euo pipefail`, quotes, aur do baar chalne par bhi nuksaan nahi.

### Practice
Q3.1 `access.log` se har IP ki requests ki ginti nikaalo, sabse zyada wala upar.
Q3.2 Script `backup.sh` likho: folder ka naam le, use `tar.gz` banaye, folder na mile to exit code 2 de.
Q3.3 `koshish 3 command...` function banao jo command ko 3 baar tak aazmaye, beech mein thoda ruk kar.
Q3.4 In mein se kaun idempotent hai: `mkdir x`, `mkdir -p x`, `echo a >> f`, `cp a b`, `rm -f x`? Jo nahi hai use theek karo.
Q3.5 `for f in $(ls *.txt)` mein kya khatra hai? Sahi loop likho aur space wale naam par dikhao.

## 4. Network aur internet: chitthi ka poora safar

### Kahani
Chitthi bhejne ke liye tum "Dadi, Jaipur" likhte ho, par daakiye ko chahiye ghar ka number. Pehle register mein dekha: Dadi = makaan 203. Phir makaan mein kis kamre mein dena hai? Aur chitthi lifafe mein band honi chahiye, taaki raaste mein koi na padhe. Browser bhi yahi karta hai: naam, number, kamra, lifafa.

### Matlab kya hai
- **IP address** = computer ka makaan number. `203.0.113.7`. Ghar ke andar wale (`10.x`, `192.168.x`, `172.16-31.x`) **private** hote hain, internet se seedha nahi milte.
- **CIDR** `10.0.1.0/24` = pate ka ek mohalla. `/24` = 256 pate.
- **Port** = kamra number. Web `443`, SSH `22`, PostgreSQL `5432`, Redis `6379`.
- **DNS** = naam se IP batane wala register. `A` record = IPv4, `AAAA` = IPv6, `CNAME` = "asli naam yeh hai", `MX` = email. Jawab **TTL** second tak yaad rakha jata hai.
- **TCP** = pakka raasta: pehle haath milao, har tukda pahuncha ya nahi poochho. **UDP** = bhej do, poochho mat (video call, DNS).
- **HTTP** = maangne aur dene ki bhasha: `GET /menu` aur jawab `200`.
- **TLS** = band lifafa. HTTP + TLS = **HTTPS**. **Certificate** saabit karta hai ki saamne wala sach mein `dukaan.example` hai.
- **Firewall** = kaunse kamre mein kaun aa sakta hai. Cloud mein ise **security group** kehte hain.
- **NAT** = poore ghar ka ek hi bahar wala pata. Andar wale bahar ja sakte hain, bahar wala seedha andar nahi.
- **Load balancer** = darwaze par khada banda jo grahakon ko kai counter mein baantta hai, aur band counter par nahi bhejta.

```text
browser -> DNS: dukaan.example kahan hai?  -> 203.0.113.7
browser -> TCP 443 -> TLS (certificate) -> HTTP GET /menu
        -> load balancer -> app 1 / app 2 / app 3 -> database
```

### Code
CIDR ka hisaab. Cloud mein network banate waqt yahi chahiye:

```python
import ipaddress as ip

ghar = ip.ip_network("10.0.0.0/16")
print(ghar.num_addresses, "pate")
a, b, *baaki = ghar.subnets(new_prefix=24)
print(a, b, "aur", len(baaki), "baaki")
print(ip.ip_address("10.0.1.9") in b)
for x in ["10.0.1.9", "172.20.0.3", "8.8.8.8", "127.0.0.1"]:
    print(f"{x:<11} private: {ip.ip_address(x).is_private}")
```

HTTP ke andar kya jaata hai? TCP par haath se likh kar dekho:

```python
import socket, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class Dukaan(BaseHTTPRequestHandler):
    def do_GET(self):
        ok = self.path == "/menu"
        body = b"dosa 80\n" if ok else b"nahi mila\n"
        self.send_response(200 if ok else 404)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

server = HTTPServer(("127.0.0.1", 0), Dukaan)     # 0 = koi khaali port
threading.Thread(target=server.serve_forever, daemon=True).start()

s = socket.create_connection(("127.0.0.1", server.server_port), 2)
s.sendall(b"GET /menu HTTP/1.1\r\nHost: dukaan.example\r\n\r\n")
s.shutdown(socket.SHUT_WR)
jawab = b"".join(iter(lambda: s.recv(1024), b"")).decode()
for line in jawab.splitlines():
    if not line.startswith(("Date", "Server")):
        print(repr(line))
```

Debugging `curl` se. `127.0.0.1` = yahi computer:

```sh
mkdir -p site && echo "dosa 80" > site/menu
python3 -m http.server 18473 --bind 127.0.0.1 -d site >/dev/null 2>&1 &
sleep 1
curl -s http://127.0.0.1:18473/menu
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18473/chai
curl -s http://127.0.0.1:18474/ || echo "curl exit $?"
curl -s http://dukaan.invalid/ || echo "curl exit $?"
kill $!
```

Load balancer andar se. Ek counter band hai:

```python
from itertools import cycle

counters = {"app1": True, "app2": False, "app3": True}   # zinda?
gol = cycle(counters)

def agla():
    for _ in counters:
        c = next(gol)
        if counters[c]:               # health check
            return c
    raise RuntimeError("503: koi counter khula nahi")

print([agla() for _ in range(5)])
counters["app2"] = True               # wapas aa gaya
print([agla() for _ in range(5)])
```

Certificate dekhna. Yahan hum khud ka bana rahe hain, sirf seekhne ke liye:

```sh
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 \
  -nodes -keyout key.pem -out cert.pem -days 30 \
  -subj "/CN=dukaan.example" \
  -addext "subjectAltName=DNS:dukaan.example" 2>/dev/null
openssl x509 -in cert.pem -noout -subject -ext subjectAltName
openssl x509 -in cert.pem -noout -checkend 2592001 || echo "30 din mein khatam"
```

Internet wale auzaar. Inka jawab roz badalta hai, isliye output nahi:

```sh norun
dig +short example.com                    # naam se IP
dig example.com A +noall +answer          # TTL ke saath
dig @1.1.1.1 example.com                  # doosre DNS server se poochho
curl -sv https://example.com 2>&1 | grep -E 'TLS|subject|expire|HTTP/'
curl -s -o /dev/null https://example.com \
  -w 'dns %{time_namelookup} tcp %{time_connect}
tls %{time_appconnect} pehla-byte %{time_starttransfer}\n'
nc -vz db.andar 5432                      # port khula hai?
traceroute example.com                    # raaste ke padaav
```

### Line by line
- `/16` mein 65536 pate, unhe `/24` ke 256 mohallon mein baanta. AWS jaisa cloud har mohalle ke kuch pate apne paas rakhta hai.
- `127.0.0.1` bhi private ginta hai. Yeh **localhost** hai: sirf isi computer ke andar.
- HTTP sach mein sirf text hai: pehli line status, phir headers, khaali line, phir body. `\r\n` har line ka ant hai.
- `curl exit 7` = makaan mila, kamra band (**connection refused**): app nahi chal raha ya galat port. `6` = register mein naam hi nahi (**DNS**). `28` hota hai **timeout**: aksar firewall chupchap rok raha hai.
- Load balancer ne `app2` ko chhod diya, wapas aate hi use kaam mila. Asli load balancer yeh `/health` pooch kar karta hai.
- `subjectAltName` mein jo naam hai, certificate sirf usi naam ke liye hai. Browser yahi milata hai. Khud banaya certificate browser nahi maanta, asli wala Chapter 23 mein.
- `-w` wali curl line batati hai der **kahan** hui: DNS, TCP, TLS ya app mein. Dheemi site par sabse pehle yahi chalao.

**Site nahi khul rahi? Isi kram mein poochho:**

| Sawaal | Command | Galat ho to |
|---|---|---|
| Naam se IP milta hai? | `dig +short` | DNS record |
| Port khula hai? | `nc -vz` | firewall, app band |
| TLS theek hai? | `curl -v` | certificate khatam, galat naam |
| HTTP kya bola? | `curl -i` | 502/503: load balancer ko app nahi mila |
| App ka log? | `journalctl` | app ki galti |

### Galti mat karna
- App ko `127.0.0.1` par chala kar bahar se kholne ki koshish. `127.0.0.1` sirf andar. `0.0.0.0` = har raaste se aao. Container mein yeh sabse aam galti hai.
- Database ka port (`5432`, `6379`) duniya ke liye kholna. Sirf app ke network ko do.
- DNS badla aur turant "kaam nahi kar raha" bolna. Purana jawab TTL tak yaad rahega. Shift se ek din pehle TTL chhota karo.
- Certificate ki aakhri tareekh kisi ke dimaag mein rakhna. Renew apne aap ho, aur 14 din bachne par alarm baje.

### Yaad rakho
Naam, number, kamra, lifafa, jawab. Isi kram mein jaancho.

### Practice
Q4.1 `192.168.4.0/26` mein kitne pate hain? `192.168.4.70` isme hai? Python se jaancho.
Q4.2 "Connection refused" aur "timeout" mein farak batao, aur dono mein pehle kya dekhoge.
Q4.3 Load balancer ko **least connections** banao: jis counter par sabse kam log hain wahan bhejo.
Q4.4 UDP par ek message bhejo aur lo (Python `socket`). TCP se kya alag laga?
Q4.5 Script likho jo `cert.pem` ke khatam hone mein 14 din se kam bache hon to exit code 1 de.

## 5. YAML, JSON, config aur secrets

### Kahani
Dadi ka achaar ka nuskha poore mohalle ke paas hai, sab padh sakte hain. Par achaar ke kamre ki chaabi nuskhe ke saath nahi chipkati. Aur Chhotu ne parchi mein "NO" likha tha, matlab Norway wali Nani, par padhne wale ne samjha "nahi". Settings likhne mein yahi do cheezein bigadti hain: chaabi galat jagah, aur parchi ka galat matlab.

### Matlab kya hai
- **JSON** = machine ke liye saaf format. Quotes zaroori, comment nahi.
- **YAML** = insaan ke liye aasaan. Jagah (indent) se dhaancha banta hai. GitHub Actions, Compose, Kubernetes sab YAML.
- **Config** = jo cheez environment badalne par badle: database ka pata, log level.
- **Secret** = woh config jo kisi ko nahi dikhni chahiye: password, token.
- **12-factor app** = web app achhe se chalane ke 12 purane par kaam ke niyam (12factor.net).
- **Secret manager** = secrets ki tijori: kaun khol sakta hai, kab khola, sab likha. Jaise AWS Secrets Manager, Google Secret Manager, Azure Key Vault, HashiCorp Vault.
- **Rotation** = chaabi samay-samay par badalna, bina dukaan band kiye.

12 mein se jo roz kaam aate hain:

| Niyam | Seedhi baat |
|---|---|
| Codebase | ek app, ek repo, kai deploy |
| Dependencies | sab packages likhe hue, lock file ke saath |
| Config | environment mein, code mein nahi |
| Backing services | database, Redis bahar ki cheez, sirf pata badlo |
| Build, release, run | teeno alag kadam |
| Processes | app apne andar kuch yaad na rakhe (**stateless**) |
| Disposability | jaldi shuru, aaram se band (`SIGTERM`) |
| Dev/prod parity | dono jagah jitna ho sake same |
| Logs | screen par likho, sambhalna doosre ka kaam |

### Code
YAML ke jaal, sach mein chala kar:

```yaml file=jaal.yml
desh: NO
chalu: on
python: 3.10
pin: 0302
samay: 12:30
khaali:
dohra: pehla
dohra: doosra
```

```python
import json, yaml

d = yaml.safe_load(open("jaal.yml"))
for k, v in d.items():
    print(f"{str(k):<8} {v!r}")

print(yaml.safe_load('desh: "NO"\npython: "3.10"\npin: "0302"'))
```

Lambi baat likhne ke do tareeke, aur ek hi cheez do baar na likhna:

```python
import json, yaml

text = """
script: |
  echo ek
  echo do
baat: >
  yeh ek
  hi line hai
base: &base
  retries: 3
  timeout: 10
prod:
  <<: *base
  timeout: 30
"""
print(json.dumps(yaml.safe_load(text), indent=1))
```

Jaanch machine se karwao:

```vsh
yamllint -d relaxed -f parsable jaal.yml | cut -d' ' -f1-8 || true
echo '{"naam": "dukaan", "port": 8000,}' > galat.json
python -m json.tool galat.json || echo "exit $?"
```

App ki settings environment se, aur galat ho to shuru mein hi ruk jao:

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Config:
    db_url: str = field(repr=False)       # print mein nahi dikhega
    log_level: str = "info"
    port: int = 8000

def padho(env) -> Config:
    galti = []
    if not env.get("DB_URL"):
        galti.append("DB_URL chahiye")
    port = env.get("PORT", "8000")
    if not port.isdigit():
        galti.append(f"PORT number nahi: {port!r}")
    if galti:
        raise SystemExit("config galat: " + "; ".join(galti))
    return Config(env["DB_URL"], env.get("LOG_LEVEL", "info"), int(port))

print(padho({"DB_URL": "postgresql://riya:raaz@db/d", "PORT": "9000"}))
try:
    padho({"PORT": "nau"})
except SystemExit as e:
    print(e)
```

Rotation bina rukawat ke. Tarkeeb: kuch der **do** chaabiyan chalti hain:

```python
import hashlib, hmac

def sign(msg, key):
    return hmac.new(key.encode(), msg.encode(), hashlib.sha256).hexdigest()

def sahi_hai(msg, sig, keys):
    return any(hmac.compare_digest(sign(msg, k), sig) for k in keys)

purana = sign("order-7", "chaabi-2025")
for kadam, keys in [
    ("1. sirf purani", ["chaabi-2025"]),
    ("2. dono chalti", ["chaabi-2026", "chaabi-2025"]),
    ("3. purani hati", ["chaabi-2026"]),
]:
    naya = sign("order-8", keys[0])          # pehli se naya banao
    print(kadam, "| purana token:", sahi_hai("order-7", purana, keys),
          "| naya:", sahi_hai("order-8", naya, keys))
```

### Line by line
- `NO` ban gaya `False`, `on` ban gaya `True`, `3.10` ban gaya `3.1`. `0302` octal samjha gaya, `12:30` ko 60 ke hisaab se `750`. `dohra` do baar tha, chupchap aakhri jeeta.
- Yeh PyYAML ka (YAML 1.1) bartaav hai. Doosre padhne wale alag samajh sakte hain, isliye bharosa mat karo: **jise text samajhna hai use quotes mein likho**.
- `|` lines ko waisa hi rakhta hai (scripts ke liye). `>` unhe ek line bana deta hai. `&base` naam deta hai, `<<: *base` wahi cheezein yahan daal deta hai. Har auzaar `<<` nahi samajhta, us auzaar ke docs dekho.
- `yamllint` ne dohri chaabi pakad li. JSON mein aakhri comma par `json.tool` ne line aur column bataya.
- `repr=False` se config print karne par password nahi aaya. Saari galtiyan ek saath batayin, ek-ek karke nahi.
- Rotation ke kadam 2 mein purana aur naya dono token chale. Purane ki umar khatam hone ke baad hi kadam 3. Yahi teen kadam database password par bhi chalte hain: naya user banao, app badlo, purana hatao.

**Secret kahan rakhein?**

| Jagah | Kab |
|---|---|
| `.env` file, `.gitignore` mein | sirf apna laptop |
| GitHub Actions secrets | pipeline ke liye |
| Secret manager | staging aur production |
| Code, git, image, Slack | **kabhi nahi** |

Repo mein `.env.example` rakho: naam saare, value khaali ya nakli. Naya saathi ise dekh kar apni `.env` banayega.

```text file=.env.example
# asli value kabhi yahan mat likhna
DB_URL=postgresql://riya:badlo@localhost:5432/dukaan
LOG_LEVEL=debug
PORT=8000
```

### Galti mat karna
- `yaml.load(text)` anjaan file par. Hamesha `yaml.safe_load`.
- YAML mein **tab**. Sirf space. Editor mein "tab = 2 space" laga lo.
- `if env == "production"` poore code mein bikherna. Har cheez ki alag setting banao (`LOG_LEVEL`, `CACHE_TTL`). Tab staging ko prod jaisa banana aasaan hai.
- Log mein poora config chhapna. Chalu hote waqt sirf **naam** aur non-secret value chhapo.
- Secret git mein chala gaya aur commit mita kar khush ho jana. Woh chaabi jal chuki hai, **pehle badlo**. Poore kadam Chapter 8 mein.

### Yaad rakho
Text ho to quotes. Badalne wali cheez environment mein. Raaz tijori mein, aur chaabi badalne ki aadat.

### Practice
Q5.1 YAML ki yeh line galat kaam karegi: `versions: [3.9, 3.10, 3.11]`. Dikhao aur theek karo.
Q5.2 `.env` file padhne wala function likho: khaali line aur `#` chhodo, sirf pehle `=` par toddo.
Q5.3 Script likho jo `.env.example` aur `.env` ke naam milaye, aur jo `.env` mein nahi hai use bataye.
Q5.4 Batao config hai, secret hai ya code: GST ki dar ka naam, Razorpay ki key, page size 20, database host.
Q5.5 Ek hi `DB_PASSWORD` 6 services use karti hain. Ise bina band kiye badalne ke kadam likho.

## Revision Test 1

R1.1 Pipeline kya hai? Uske 5 kadam likho aur har kadam kya pakadta hai.
R1.2 Paanch DORA number ke naam aur ek line ka matlab.
R1.3 `-rwxr-x---` ko number mein likho. App ka secret file kis number par hona chahiye?
R1.4 `SIGTERM` aur `SIGKILL` mein farak, exit code ke saath.
R1.5 `access.log` jaisi file se sabse zyada error (`5xx`) dene wala path nikaalne ki ek line ki command likho.
R1.6 Browser mein `https://dukaan.example/menu` likhne se jawab aane tak ke kadam.
R1.7 `desh: NO` jaise jaal ka ek aam ilaaj aur `set -euo pipefail` ke teeno tukdon ka matlab.

## Project 1: Server Doctor

**Goal:** Ek shell script `doctor.sh` banao jo server aur app ki sehat jaanche aur saaf report de. Deploy se pehle aur baad mein yahi chalegi.

**Kaise dikhega:**

```text
$ bash doctor.sh dukaan http://127.0.0.1:8000/health
OK    folder dukaan hai
OK    env mein saare naam hain
FAIL  env ki permission 644, 600 chahiye
OK    disk mein jagah hai
WARN  log mein 2 error
FAIL  /health ne jawab nahi diya
Kul: 3 OK, 1 WARN, 2 FAIL
$ echo $?
1
```

**Niyam:**

- `set -uo pipefail` ho. `-e` nahi, kyunki ek jaanch fail hone par bhi baaki chalni chahiye.
- Exit code: koi `FAIL` to `1`, warna `0`. `WARN` se fail nahi. Galat tareeke se bulaya to `2`.
- Script kuch **badle nahi**, sirf dekhe. Kitni bhi baar chalao.
- Secret ki value kabhi na chhape, sirf naam.
- Health wali request 2 second se zyada na ruke.

**Steps:**

1. `ok`, `warn`, `fail` teen function, teeno apni ginti badhayein.
2. Folder aur `env` file ki jaanch.
3. `env.example` ke har naam ko `env` mein dhoondo.
4. Permission, disk, aur log mein `ERROR` ki ginti.
5. `curl` se health.
6. Kul line aur sahi exit code.
7. Do haalat mein chala kar dikhao: bimar app, phir theek kiya hua.

**Extra challenge:** `--json` do to report JSON mein aaye, taaki doosra program padh sake. Phir ise cron line se har 5 minute chalane ka plan likho: kya har baar message aana chahiye?
