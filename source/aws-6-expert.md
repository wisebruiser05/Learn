# Part 6: Expert ki soch

## 23. Well-Architected: chhe khambhe

### Kahani
Chacha makaan khareedne gaye. Bechne wala bola "bahut badhiya hai". Chacha ne jeb se list nikaali: neev, chhat, bijli, paani, kharcha, dhoop. Har cheez par sawaal, har jawab par nishaan. "Badhiya" ek raay hai, list ek jaanch hai. AWS ne bhi aisi ek list banayi hai.

### Matlab kya hai
**Well-Architected Framework** = AWS ki sawaalon wali list, chhe **pillars** (khambhe) mein:

| Khambha | Ek sawaal |
|---|---|
| **Operational excellence** (chalana) | deploy aur galti theek karna roz ka aasaan kaam hai? |
| **Security** (suraksha) | kaun kya chhoo sakta hai, aur kaise pata chalega? |
| **Reliability** (bharosa) | ek cheez toote to kya hota hai? |
| **Performance efficiency** (tezi) | sahi cheez sahi size ki hai, naapa kaise? |
| **Cost optimization** (kharcha) | har rupaye ka malik kaun hai? |
| **Sustainability** (dharti) | faltu machine aur data kitna hai? |

- Khambhe aapas mein **ladte** hain. Multi-region bharosa badhata hai, kharcha bhi. Sahi jawab "sab par 10/10" nahi, "hamare liye kya zaroori hai" hai.
- **Workload** = ek app aur uska poora parivaar. Jaanch isi ki hoti hai.
- **HRI** (high risk issue) = woh kami jo kal nuksaan karegi. Pehle yeh.
- **Lens** = khaas kaam ki alag list, jaise serverless ya generative AI.
- **Well-Architected Tool** AWS console mein muft hai. Wahan yahi sawaal, jawab, aur kaam ki list.

### Code
Apna chhota auzaar. Har niyam ek function, jo asli (yahan nakli) account se **khud** dekhta hai, kisi se poochhta nahi:

```python file=khambhe.py
import nakli
import boto3
from botocore.exceptions import ClientError

NIYAM = []

def niyam(khambha, gambhir, ilaaj):
    def d(f):
        NIYAM.append((khambha, gambhir, ilaaj, f))
        return f
    return d

def hai(f, **kw):
    """Setting na ho to AWS exception deta hai. Use None bana do."""
    try:
        return f(**kw)
    except ClientError as e:
        if e.response["Error"]["Code"].startswith(("NoSuch", "NotFound")):
            return None
        raise                             # ijaazat nahi: "theek" mat bolo

@niyam("suraksha", 3, "public access block lagao")
def bucket_band():
    s3 = boto3.client("s3")
    for b in s3.list_buckets()["Buckets"]:
        r = hai(s3.get_public_access_block, Bucket=b["Name"])
        if not r or not all(r["PublicAccessBlockConfiguration"].values()):
            yield b["Name"]

@niyam("suraksha", 3, "root par MFA lagao")
def root_mfa():
    m = boto3.client("iam").get_account_summary()["SummaryMap"]
    if not m.get("AccountMFAEnabled"):
        yield "root user"

@niyam("bharosa", 3, "Multi-AZ aur 7+ din backup")
def rds_pakka():
    for d in boto3.client("rds").describe_db_instances()["DBInstances"]:
        if not d["MultiAZ"] or d["BackupRetentionPeriod"] < 7:
            yield d["DBInstanceIdentifier"]

@niyam("bharosa", 2, "point-in-time recovery chalu karo")
def table_wapas():
    ddb = boto3.client("dynamodb")
    for t in ddb.list_tables()["TableNames"]:
        r = ddb.describe_continuous_backups(TableName=t)
        p = r["ContinuousBackupsDescription"].get(
            "PointInTimeRecoveryDescription", {})
        if p.get("PointInTimeRecoveryStatus") != "ENABLED":
            yield t

@niyam("chalana", 2, "alarm ko SNS se jodo")
def alarm_kisko():
    for a in boto3.client("cloudwatch").describe_alarms()["MetricAlarms"]:
        if not a["AlarmActions"]:
            yield a["AlarmName"]

@niyam("kharcha", 1, "log ki umar tay karo")
def log_umar():
    for g in boto3.client("logs").describe_log_groups()["logGroups"]:
        if "retentionInDays" not in g:
            yield g["logGroupName"]

@niyam("kharcha", 2, "anaath disk hatao")
def anaath_disk():
    r = boto3.client("ec2").describe_volumes(Filters=[
        {"Name": "status", "Values": ["available"]}])
    for v in r["Volumes"]:
        yield f"{v['Size']} GB disk"

@niyam("dharti", 1, "purane versions par lifecycle")
def lifecycle():
    s3 = boto3.client("s3")
    for b in s3.list_buckets()["Buckets"]:
        if not hai(s3.get_bucket_lifecycle_configuration,
                   Bucket=b["Name"]):
            yield b["Name"]

def jaancho():
    for khambha, g, ilaaj, f in sorted(NIYAM, key=lambda n: -n[1]):
        for cheez in f():
            yield khambha, g, cheez, ilaaj
```

Ek aisa account jaisa asli duniya mein milta hai:

```python
import nakli
import boto3
from khambhe import NIYAM, jaancho

L = {"LocationConstraint": "ap-south-1"}
s3 = boto3.client("s3")
s3.create_bucket(Bucket="purana-backup", CreateBucketConfiguration=L)
boto3.client("rds").create_db_instance(
    DBInstanceIdentifier="dukaan", Engine="postgres",
    DBInstanceClass="db.t4g.small", AllocatedStorage=20,
    MasterUsername="malik", ManageMasterUserPassword=True,
    BackupRetentionPeriod=1)
boto3.client("dynamodb").create_table(
    TableName="orders", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])
boto3.client("logs").create_log_group(logGroupName="/chai")
boto3.client("ec2").create_volume(AvailabilityZone="ap-south-1a", Size=50)
boto3.client("cloudwatch").put_metric_alarm(
    AlarmName="cpu", Namespace="AWS/EC2", MetricName="CPUUtilization",
    Statistic="Average", Period=300, EvaluationPeriods=1, Threshold=80,
    ComparisonOperator="GreaterThanThreshold")

mila = list(jaancho())
for khambha, g, cheez, ilaaj in mila:
    print(f"{'!' * g:<3} {khambha:<9} {cheez:<14} {ilaaj}")
bure = {k for k, *_ in mila}
print("saaf khambhe:", sorted({n[0] for n in NIYAM} - bure) or "ek bhi nahi")
```

