### Q1.1
```bash file=pipeline.sh
set -e
echo "1. test"
python3 -c "from bill import total; assert total([40, 20]) == 60"
echo "2. jaanch"
if grep -n "print(" bill.py; then
  echo "bill.py mein print hai, hatao"; exit 1
fi
echo "3. build aur deploy"
```
```sh
echo 'def total(items): return sum(items)' > bill.py
bash pipeline.sh
echo 'print("debug")' >> bill.py
bash pipeline.sh || echo "pipeline ruki"
```
`grep` ko mila to exit code 0 deta hai, isliye `if` ke andar sahi baitha. Seedha `grep` likhte to `set -e` ulta kaam karta: `print` na milne par pipeline rukti.
### Q1.2
(a) staging, (b) local, (c) production, (d) dev / test. Client ko demo production par mat do: nakli order asli hisaab mein aa jayenge.
### Q1.3
1. Badlaav chhote karo: 40 ek saath ki jagah hafte mein 2-3 baar, 3-4 badlaav. Bigde to turant pata chalega kisne bigada.
2. Deploy se pehle apne aap test. Aadhe deploy bigad rahe hain to darwaze par jaanch hai hi nahi, ya kamzor hai.

Sirf "zyada dhyan se karo" bolna kadam nahi hai.
### Q1.4
```python
from statistics import mean, median
g = [3, 5, 30, 1, 4, 6, 2, 1]
for naam, x in [("pehle", g), ("baad", g + [90])]:
    print(naam, "median", median(x), "average", round(mean(x), 1))
```
Median zara sa hila, average doguna se zyada ho gaya. Isliye lead time mein median (aur p90) dekhte hain.
### Q1.5
Platform engineer. Woh baaki teams ke liye auzaar banata hai. DevOps engineer kisi app ki pipeline sambhalega, SRE dekhega ki woh database bharosemand chal raha hai ya nahi. Chhoti company mein teeno tum hi ho.
### Q2.1
```python
def rwx(n):
    return "".join(c if int(d) & b else "-" for d in n
                   for c, b in zip("rwx", (4, 2, 1)))

for n in ("640", "755", "400"):
    print(n, rwx(n))
```
Private chaabi par `400` ya `600`. `640` par group padh sakta hai, `ssh` mana kar dega.
### Q2.2
```python file=dukaan.py
import signal, sys, time

def band(s, f):
    print("batti band", flush=True)
    sys.exit(0)

def dobara(s, f):
    print("settings dobara padhi", flush=True)

signal.signal(signal.SIGTERM, band)
signal.signal(signal.SIGHUP, dobara)
print("dukaan khuli", flush=True)
while True:
    time.sleep(0.05)
```
```sh
python3 dukaan.py > log.txt &
sleep 1
kill -HUP $! && sleep 0.3
kill -HUP $! && sleep 0.3
kill -TERM $! && wait $!
cat log.txt
```
Nginx bhi `reload` par isi tarah settings badalta hai, purane grahak ko nikaale bina.
### Q2.3
```text
30 4 * * 0     (a) ravivar 4:30     (0 = ravivar)
*/5 * * * *    (b) har 5 minute
0 0 1 * *      (c) mahine ki 1 tareekh, raat 12
```
Server ki ghadi aksar UTC mein hoti hai. India ka 4:30 subah = UTC 23:00, pichhle din. Pehle `date` chala kar dekho.
### Q2.4
Terminal khulte hi tumhari `.bashrc` / `.profile` PATH mein naye folder jodti hai (jaise venv ya nvm). systemd unhe nahi padhta. Ilaaj: `ExecStart` mein poora path likho (`/srv/dukaan/venv/bin/uvicorn`), aur baaki settings `EnvironmentFile` mein.
### Q2.5
1. `systemctl status dukaan`: chal raha hai?
2. `journalctl -u dukaan -n 50`: marte waqt kya bola?
3. `ss -ltnp`: port par koi sun raha hai?
4. `curl -i http://127.0.0.1:8000/health`: andar se jawab?
5. `df -h`: disk bhari?
6. `free -h`: memory?