Machine sab nahi dekh sakti. Baaki **insaan se** poochho, aur jawab likh kar rakho:

```python
from datetime import date

SAWAAL = [  # (khambha, sawaal, aakhri baar kab kiya, kitne din mein)
    ("chalana", "rollback chala kar dekha?", date(2026, 11, 20), 30),
    ("bharosa", "backup se restore kiya?", date(2026, 2, 1), 90),
    ("suraksha", "purane log ki ijaazat hatayi?", date(2026, 10, 15), 90),
    ("kharcha", "bill team ke saath padha?", None, 30)]

def purane(aaj):
    for khambha, s, kab, din in SAWAAL:
        if kab is None:
            yield khambha, s, "kabhi nahi"
        elif (aaj - kab).days > din:
            yield khambha, s, f"{(aaj - kab).days} din pehle"

for x in purane(date(2026, 12, 1)):
    print(*x, sep=" | ")
```

### Line by line
- `!!!` pehle. Khula bucket aur bina MFA root aaj theek karo, lifecycle agle hafte.
- `hai()` sirf "mila nahi" ko None banata hai. `AccessDenied` upar jaata hai. Jaanch karne wala khud andha ho aur "sab theek" bole, isse bura kuch nahi.
- `BackupRetentionPeriod=1`: backup hai, par ek din ka. Shaniwar ko bigda, Somwar ko pata chala, khatam.
- Alarm bana tha, par kisi ko bolta nahi tha. Yeh kami asli accounts mein bahut milti hai.
- Doosri list mein "backup hai?" nahi, "**restore kiya?**" poocha, tareekh ke saath.
- Yeh auzaar 8 niyam ka hai. Asli duniya mein **Security Hub**, **Trusted Advisor**, **Config** ke sau-sau niyam taiyaar hain. Apna wala samajhne ke liye, aur apni company ke khaas niyam ke liye.

**Review kaise karte hain:** ek workload, 2 ghante, banane wale log. Sawaal padho, sach bolo, HRI likho, teen chuno, tareekh aur naam lagao. Teen mahine baad phir. 50 kaam ki list banai to ek bhi nahi hoga.

### Galti mat karna
- Review ko imtihaan samajhna. Number ke liye jhooth bola to auzaar bekaar.
- Chhoti app par badi company ka design. 100 user ki app ko multi-region nahi chahiye.
- Sirf naye project ka review. Bade nuksaan purane, bhoole hue account mein hote hain.

### Yaad rakho
Chhe khambhe: chalana, suraksha, bharosa, tezi, kharcha, dharti. Har faisle mein poochho: kis khambhe se lekar kisko diya?

### Practice
Q23.1 Kaunsa khambha: (a) deploy haath se 2 ghante, (b) sab server ek AZ mein, (c) 90% khaali machine, (d) sabke paas admin, (e) 5 saal ke DEBUG log.
Q23.2 `khambhe.py` mein niyam jodo: SQS queue jiska DLQ nahi. (DLQ khud ko chhod do.)
Q23.3 Multi-AZ RDS se kharcha double. Teen app ke liye haan ya na, kaaran ke saath: hospital booking, college project, office ka lunch menu.
Q23.4 Jaanch ka natija JSON mein do, aur pichhle hafte se milao: kya naya, kya theek hua.
Q23.5 Manager bola: "Suraksha baad mein, pehle launch." Do line ka jawab likho jisme risk aur sabse chhota zaroori kaam ho.

## 24. Kharcha kam karo: bill ka jasoos

### Kahani
Bijli ka bill 4000 aaya. Papa sabko daantne lage: "pankha band karo!" Riya ne meter dekha: pankha 60 rupaye. Purana **geyser** 2100, jo din bhar chalu rehta tha aur subah 10 minute kaam aata tha. Pehle naapo, phir bada wala band karo.

### Matlab kya hai
- **Cost Explorer** = bill ka graph: kis service, kis din, kis tag par. API se har sawaal ka thoda paisa.
- **Tag** = har cheez par naam: `project`, `env`, `team`. Bina tag ke bill = "kisi ne kharcha kiya". Tag ko billing mein **activate** karna padta hai.
- **Right sizing** = jitna chahiye utni machine. **Compute Optimizer** aur **Cost Optimization Hub** sujhaav dete hain.
- **Savings Plans** = "1 ya 3 saal, har ghante itne ka pakka" par chhoot. **Spot** = bachi machine, sasti, 2 minute mein chheeni ja sakti hai (Chapter 5).
- **Egress** = AWS se bahar jaata data. Andar aana aksar muft, bahar jaana paisa. Mahine ke pehle 100 GB muft (docs).
- **Cost Anomaly Detection** = "aaj ajeeb kharcha hai" wali khabar.

**Kaam ka kram** (upar wala sabse sasta aur sabse zyada faida):

1. **Band karo** jo kisi ka nahi: anaath disk, purane snapshot, khaali NAT, raat ko dev.
2. **Chhota karo** jo zyada bada hai.
3. **Sahi jagah** rakho: S3 class, gp3, Graviton (ARM).
4. **Raasta badlo**: NAT ki jagah endpoint, CloudFront.
5. **Tab** Savings Plan. Pehle commit kiya to faltu cheez ka bhi 3 saal ka vaada.

### Code
Is chapter ke sab daam **nakli** hain, asli pricing page par. Ganit asli hai.

```python file=daam.py
# nakli daam, rupaye mein
VM = {"chhoti": 2.0, "beech": 4.0, "badi": 8.0}      # per ghanta
NAT_GHANTA, NAT_GB = 4.0, 4.0
EGRESS_GB, CDN_GB, MUFT_GB = 8.0, 6.0, 100
S3 = {"Standard": (2.0, 0.0), "IA": (1.1, 0.9),     # (rakho, nikaalo)
      "Glacier IR": (0.35, 2.7), "Deep": (0.09, 1.8)}
GHANTE = 730                                        # ek mahina
```

**Jasoos pehle.** Bill ki lines se kaun, kya, kitna:

```python file=bill.py
from collections import Counter
from decimal import Decimal

def jodo(rows, *by):
    c = Counter()
    for r in rows:
        c[tuple(r.get(b) or "?" for b in by)] += Decimal(str(r["rs"]))
    return c.most_common()

def ajeeb(din, guna=1.5, kam=100):
    """Aaj pichhle 7 din ke beech wale number se kitna upar?"""
    *pichhle, aaj = din
    beech = sorted(pichhle[-7:])[len(pichhle[-7:]) // 2]
    return aaj > beech * guna and aaj - beech > kam, beech
```

```python
from bill import ajeeb, jodo

rows = [{"service": s, "team": t, "rs": r} for s, t, r in [
    ("EC2", "web", 3200), ("NAT", "web", 5400), ("RDS", "web", 2900),
    ("EC2", "ml", 1800), ("S3", None, 700), ("Logs", "web", 2600),
    ("EC2", None, 4100), ("S3", "web", 300)]]
kul = sum(r["rs"] for r in rows)
for (s,), rs in jodo(rows, "service"):
    print(f"{s:<5}{rs:>6} {'#' * int(rs * 30 / kul)}")
print("kiska:", {k[0]: int(v) for k, v in jodo(rows, "team")})
print("aaj ajeeb:", ajeeb([400, 420, 390, 410, 900, 405, 415, 980]))
```

Asli AWS se yahi data aise aata hai. Moto iska khaali jawab deta hai, isliye shakal hi dekho:

```sh norun
aws ce get-cost-and-usage --granularity MONTHLY --metrics UnblendedCost \
  --time-period Start=2026-11-01,End=2026-12-01 \
  --group-by Type=DIMENSION,Key=SERVICE Type=TAG,Key=team
```

**Right sizing.** Average nahi, bheed ka waqt dekho:

```python
from daam import GHANTE, VM

SIZE = {"chhoti": 1, "beech": 2, "badi": 4}          # taakat

def sahi(naam, cpu, had=65):
    cpu = sorted(cpu)
    p95 = cpu[int(len(cpu) * 0.95) - 1]
    chahiye = SIZE[naam] * p95 / had
    for n, t in SIZE.items():
        if t >= chahiye:
            return p95, n
    return p95, None

din = [5] * 20 + [22, 25, 24, 20]
bheed = [5] * 20 + [92, 95, 97, 90]
for naam, cpu in (("report", din), ("shop", bheed)):
    p95, n = sahi("badi", cpu)
    kya = "aur badi ya do machine" if n is None else (
        f"{n}, bacha Rs {(VM['badi'] - VM[n]) * GHANTE:.0f}")
    print(f"{naam}: avg {sum(cpu) / len(cpu):.0f}% p95 {p95}% -> {kya}")
```

**NAT ka jaal.** Private server S3 se roz data khinchta hai:

```python
from daam import CDN_GB, EGRESS_GB, GHANTE, MUFT_GB, NAT_GB, NAT_GHANTA

def nat(gb, az=2): return az * NAT_GHANTA * GHANTE + gb * NAT_GB

gb = 3000
print(f"NAT se S3        : Rs {nat(gb):>7,.0f}")
print(f"S3 endpoint lagao: Rs {nat(0):>7,.0f}  (NAT abhi bhi khada hai)")
print(f"NAT hi hatao     : Rs {0:>7}  (bahar jaana hi nahi to)")

def bahar(gb, rate): return max(0, gb - MUFT_GB) * rate
for naam, kb in (("photo 2 MB", 2000), ("photo 200 KB webp", 200)):
    gb = 1_000_000 * kb / 1e6
    print(f"{naam:<18} 10 lakh baar: {gb:>5.0f} GB, "
          f"seedha Rs {bahar(gb, EGRESS_GB):>6,.0f}, "
          f"CDN Rs {gb * CDN_GB:>6,.0f}")
```

**S3 ki class:** sasta rakhna, mehnga nikaalna:

```python
from daam import S3

def mahina(cls, gb, nikaala):
    rakho, nikaalo = S3[cls]
    return gb * rakho + nikaala * nikaalo

for nikaala in (0, 500, 3000):
    d = {c: mahina(c, 1000, nikaala) for c in S3 if c != "Deep"}
    print(f"1000 GB, {nikaala:>4} GB padha:",
          {c: round(v) for c, v in d.items()}, "->", min(d, key=d.get))
```

**Savings Plan kitne ka?** Har ghante ka asli use dekho, sabse kam wala commit karo:

```python
from daam import VM

ghante = ([6] * 8 + [10] * 10 + [18] * 6) * 30        # kitni VM chali
R, CHHOOT = VM["beech"], 0.70                         # nakli: 30% chhoot

def kul(commit):
    # commit wali VM ka paisa hamesha, chahe chale ya nahi
    return sum(commit * R * CHHOOT + max(0, g - commit) * R
               for g in ghante)

for c in (0, 6, 10, 14, 18):
    print(f"commit {c:>2} VM: Rs {kul(c):>8,.0f} "
          f"{'*' if c == min(range(19), key=kul) else ''}")
```

Raat ko dev band:

```python
def dev(ghante, din, rate=4.0, vm=5): return vm * rate * ghante * din

poora, office = dev(24, 30), dev(10, 22)
print(f"hamesha Rs {poora:,.0f}, office ke waqt Rs {office:,.0f}, "
      f"bacha {100 - office * 100 / poora:.0f}%")
```

### Line by line
- NAT sabse upar nikla. Kisi ne socha bhi nahi tha. Isliye pehle jasoos.
- `?` team: bina tag wala 4800. "Kiska?" ka jawab hi nahi. Naya niyam: bina tag cheez ban hi na sake (Terraform `default_tags`, policeman, tag policy).
- `ajeeb` ne beech wala number (median) liya, average nahi. Ek din ka 900 median ko nahi hilata.
- `report` machine: p95 22%, ek size neeche theek. `shop` ka average bhi kam dikhta hai, par p95 92% hai. Average dekh kar use chhota karte to dukaan girti.
- S3 ka gateway endpoint muft hai (Chapter 6). NAT ka per-GB gaya, par khada rehne ka ghanta bacha. Bahar jaana hi nahi to NAT hi hatao.
- Photo ko 10 guna halka karna kisi bhi plan se bada faida. Bade traffic par CDN bhi sasta, aur user ke liye tez. Chhote par nakli ganit mein ulta nikla, isliye apna number lagao.
- S3: 3000 GB padha (3 baar poora) to Standard hi sasta. "Glacier sasta hai" tabhi sach jab chhuo mat. Kam se kam din wali shart bhi yaad rakho (Chapter 9).
- Savings: 6 par commit sabse sasta, jo **hamesha** chalti hain. 10 par raat ke 8 ghante 4 VM ka paisa faltu gaya, isliye thoda mehnga. 14 par bina plan se bhi mehnga! Sabse unchi zaroorat par commit mat karo.
- Dev: sirf office ke waqt, 69% kam. Ek chhota Scheduler.