Andar se jawab aata hai par bahar se nahi, to app theek hai: Nginx, firewall ya DNS dekho.
### Q3.1
```text file=access.log
10.0.0.4 GET /menu 200 31
10.0.0.9 GET /menu 200 28
10.0.0.4 POST /order 500 912
```
```sh
awk '{print $1}' access.log | sort | uniq -c | sort -rn
```
`uniq` sirf paas-paas wali same line jodta hai, isliye pehle `sort` zaroori.
### Q3.2
```bash file=backup.sh
#!/usr/bin/env bash
set -euo pipefail
folder="${1:-}"
if [ ! -d "$folder" ]; then
  echo "folder nahi mila: '$folder'" >&2
  exit 2
fi
out="$(basename "$folder")-$(date +%Y%m%d-%H%M%S).tar.gz"
tar -czf "$out.adhoora" -C "$(dirname "$folder")" "$(basename "$folder")"
mv "$out.adhoora" "$out"
tar -tzf "$out" >/dev/null       # khul bhi raha hai?
echo "backup bana"
```
```sh
mkdir -p data && echo 1 > data/a.txt
bash backup.sh data
ls | grep -c 'data-.*tar.gz'
bash backup.sh nahi || echo "exit $?"
```
Pehle `.adhoora` naam se likha. Beech mein bijli gayi to aadhi file ko koi poora backup nahi samjhega.
### Q3.3
```bash file=koshish.sh
koshish() {
  local max="$1" n=1; shift
  until "$@"; do
    if [ "$n" -ge "$max" ]; then echo "haar gaye: $*"; return 1; fi
    echo "koshish $n fail"
    sleep "0.$n"                 # har baar thoda zyada ruko
    n=$((n + 1))
  done
}
```
```sh
. ./koshish.sh
echo 0 > ginti
kaccha() { n=$(($(cat ginti) + 1)); echo $n > ginti; [ $n -ge 3 ]; }
koshish 5 kaccha && echo "chal gaya, $(cat ginti) baar mein"
koshish 2 false || echo "exit $?"
```
`"$@"` command ko waisa hi rakhta hai, space wale argument bhi nahi tootte. Retry sirf us kaam par jo do baar hone par nuksaan na kare.
### Q3.4
- `mkdir x`: nahi, doosri baar error. `mkdir -p x` lo.
- `mkdir -p x`: haan.
- `echo a >> f`: nahi, har baar nayi line. `grep -qxF a f || echo a >> f`.
- `cp a b`: haan (agar `b` folder nahi hai).
- `rm -f x`: haan.
### Q3.5
```sh
mkdir -p t && cd t && touch "riya notes.txt" a.txt
for f in $(ls *.txt); do echo "[$f]"; done
for f in *.txt; do [ -e "$f" ] || continue; echo "[$f]"; done
```
Pehle loop ne ek file ke do tukde kar diye. `rm` hota to galat file mit sakti thi. `[ -e ]` isliye ki koi `.txt` na ho to loop ko `*.txt` naam hi mil jata hai.
### Q4.1
```python
import ipaddress as ip
n = ip.ip_network("192.168.4.0/26")
print(n.num_addresses, n[0], n[-1], ip.ip_address("192.168.4.70") in n)
```
`/26` = 64 pate, `.0` se `.63`. `.70` agle mohalle mein hai.
### Q4.2
**Refused** = computer mila, usne turant "nahi" bola. App chal nahi raha, galat port, ya app sirf `127.0.0.1` par sun raha hai. Dekho `ss -ltnp`.