**Paise ke bina ganit adhoora:** 4000 rupaye bachane mein engineer ka 5 din laga to ghaata. Pehle bade, aasaan, wapas ho sakne wale kaam. Aur **unit cost** dekho: ek order par kitna kharcha? Bill double, order chaar guna, to tum sudhar gaye.

### Galti mat karna
- Budget ko rok samajhna. Woh ghanton baad batata hai. Rokne ke liye had (concurrency, max tasks, quota).
- Production ka backup ya log mita kar paisa bachana.
- Teen saal ka plan, jabki agle mahine Lambda par jaa rahe ho. Compute Savings Plan Lambda aur Fargate par bhi chalta hai, EC2 wala nahi.
- AZ ke beech ka data bhoolna. Woh bhi muft nahi.

### Yaad rakho
Naapo, tag lagao, band karo, chhota karo, raasta badlo, **phir** commit. Har mahine 30 minute, team ke saath, sirf top 3 lines.

### Practice
Q24.1 Bill mein "EC2-Other" 40% hai. Kya-kya ho sakta hai? Char cheezein.
Q24.2 Lambda ya hamesha chalta VM: nakli daam se woh request ginti nikaalo jahan dono barabar. (Lambda: 512 MB, 0.2 s, 0.0014 per GB-second, 0.017 per 1000 request. VM: chhoti.)
Q24.3 Tag na hone wali cheezein dhoondho: S3 bucket aur DynamoDB table, `project` tag ke bina.
Q24.4 100 GB roz ka backup, 90 din rakhna. Sab Standard mein, ya 30 din ke baad IA mein. Dono ka mahine ka kharcha (jab poora bhar jaye), nakli daam se.
Q24.5 Founder bola "AWS bill aadha karo, Friday tak." Pehle 2 ghante mein kya karoge, kram se?

## 25. Bachao aur wapas lao: sabse bura din

### Kahani
Nani ke gaon mein har saal baadh aati hai. Zameen ke kaagaz ki copy sheher wale mama ke paas hai (ek mahina purani). Sutli se bandha ek bakkha hamesha taiyaar. Aur teesre ghar ki chaabi. Baadh aayi to do hi sawaal: **kitni der mein** naye ghar pahunchenge, aur **kitna** saamaan peeche chhoot gaya. Aur ek teesra: chaabi kabhi lagayi thi ya nahi?

### Matlab kya hai
- **RTO** (Recovery Time Objective) = kitni der band rehna chalega.
- **RPO** (Recovery Point Objective) = kitna data khona chalega, samay mein. Roz raat backup = RPO 24 ghante.
- **HA** (high availability) = chhoti cheez tooti to chalta rahe: Multi-AZ. **DR** (disaster recovery) = poora region ya data hi gaya.
- Char tareeke, sasta se mehnga:

| Tareeka | Doosre region mein | Mota samay (docs) |
|---|---|---|
| **Backup and restore** | sirf copy | ghante se din |
| **Pilot light** | data chalu, machine band | ghante |
| **Warm standby** | sab chalu, chhota size | minute se ghante |
| **Multi-site active/active** | poora, dono jagah users | second se minute |

- **Failover** = doosri jagah par jana. **Failback** = ghar wapas. Doosra aksar zyada mushkil.
- **Game day** = jaan-boojh kar toda, ghadi lekar.

RTO aur RPO engineer nahi, **dhandha** tay karta hai: ek ghanta band = kitna nuksaan?

### Code
**Tareeka chuno.** Zaroorat se sabse sasta:

```python
TAREEKE = [  # naam, RTO minute, RPO minute, kharcha (asli ka guna), nakli
    ("backup-restore", 24 * 60, 24 * 60, 0.05),
    ("pilot light", 4 * 60, 5, 0.25),
    ("warm standby", 30, 1, 0.6),
    ("active/active", 1, 1, 1.2)]

def chuno(rto, rpo):
    for naam, a, b, k in TAREEKE:
        if a <= rto and b <= rpo:
            return naam, k
    return "naksha hi badlo", None

for app, rto, rpo in (("college fest page", 48 * 60, 48 * 60),
                      ("mithai order", 6 * 60, 15),
                      ("payment", 45, 5), ("share bazaar", 0.1, 0)):
    print(f"{app:<18} {chuno(rto, rpo)}")
```

**Restore sach mein karo**, aur jaancho. DynamoDB table bigdi, wapas laayi, milayi:

```python file=wapas.py
import hashlib
import json
import nakli
import boto3

ddb = boto3.client("dynamodb")

def nishaan(table):
    """Table ka ungli-nishaan: ginti aur hash."""
    rows = [i for p in ddb.get_paginator("scan").paginate(TableName=table)
            for i in p["Items"]]
    d = sorted(json.dumps(r, sort_keys=True) for r in rows)
    return len(d), hashlib.sha256("\n".join(d).encode()).hexdigest()[:10]
```

```python
from wapas import ddb, nishaan

ddb.create_table(
    TableName="orders", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])
for n in range(50):
    ddb.put_item(TableName="orders", Item={
        "id": {"S": f"o{n}"}, "rupaye": {"N": str(n * 10)}})
b = ddb.create_backup(TableName="orders",
                      BackupName="subah")["BackupDetails"]
pehle = nishaan("orders")

for n in range(50):                         # galat script chal gayi
    ddb.update_item(TableName="orders", Key={"id": {"S": f"o{n}"}},
                    UpdateExpression="SET rupaye = :z",
                    ExpressionAttributeValues={":z": {"N": "0"}})
print("bigda hua:", nishaan("orders") != pehle)

ddb.restore_table_from_backup(TargetTableName="orders-wapas",
                              BackupArn=b["BackupArn"])
ddb.get_waiter("table_exists").wait(TableName="orders-wapas")
print("restore:", nishaan("orders-wapas"), "| pehle:", pehle,
      "| same:", nishaan("orders-wapas") == pehle)
```

**Doosre region mein copy** (S3 replication):

```python
import nakli
import boto3

ghar = boto3.client("s3", region_name="ap-south-1")
door = boto3.client("s3", region_name="ap-southeast-1")
for c, naam, r in ((ghar, "bill-mumbai", "ap-south-1"),
                   (door, "bill-singapore", "ap-southeast-1")):
    c.create_bucket(Bucket=naam, CreateBucketConfiguration={
        "LocationConstraint": r})
    c.put_bucket_versioning(Bucket=naam, VersioningConfiguration={
        "Status": "Enabled"})
ghar.put_bucket_replication(
    Bucket="bill-mumbai", ReplicationConfiguration={
        "Role": "arn:aws:iam::123456789012:role/copy", "Rules": [{
            "ID": "sab", "Status": "Enabled", "Priority": 1,
            "Filter": {"Prefix": ""},
            "DeleteMarkerReplication": {"Status": "Disabled"},
            "Destination": {"Bucket": "arn:aws:s3:::bill-singapore",
                            "StorageClass": "STANDARD_IA"}}]})
r = ghar.get_bucket_replication(
    Bucket="bill-mumbai")["ReplicationConfiguration"]["Rules"][0]
print(r["Status"], "->", r["Destination"]["Bucket"].split(":")[-1],
      "| mitana bhi copy ho:", r["DeleteMarkerReplication"]["Status"])
```

**Do jagah likhna: chhupa khatra.** Active/active mein do region ek saath wahi cheez badlein:

```python
def aakhri_jeeta(a, b):                 # DynamoDB global tables, default
    return max(a, b, key=lambda x: x["kab"])

shuru = 10
mumbai = {"bacha": shuru - 3, "kab": 100.1}
singapore = {"bacha": shuru - 4, "kab": 100.2}
print("likha:", aakhri_jeeta(mumbai, singapore)["bacha"],
      "| sach:", shuru - 3 - 4)

# ilaaj: gintee mat badlo, ghatna likho. Jodna dono jagah same aata hai
ghatna = {("mumbai", 1): -3, ("singapore", 1): -4}
print("ghatnaon se:", shuru + sum(ghatna.values()))
```

**Game day** ki ghadi:

```python
from datetime import datetime

SAMAY = [("10:00", "toda"), ("10:04", "alarm baja"),
         ("10:15", "faisla: failover"), ("10:40", "database aage aaya"),
         ("10:48", "DNS badla"), ("10:55", "pehla sahi order")]
AAKHRI_COPY = "09:52"
t = {k: datetime.strptime(h, "%H:%M") for h, k in SAMAY}
m = lambda a, b: int((b - a).total_seconds() // 60)
naam = list(t)
for a, b in zip(naam, naam[1:]):
    print(f"{m(t[a], t[b]):>3} min  {a} -> {b}")
print("RTO mila:", m(t["toda"], t[naam[-1]]), "min (chahiye 45)")
print("RPO mila:", m(datetime.strptime(AAKHRI_COPY, "%H:%M"),
                     t["toda"]), "min (chahiye 5)")
```

### Line by line
- "share bazaar": 0.1 minute aur 0 data. Koi seedha tareeka nahi, app ka naksha hi badalna hoga, aur boss se poochhna hoga ki sach mein 0 chahiye?
- Payment: warm standby. 45 minute mein machine **bana** nahi sakte, isliye pehle se chalti honi chahiye.
- `nishaan` se saboot mila ki restore **sahi** hai, sirf "ho gaya" nahi. Restore hamesha **nayi** table mein: app ka naam badalna bhi plan mein likho.
- Asli AWS par restore mein minute se ghante lagte hain, data ke hisaab se. Moto turant karta hai. Apna number khud naapo.
- Mitana copy nahi hota (`Disabled`): Mumbai mein galti se mita to Singapore mein bacha. Par **galat likha hua** copy ho jata hai. Replication backup nahi hai.
- Moto file ko doosre bucket mein sach mein nahi bhejta. Setting hi dikhayi.
- Do region ne ek saath likha: 7 ghatne the, 4 hi ghate. Dukaan ko lagta hai 6 bache hain, sach mein 3. DynamoDB global tables default mein **aakhri likhne wala jeeta** (last writer wins). Ek hi region ko likhne do, ya ghatnaayein likho. (Global tables ka strong consistency wala roop bhi hai, docs mein uski shartein dekho.)
- Game day: 45 chahiye tha, 55 laga. Sabse lambi cheez machine nahi, **database** (25) aur insaan ka faisla (11). RPO 8, chahiye 5: copy aur jaldi.

**Region gaya to kya-kya doosri jagah chahiye?** Data. Images (ECR). Secrets. KMS key. Certificate. Quota (naye region mein default chhota hota hai!). DNS. Aur Terraform jo region ko variable le.

**Backup teen dushman se bachaye:** galti (point-in-time), region (doosra region), aur **chor** (doosra account, Vault Lock, Chapter 12). Ek hi account ka admin chori hua to backup bhi gaya.

**Safai:** DR ki practice ke baad doosre region ki har cheez mitao. Doosra region bhoolna sabse aam bill hai, console ek hi region dikhata hai.

### Galti mat karna
- Kabhi restore na karna. Backup jise khola nahi, woh ummeed hai.
- Failover ka button jise dabane ke liye usi region ka console chahiye jo gira hua hai.
- Multi-region ko shauk se. Pehle Multi-AZ, phir backup, phir restore ka abhyaas. Zyada-tar app ke liye itna bahut hai.
- Failback ka plan na hona.

### Yaad rakho
RTO = kitni der, RPO = kitna data. Dhandha tay kare, game day naape. Replication backup nahi, backup restore ke bina backup nahi.

### Practice
Q25.1 Roz raat 2 baje backup. Shaam 6 baje database gaya, 3 ghante mein restore. RPO aur RTO kitne mile?
Q25.2 Online dukaan ki ek ghante ki bikri 50,000. Warm standby ka mahina 2,00,000 zyada. Saal mein 1 baar 8 ghante region band maano, backup-restore se 8 ghante, warm se 0.5 ghanta. Lena chahiye? Ganit dikhao, aur batao ganit kya nahi dekhta.
Q25.3 `nishaan` 10 crore row par dheema hai. Restore jaanchne ke do saste tareeke batao.
Q25.4 Runbook likho: "Mumbai region band", pilot light wali app. 8 line, har line mein kaun aur kaise pata chale ki ho gaya.
Q25.5 Python: AZ ki jaanch. Servers ki list (AZ, taakat) aur chahiye wali taakat se batao: koi ek AZ jaye to bhi kaafi bachega?

## 26. Teen architecture: kab kya

### Kahani
Khana khilana hai. Do dost: Maggi ghar par. Roz 60 log: dhaba, tawa hamesha garam. Shaadi: caterer, jo 500 ka khana ek raat banata hai aur agle din gayab. Tawa shaadi mein bhi le ja sakte ho, Maggi se dhaba bhi khol sakte ho, par dono mein pachtaoge. Pehle poochho: kitne log, kab, kya khayenge.

### Matlab kya hai
**1. Static site:** HTML, CSS, JS files. Koi server nahi.

```text
user -> CloudFront (cache, HTTPS, WAF) -> S3 (band bucket, OAC)
              \-> /api/* -> neeche wale 2 ya 3
```