**Timeout** = koi jawab hi nahi. Firewall / security group chup hai, ya IP galat. Firewall ke niyam aur raasta dekho.
### Q4.3
```python
chalte = {"app1": 0, "app2": 0, "app3": 0}

def bhejo():
    c = min(chalte, key=chalte.get)
    chalte[c] += 1
    return c

for _ in range(4):
    bhejo()
print(chalte)
chalte["app2"] -= 1            # app2 ne ek kaam poora kiya
print("agla:", bhejo())
```
Jab kuch requests bahut lambi hon (file upload, report), yeh round robin se behtar hai.
### Q4.4
```python
import socket
le = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
le.bind(("127.0.0.1", 0)); le.settimeout(1)
de = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
de.sendto(b"dosa taiyaar", le.getsockname())
print(le.recv(100).decode())
de.sendto(b"kisi ko nahi", ("127.0.0.1", 9))
print("koi sun raha tha ya nahi, bhejne wale ko fark nahi pada")
```
UDP mein judna (`connect`, `accept`) nahi hota. Bhej diya, pahuncha ya nahi pata nahi. TCP mein judna pehle, aur kho gaya tukda dobara aata hai.
### Q4.5
```bash file=cert.sh
if openssl x509 -in "$1" -noout -checkend $((14 * 24 * 3600)) >/dev/null
then echo "cert theek"; else echo "cert jald khatam"; exit 1; fi
```
```sh
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 \
  -nodes -keyout k.pem -out a.pem -days 90 -subj /CN=a 2>/dev/null
openssl req -x509 -key k.pem -out b.pem -days 5 -subj /CN=b
bash cert.sh a.pem
bash cert.sh b.pem || echo "exit $?"
```
Live site par `openssl s_client -connect dukaan.example:443` se certificate laakar yahi jaanch lagate hain.
### Q5.1
```python
import yaml
print(yaml.safe_load("versions: [3.9, 3.10, 3.11]"))
print(yaml.safe_load('versions: ["3.9", "3.10", "3.11"]'))
```
`3.10` number ban kar `3.1` ho gaya. CI mein yeh Python 3.1 maangega. Version hamesha quotes mein.
### Q5.2
```python
def padho(text):
    d = {}
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            k, _, v = line.partition("=")
            d[k.strip()] = v.strip()
    return d

print(padho("# note\n\nPORT=8000\nURL=pg://a?x=1&y=2\n"))
```
`partition` pehle `=` par hi todta hai. Asli project mein `python-dotenv` ya `pydantic-settings` lo, woh quotes bhi samajhte hain.
### Q5.3
```bash file=milao.sh
naam() { grep -E '^[A-Z_]+=' "$1" | cut -d= -f1 | sort; }
naam .env.example > a.tmp; naam .env > b.tmp
kam="$(comm -23 a.tmp b.tmp)"; rm -f a.tmp b.tmp
[ -z "$kam" ] && echo "sab hai" || { echo "nahi mila:" $kam; exit 1; }
```
```sh
printf 'DB_URL=x\nPORT=1\nLOG_LEVEL=info\n' > .env.example
printf 'PORT=8000\n' > .env
bash milao.sh || echo "exit $?"
```
Sirf naam chhape, value nahi. CI ke log mein bhi surakshit.
### Q5.4
- GST ki dar ka naam: code. Dar khud database mein, tareekh ke saath.
- Razorpay ki key: secret.
- Page size 20: code (har jagah same).
- Database host: config. Password uske saath hai to poora URL secret.
### Q5.5
1. Database mein doosra user/password banao, wahi ijazat. Purana chalta rahe.
2. Secret manager mein naya daalo.
3. Services ko ek-ek karke naye par lao, har ek ke baad jaancho.
4. Database se dekho ki purane user se koi juda to nahi.
5. Purana user band karo. Ek din ruk kar mitao.
6. Aage ke liye har service ko apna alag user do. Ek chaabi leak hui to 6 ghar nahi khulenge.
### R1.1
Code se production tak ka apne aap chalne wala raasta. Lint: likhne ki galti. Test: logic ki galti. Build: package ya dependency ki galti. Staging: settings aur jodne ki galti. Deploy ke baad smoke test: asli jagah ki galti.
### R1.2
Change lead time (commit se live), deployment frequency (kitni baar), failed deployment recovery time (bigda to kitni der mein theek), change fail rate (kitne deploy bigde), deployment rework rate (kitne deploy bina plan ke, gadbad theek karne ko).
### R1.3
`rwx`=7, `r-x`=5, `---`=0: `750`. Secret file `600`.
### R1.4
`SIGTERM` (15): "samet kar band ho". Program sun sakta hai, exit code khud tay karta hai (aam taur par 0, na sune to 143). `SIGKILL` (9): kernel turant maarta hai, program ko pata nahi chalta, exit code 137.
### R1.5
```text file=access.log
10.0.0.4 POST /order 500 912
10.0.0.9 POST /order 502 875
10.0.0.4 GET /menu 503 12
```
```sh
awk '$4 >= 500 {print $3}' access.log | sort | uniq -c | sort -rn | head -1
```
### R1.6
DNS se IP, TCP se judna (443), TLS mein certificate ki jaanch aur chaabi tay, HTTP `GET /menu`, load balancer ek zinda app chunta hai, app database se poochhta hai, jawab wapas usi raaste.
### R1.7
Text ko quotes mein likho: `desh: "NO"`. `-e`: fail par ruko. `-u`: anjaan variable par ruko. `pipefail`: pipe ke beech ki galti mat chhupao.
### P1
```bash file=doctor.sh
#!/usr/bin/env bash
# doctor.sh <app folder> <health url>   sirf dekhta hai, badalta nahi
set -uo pipefail

if [ $# -ne 2 ]; then
  echo "aise: doctor.sh <folder> <health-url>" >&2
  exit 2
fi
app="$1"; url="$2"
n_ok=0; n_warn=0; n_fail=0
ok()   { echo "OK    $*"; n_ok=$((n_ok + 1)); }
warn() { echo "WARN  $*"; n_warn=$((n_warn + 1)); }
fail() { echo "FAIL  $*"; n_fail=$((n_fail + 1)); }

# 1. folder
if [ -d "$app" ]; then ok "folder $app hai"
else fail "folder $app nahi mila"; fi

# 2. env ke naam (value kabhi mat chhapo)
if [ -f "$app/env" ] && [ -f "$app/env.example" ]; then
  kam=""
  while IFS='=' read -r naam _; do
    case "$naam" in ''|\#*) continue ;; esac
    grep -q "^$naam=." "$app/env" || kam="$kam $naam"
  done < "$app/env.example"
  if [ -z "$kam" ]; then ok "env mein saare naam hain"
  else fail "env mein nahi:$kam"; fi

  # 3. permission: Linux ka stat -c, Mac ka stat -f
  p="$(stat -c %a "$app/env" 2>/dev/null || stat -f %Lp "$app/env")"
  if [ "$p" = 600 ]; then ok "env ki permission 600"
  else fail "env ki permission $p, 600 chahiye"; fi
else
  fail "env ya env.example nahi mila"
fi

# 4. disk
bhari="$(df -P . | awk 'NR==2 {sub("%","",$5); print $5}')"
if   [ "$bhari" -ge 98 ]; then fail "disk ${bhari}% bhari"
elif [ "$bhari" -ge 95 ]; then warn "disk ${bhari}% bhari"
else ok "disk mein jagah hai"; fi

# 5. log
if [ -f "$app/app.log" ]; then
  e="$(grep -c ERROR "$app/app.log")"
  if [ "$e" -gt 0 ]; then warn "log mein $e error"
  else ok "log saaf"; fi
else
  warn "log file nahi mili"
fi

# 6. health
if curl -fsS --max-time 2 -o /dev/null "$url" 2>/dev/null
then ok "/health theek"
else fail "/health ne jawab nahi diya"; fi

echo "Kul: $n_ok OK, $n_warn WARN, $n_fail FAIL"
[ "$n_fail" -eq 0 ]
```
Bimar app:
```sh
mkdir -p dukaan
printf 'DB_URL=\nPORT=\n' > dukaan/env.example
printf 'DB_URL=nakli-raaz\nPORT=8000\n' > dukaan/env
chmod 644 dukaan/env
printf 'INFO shuru\nERROR db\nERROR db\n' > dukaan/app.log
bash doctor.sh dukaan http://127.0.0.1:18491/health || echo "exit $?"
bash doctor.sh || echo "exit $?"
```
Ab ilaaj, aur phir wahi doctor:
```sh
chmod 600 dukaan/env
echo 'INFO sab theek' > dukaan/app.log
mkdir -p site && echo ok > site/health
python3 -m http.server 18491 --bind 127.0.0.1 -d site >/dev/null 2>&1 &
sleep 1
bash doctor.sh dukaan http://127.0.0.1:18491/health && echo "exit 0"
kill $!
```
- `curl -f` ke bina 500 bhi "jawab mil gaya" ginta.
- `grep -c` ko kuch na mile to exit code 1 deta hai. `set -e` hota to doctor achhe log par mar jata. Isliye yahan `-e` nahi.
- Permission ke liye do `stat`: Linux aur Mac ka tareeka alag hai. Aisi cheezein CI mein Linux par chala kar hi pakdi jaati hain.

**Extra challenge ka raasta:** `ok/warn/fail` seedha chhapne ki jagah ek list mein `halat<TAB>baat` jodein, ant mein `python3 -c` ya `jq` se JSON banao. Haath se JSON mat jodo, quote wala message use tod dega. Har 5 minute message mat bhejo: halat **badle** tab bhejo (theek se bimar, bimar se theek). Warna log message padhna hi band kar denge.