Portfolio, docs, React app ka front. Kharcha lagbhag nahi. Chapter 8, 9. Docs aajkal static site ke liye **Amplify Hosting** ka sujhaav bhi dete hain: Git se jodo, baaki khud.

**2. Three-tier app:** web, app, data. Sabse jaana-pehchaana.

```text
user -> ALB (public) -> ECS Fargate x2+ (private, 2 AZ)
                           |-> RDS Multi-AZ      |-> ElastiCache
                           \-> S3 (endpoint se)  \-> SQS -> worker
```

FastAPI, Django, Spring Boot jaisi app, SQL ka data, lagataar traffic. Chapter 6, 7, 10, 18.

**3. Serverless / event app:** har kaam ek ghatna.

```text
user -> API Gateway -> Lambda -> DynamoDB -> stream -> Lambda
                          \-> SQS -> Lambda -> SNS
S3 upload -> Lambda      Scheduler -> Lambda     lambi kahani: Step Functions
```

Uchhal-kood wala traffic, chhoti team, bahut chhote kaam. Chapter 11, 13 se 17.

Asli duniya mein **mila kar** hote hain: front static, API ECS par, photo ka kaam Lambda se.

### Code
Chunne wala. Faisla nahi, **pehla sujhaav** kaaran ke saath:

```python file=chuno.py
def chuno(a):
    """a: app ke jawab. Lautao: (naksha, kaaran)."""
    kaaran = []
    def lo(naam, *k):
        return naam, kaaran + list(k)
    if a.get("sirf_files"):
        return lo("static", "server ka koi kaam nahi")
    if a.get("ek_kaam_minute", 0) > 30:
        return lo("three-tier", "Lambda 30 minute se lamba nahi chalta")
    if a.get("sql_rishte") and a.get("report"):
        kaaran.append("join aur report: PostgreSQL")
    khaali = a.get("khaali_ghante", 0)
    if a.get("latency_ms", 1000) < 30:
        return lo("three-tier", "cold start nahi chalega")
    if khaali >= 12 or a.get("jhatke"):
        return lo("serverless", f"{khaali} ghante khaali ya jhatke")
    if a.get("rps", 0) > 200:
        return lo("three-tier", "lagataar bheed, container sasta")
    return lo("serverless", "chhota hai, server mat paalo")
```

```python
from chuno import chuno

apps = {
    "portfolio": {"sirf_files": True},
    "school fees": {"rps": 5, "khaali_ghante": 18, "jhatke": True},
    "food delivery": {"rps": 900, "sql_rishte": True, "report": True},
    "video badlo": {"ek_kaam_minute": 90},
    "share bhaav": {"rps": 300, "latency_ms": 10}}
for naam, a in apps.items():
    n, k = chuno(a)
    print(f"{naam:<14}{n:<12}{'; '.join(k)}")
```

**Kharche ki shakal** alag hoti hai, number se zyada yeh samjho:

```python
def serverless(lakh): return lakh * 40                    # nakli daam
def three_tier(lakh): return 9000 + max(0, lakh - 500) * 6

for lakh in (1, 50, 200, 500, 2000):
    s, t = serverless(lakh), three_tier(lakh)
    print(f"{lakh:>5} lakh/mahina  serverless {s:>7,}  "
          f"three-tier {t:>7,}  {'<-' if s < t else '->'}")
```

**Ek hi code, do ghar.** Handler patla rakho, dhandha alag. Tab badalna aasaan:

```python
import json

def bill_banao(cheezein, daam):             # dhandha: AWS ka naam nahi
    return sum(daam[c] * n for c, n in cheezein.items())

DAAM = {"chai": 10, "samosa": 15}

def lambda_handler(event, context):         # ghar 1: Lambda
    b = json.loads(event["body"])
    return {"statusCode": 200,
            "body": json.dumps({"rupaye": bill_banao(b, DAAM)})}

async def app(scope, receive, send):        # ghar 2: ASGI (ECS)
    b = json.loads((await receive())["body"])
    d = json.dumps({"rupaye": bill_banao(b, DAAM)}).encode()
    await send({"type": "http.response.start", "status": 200,
                "headers": [(b"content-type", b"application/json")]})
    await send({"type": "http.response.body", "body": d})

b = json.dumps({"chai": 2, "samosa": 1})
print(lambda_handler({"body": b}, None)["body"])

import asyncio
async def dikhao():
    nikla = []
    async def lo(): return {"body": b.encode()}
    async def do(m): nikla.append(m)
    await app({"type": "http"}, lo, do)
    print(nikla[1]["body"].decode())
asyncio.run(dikhao())
```

### Line by line
- `chuno` mein niyam ka **kram** hi soch hai: pehle woh jo mumkin hi nahi (90 minute ka kaam), phir kharcha.
- Kharcha: kam traffic par serverless, bahut par container. Beech ka mod **tumhare** number par nikalta hai (Q24.2). Dono taraf insaan ka samay bhi jodo.
- `bill_banao` ko AWS ka pata nahi. Test turant, ghar badalna ek adapter.
- "Vendor lock-in" se darr kar sab khud mat banao. Jo badalna mushkil hai (data ka naksha, IAM), wahan socho.

**Kaise badhte hain:** 0 se 1000 user: ek naksha, sabse aasaan. Dheema hua: naapo, cache, index. Team badi: tab service baanto. Pehle din microservices, pehle din pachtava (DevOps Chapter 39-42).

**Certification.** Zaroori nahi, par ek raasta hai. Naam aur exam badalte hain, `aws.amazon.com/certification` dekho:

| Level | Naam | Is book ka hissa |
|---|---|---|
| Foundational | Cloud Practitioner, AI Practitioner | Part 1, Chapter 22, 24 |
| Associate | Solutions Architect | poori book, khaaskar 6-12, 23-26 |
| Associate | Developer | 3, 4, 9, 11, 13-17, 20, 21 |
| Associate | CloudOps Engineer | 5-7, 19-21, 24, 25 |
| Associate | Data Engineer, ML Engineer | 9-11, 22 aur ML book |
| Professional | Solutions Architect, DevOps Engineer, Generative AI Developer | iske baad, asli kaam ke saath |
| Specialty | Security | 3, 6, 17, 21 |

Exam zyada-tar kahani poochhta hai: "sabse **kam kharche** mein", "sabse **kam mehnat** mein", "sabse zyada **bharosa**". Woh shabd hi jawab chunta hai.

**Interview ka naksha:**

| Sawaal | Kya sunna chahte hain | Chapter |
|---|---|---|
| Private subnet ka server internet kaise jaye? | NAT, endpoint, kharcha | 6 |
| Role aur user mein farq? | thodi der ki chaabi | 3 |
| SQS message do baar aaye? | idempotent, visibility, DLQ | 13, 15 |
| DynamoDB ya RDS? | access pattern pehle | 10, 11 |
| Lambda dheema shuru hota hai? | cold start, memory, SnapStart | 13 |
| Region gir jaye? | RTO/RPO, **aur abhyaas** | 25 |
| Bill double ho gaya? | pehle naapo | 24 |

Har jawab mein: seedha jawab, ek kami, ek number, ek kahani jo tumne khud ki (is book ke projects!).

### Galti mat karna
- Naya service isliye lagana kyunki naya hai. Har service ek cheez hai jo raat ko toot sakti hai.
- Diagram mein sirf dabbe. Teer par likho: kya jaata hai, kitna, toota to kya.
- Interview mein "it depends" par rukna. "Agar X to A, agar Y to B, yahan main A lunga kyunki..."

### Yaad rakho
Files: static. Lagataar app aur SQL: three-tier. Jhatke aur chhote kaam: serverless. Dhandhe ka code ghar se alag.

### Practice
Q26.1 Naksha chuno aur 5 service likho: (a) wedding invitation site, (b) hospital ka appointment, (c) IoT meter jo har minute number bhejte hain.
Q26.2 `chuno` ko test karo: 3 pytest, jisme ek hadd (`khaali_ghante` 12 aur 11) ka ho.
Q26.3 Upar ke nakli kharche se woh lakh nikaalo jahan three-tier sasta hone lagta hai.
Q26.4 "Ek chhota Lambda, ek chhoti table" se shuru hui app ab 40 Lambda hai, koi nahi jaanta kaun kise bulata hai. Teen sudhaar.
Q26.5 Interview: "Photo sharing app banao, 10 lakh user." 6 line mein jawab: sawaal, naksha, data, kharcha, kya tootega, kaise naapoge.

## Revision Test 6

R6.1 Chhe khambhe bina dekhe likho, har ek ka ek sawaal.
R6.2 RPO 5 minute, RTO 4 ghante. Kaunsa tareeka, aur roz ka backup kyun kaafi nahi?
R6.3 NAT ka bill 5 guna. Teen kaaran aur jaanch.
R6.4 Savings Plan se pehle kaunse do kaam?
R6.5 Replication hai, phir backup kyun?
R6.6 Yeh JSON log lines ki list se har route ka p95 aur error % nikaalne wala 12 line ka code likho.
R6.7 Serverless kab mehnga padta hai?
R6.8 Naye developer ko 5 line mein samjhao: hamare account mein pehle din kya chalu hona chahiye?

## Project 6 (Final): Sahayak ko AWS par

**Goal:** AI Agents book ke Project 16 ka chashma dukaan wala support agent, ab AWS par: API Gateway, Lambda, DynamoDB, S3, SQS, Secrets Manager, alarms. Sab Terraform se, tests moto par, CI ke saath. Yeh poori book ek project mein hai.

**Kaise dikhega:**

```text
user -> HTTP API (JWT) -> Lambda api -> agent loop -> Bedrock ya nakli
                             |-> S3 (policy ke kaagaz)
                             |-> DynamoDB (order, chat, quota, maang)
                             \-> SQS -> Lambda worker -> payment
                                  \-> DLQ -> alarm

Riya : Refund kitne din mein?       -> Refund 7 din tak... [refund-1]
Riya : Order 1 ka refund chahiye    -> Maang bhej di. Insaan dekhega.
Riya : Order 2 kahan hai?           -> Order nahi mila. (Aman ka hai)
Staff: maang par haan               -> queue -> worker -> paisa ek hi baar
```

**Niyam:**

- User token ke `sub` se. Model ke bheje args mein user ho to **error**.
- Agent sirf refund **maang** sakta hai. Haan staff group deta hai. Do baar haan, do baar message: paisa ek baar.
- Policy ka jawab asli source ke saath, warna "Pakka nahi pata".
- Chakkar ki had, roz ki quota. Log mein sawaal ka text nahi.
- Nakli model default. `MODEL` env se Bedrock. Model ki koi key nahi: IAM role.
- Payment ki key Secrets Manager mein, Terraform state mein nahi.
- Har Lambda ka apna role, sirf apni cheez.

**Steps:**

1. `store.py`: table ka naksha, shart wali likhai. Pehle do baar haan ka test.
2. `kb.py` aur `tools.py`: kaagaz S3 se, args ki jaanch.
3. `model.py`: nakli aur Bedrock, ek hi shakal. `agent.py`: loop aur had.
4. `api.py` aur `worker.py`: handler patle.
5. Tests `mock_aws` par, Bedrock Stubber se.
6. `infra/`: Terraform. validate, plan, apply (moto par), destroy.
7. Smoke test: Terraform ke bante hue naamon par poora safar.
8. `deploy.yml` aur actionlint. README: kharcha, had, kaise band karein.

**Asli AWS par le jaana ho to:** Chapter 2 ka budget pehle, Bedrock ka AI cost budget bhi. Alag khaali account. `plan` padho. Kaam ke baad `destroy`, aur agle din bill dekho. Quota chhoti rakho: public API par koi bhi tumhare paise se model bula sakta hai.

**Extra challenge:** Jawab ko tukdon mein bhejo (Lambda response streaming). AgentCore Runtime par wahi `agent.py` chalao. BM25 ki jagah S3 Vectors.

## AWS Dictionary

Ek shabd, ek line. Number us chapter ka jahan poori baat hai.

| Shabd | Seedha matlab | Ch |
|---|---|---|
| Access key | lambi chaabi, code mein kabhi nahi | 3 |
| ACM | HTTPS ke muft certificate | 8 |
| Alarm | metric had paar kare to batao | 21 |
| Alias (Lambda) | version par lagi parchi, jaise `live` | 13 |
| ALB | HTTP samajhne wala load balancer | 7 |
| AMI | server ki taiyaar photo | 5 |
| API Gateway | API ka gate: pass, had, raasta | 14 |
| ARN | AWS ki har cheez ka poora pata | 3 |
| ASG | server ginti khud badhane-ghatane wala | 7 |
| Athena | S3 ki files par SQL | 9 |
| Aurora | AWS ka apna SQL engine | 10 |
| AZ | region ke andar alag data center ka samuh | 1 |
| Bedrock | kai AI model, ek AWS API | 22 |
| Block Public Access | bucket ko khulne se rokne wala taala | 9 |
| Bucket | S3 ka godown | 9 |
| Budget | kharche ki had par email | 2 |
| CDK | Python/TypeScript se infra | 19 |
| CloudFormation | AWS ka apna YAML infra | 19 |
| CloudFront | duniya bhar mein cache | 8 |
| CloudTrail | kisne kaunsi API bulayi | 21 |
| CloudWatch | log, metric, alarm ka ghar | 21 |
| Cognito | login aur tokens | 17 |
| Cold start | Lambda ka pehli baar ka intezaar | 13 |
| Concurrency | ek saath kitne Lambda | 13 |
| Conditional write | likho, par agar... | 11 |
| Config | kya badla, niyam ke hisaab se hai? | 21 |
| Cost Explorer | bill ka graph | 24 |
| DLQ | baar-baar fail message ka alag dibba | 15 |
| Drift | naksha aur asliyat mein farq | 19 |
| DynamoDB | key se chalne wala NoSQL | 11 |
| EBS | EC2 ki disk, ek AZ mein | 12 |
| EC2 | kiraye ka server | 5 |
| ECR | container images ka godown | 18 |
| ECS | containers ka manager | 18 |
| EFS | baanta hua folder | 12 |
| Egress | bahar jaata data, uska bill | 24 |
| EKS | AWS ka Kubernetes | 18 |
| ElastiCache | Valkey/Redis sambhala hua | 12 |
| EMF | log line jo metric bhi hai | 21 |
| EventBridge | khabar dekh kar baantne wali bus | 15 |
| Execution role | ECS ka role: image, log, secret | 18 |
| Fan-out | ek khabar, kai queue | 15 |
| Fargate | bina server ke container | 18 |
| FIFO queue | kram pakka | 15 |
| GSI | table ki doosri key | 11 |
| Graviton | AWS ka ARM chip, aksar sasta | 5 |
| GuardDuty | log mein chor dhoondhne wala | 21 |
| Guardrails | AI ke andar-bahar ki chhanni | 22 |
| IAM | kaun kya kar sakta hai | 3 |
| Idempotent | do baar chalao, asar ek baar | 13 |
| Inference profile | model ka pata, region ke saath | 22 |
| KMS | taale ki chaabiyon ki factory | 17 |
| Lambda | ghatna par chalne wala function | 13 |
| Lifecycle | purani file khud sasti jagah ya mitao | 9 |
| moto | is book ka nakli AWS | 1 |
| Multi-AZ | doosre AZ mein judwa | 10 |
| NAT Gateway | private subnet ka bahar ka raasta, mehnga | 6 |
| NLB | TCP level ka load balancer | 7 |
| OAC | sirf CloudFront bucket padhe | 8 |
| OIDC | GitHub ko bina key ka role | 20 |
| Partition key | item kis khaane mein | 11 |
| Pilot light | DR: data chalu, machine band | 25 |
| Policy | ijaazat ka JSON | 3 |
| Presigned URL | thodi der ka file link | 9 |
| RDS | sambhala hua SQL | 10 |
| Read replica | padhne ka bojh baantne wali copy | 10 |
| Region | duniya mein AWS ki jagah | 1 |
| Role | thodi der ka badge | 3 |
| Route 53 | DNS | 8 |
| Route table | subnet ka raasta | 6 |
| RPO / RTO | kitna data / kitni der khona chalega | 25 |
| S3 | files ka anant godown | 9 |
| SAM | serverless ka chhota YAML | 19 |
| Savings Plan | pakke vaade par chhoot | 24 |
| Secrets Manager | secret ki tijori, khud badalti | 17 |
| Security group | server ka taala, stateful | 6 |
| SNS | ek khabar, sabko | 15 |
| Spot | sasti machine jo chheeni ja sakti hai | 5 |
| SQS | kaam ka dibba | 15 |
| SSM Session Manager | bina SSH port ke andar jana | 5 |
| Step Functions | kai kadam wale kaam ka manager | 16 |
| STS | thodi der ki chaabi deta hai | 3 |
| Subnet | VPC ki galli, ek AZ mein | 6 |
| Task definition | container ki parchi | 18 |
| Task role | tumhare code ka role | 18 |
| Throttling | "dheere", 429 | 4 |
| TTL | is samay ke baad khud mit jao | 11 |
| Valkey | Redis ka khula bhai | 12 |
| Vault Lock | backup jise admin bhi na mitaye | 12 |
| Visibility timeout | uthaya message kitni der chhupa | 15 |
| VPC | cloud mein tumhari society | 6 |
| VPC endpoint | AWS service ka andar ka darwaza | 6 |
| WAF | bure request ki chhanni | 8 |
| Warm standby | DR: chhota sa sab chalu | 25 |
| X-Ray | request ka safar dekhna | 21 |

## Aage kya?

Shabash! Root user ke taale se shuru kiya tha. Ab tumne ek AI agent ko queue, secret, alarm aur pipeline ke saath khada kar diya, aur ek paisa kharch nahi kiya. Aage:

1. **Project 6 ko apna banao.** Apne sheher ki dukaan ke kaagaz lagao. GitHub par daalo, README mein naksha, kharche ka andaaza, aur "yeh kahan tootega" likho.
2. **Asli account, ek din.** Budget lagao, chhoti cheez chalao (S3 + CloudFront), usi din `destroy`, agle din bill dekho. Woh bill padhna is book ka aakhri sabak hai.
3. **Ek game day.** Dost bole "database gaya". Ghadi chalao. Jo na mila, wahi likho.
4. **Certification**, agar naukri ke liye chahiye: Solutions Architect Associate. Pehle projects, phir exam.
5. **Taaza raho.** Is book mein hi dekha: App Runner aur purane Bedrock Agents naye logon ke liye band, X-Ray SDK ki jagah OpenTelemetry. Naya naam dekho to 3 sawaal: yeh kis purani cheez ki jagah hai? khaali baitha to paisa leta hai? toota to kya hoga?

**Is library ki aur books**:

- **Python**, **FastAPI**: neev aur API.
- **Java**, **Spring Boot**: badi companies ka backend.
- **JavaScript + TypeScript**, **Node**, **React**: website aur uska backend.
- **Databases**: index, transaction, dheemi query.
- **AI Agents**, **ML**: is project ka dimaag, aur apne model.
- **AWS**: yahi book.
- **DevOps**: Git, Docker, Kubernetes, Terraform, monitoring gehraai mein.
- **DSA**: interview aur tez soch.

Cloud bas doosre ka computer hai. Dadi ko itna samjha diya, to tum taiyaar ho.
