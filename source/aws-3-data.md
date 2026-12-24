# Part 3: Data

## 9. S3: anant godown

### Kahani
Station par saamaan ghar hai. Tum peti dete ho, parchi milti hai, peti safe. Peti ke andar kya hai, unhe matlab nahi. Bheed ho to bhi jagah khatam nahi hoti. Kabhi-kabhi dost ko peti leni hoti hai: tum use ek **ek ghante wali parchi** dete ho, apna ticket nahi. Aur purana saamaan tahkhane mein bhej do to kiraya kam, par nikaalne mein der.

### Matlab kya hai
- **S3** (Simple Storage Service) = files ka godown. **Bucket** = godown, **object** = ek file aur uski jaankari, **key** = uska poora naam (`bill/2026/1.pdf`). Folder sach mein hote nahi, `/` bas naam ka hissa hai.
- Ek object 50 TB tak. Ek baar mein (`PUT`) 5 GB tak, usse bada **multipart** (tukdon mein). SDK ka `upload_file` yeh khud karta hai.
- **Block Public Access** = bada taala jo galti se bhi bucket ko duniya ke liye nahi khulne deta. Naye buckets par chalu rehta hai. Band mat karo.
- **Presigned URL** = thodi der ka link jisse koi ek object le ya daal sake, bina AWS login.
- **Versioning** = har badlaav purana bhi rakhta hai. Mitane par sirf ek **delete marker** lagta hai.
- **Lifecycle** = "30 din baad saste kamre mein, 1 saal baad mita do".
- **Encryption** = har nayi file apne aap taale mein (SSE-S3). Chaabi khud sambhalni ho to **SSE-KMS** (Chapter 17).
- **Event** = file aayi to khabar: SQS, SNS, Lambda ya EventBridge ko.

**Storage classes** (docs ke hisaab se, daam pricing page par):

| Class | Kab | Kam se kam kitne din ka paisa |
|---|---|---|
| Standard | roz use | koi had nahi |
| Intelligent-Tiering | pata nahi kitna use hoga | koi had nahi, par ginti ki chhoti fees |
| Standard-IA | mahine mein ek baar | 30 din, aur nikaalne ki fees |
| One Zone-IA | dobara ban sakta hai | 30 din, sirf ek AZ |
| Glacier Instant Retrieval | teen mahine mein ek baar, par turant chahiye | 90 din |
| Glacier Flexible | backup, minute se ghante ruk sakte ho | 90 din |
| Glacier Deep Archive | kanooni record, 12 ghante tak | 180 din |

### Code
```python file=godown.py
import nakli
import boto3

s3 = boto3.client("s3")
BUCKET = "riya-dukaan-files"

def banao():
    s3.create_bucket(Bucket=BUCKET, CreateBucketConfiguration={
        "LocationConstraint": "ap-south-1"})
    s3.put_public_access_block(
        Bucket=BUCKET, PublicAccessBlockConfiguration=dict.fromkeys(
            ("BlockPublicAcls", "IgnorePublicAcls",
             "BlockPublicPolicy", "RestrictPublicBuckets"), True))
    s3.put_bucket_versioning(
        Bucket=BUCKET, VersioningConfiguration={"Status": "Enabled"})
    s3.put_bucket_lifecycle_configuration(
        Bucket=BUCKET, LifecycleConfiguration={"Rules": [
            {"ID": "bill", "Status": "Enabled",
             "Filter": {"Prefix": "bill/"}, "Transitions": [
                 {"Days": 30, "StorageClass": "STANDARD_IA"},
                 {"Days": 180, "StorageClass": "GLACIER"}]},
            {"ID": "kachra", "Status": "Enabled",
             "Filter": {"Prefix": ""},
             "NoncurrentVersionExpiration": {"NoncurrentDays": 30},
             "AbortIncompleteMultipartUpload": {
                 "DaysAfterInitiation": 7}}]})
```

**Purana wapas lao, aur kisi ka likha mat mitao:**

```python
from botocore.exceptions import ClientError
from godown import BUCKET, banao, s3

banao()
for daam in (b"chai 10", b"chai 12"):
    s3.put_object(Bucket=BUCKET, Key="menu.txt", Body=daam)
s3.delete_object(Bucket=BUCKET, Key="menu.txt")          # galti se!

v = s3.list_object_versions(Bucket=BUCKET, Prefix="menu.txt")
print("versions:", len(v["Versions"]),
      "| delete marker:", len(v["DeleteMarkers"]))
s3.delete_object(Bucket=BUCKET, Key="menu.txt",
                 VersionId=v["DeleteMarkers"][0]["VersionId"])
r = s3.get_object(Bucket=BUCKET, Key="menu.txt")
print("wapas:", r["Body"].read().decode())

# sirf tab likho jab pehle se na ho
try:
    s3.put_object(Bucket=BUCKET, Key="menu.txt", Body=b"x",
                  IfNoneMatch="*")
except ClientError as e:
    print("pehle se hai:", e.response["Error"]["Code"])

# sirf tab badlo jab maine jo padha tha, wahi abhi bhi ho
s3.put_object(Bucket=BUCKET, Key="menu.txt", Body=b"chai 15",
              IfMatch=r["ETag"])
try:
    s3.put_object(Bucket=BUCKET, Key="menu.txt", Body=b"chai 9",
                  IfMatch=r["ETag"])
except ClientError as e:
    print("beech mein badal gaya:", e.response["Error"]["Code"])
```

**Presigned URL.** File tumhare server se guzre bina seedha S3 se jaati-aati hai:

```python
import requests
from godown import BUCKET, s3

link = s3.generate_presigned_url(
    "get_object", ExpiresIn=600,
    Params={"Bucket": BUCKET, "Key": "menu.txt"})
bina = link.split("?")[0]
print("link ke saath:", requests.get(link).text)
print("bina sign ke :", requests.get(bina).status_code)
print("umar:", [x for x in link.split("&") if "Expires" in x])

# upload: size aur type ki had ke saath
form = s3.generate_presigned_post(
    BUCKET, "aaya/riya/1.jpg", ExpiresIn=300,
    Fields={"Content-Type": "image/jpeg"},
    Conditions=[["content-length-range", 1, 2_000_000],
                {"Content-Type": "image/jpeg"}])
r = requests.post(form["url"], data=form["fields"],
                  files={"file": b"photo ke bytes"})
print("upload:", r.status_code)
```

**Event.** Photo aayi to queue mein parchi:

```python
import json
from urllib.parse import unquote_plus
import boto3
from godown import BUCKET, s3

sqs = boto3.client("sqs")
q = sqs.create_queue(QueueName="nayi-photo")["QueueUrl"]
s3.put_bucket_notification_configuration(
    Bucket=BUCKET, NotificationConfiguration={"QueueConfigurations": [{
        "QueueArn": "arn:aws:sqs:ap-south-1:123456789012:nayi-photo",
        "Events": ["s3:ObjectCreated:*"],
        "Filter": {"Key": {"FilterRules": [
            {"Name": "prefix", "Value": "aaya/"}]}}}]})
s3.put_object(Bucket=BUCKET, Key="aaya/riya/meri photo.jpg", Body=b"123")
s3.put_object(Bucket=BUCKET, Key="chhoti/1.jpg", Body=b"1")

r = sqs.receive_message(QueueUrl=q, MaxNumberOfMessages=10)
for m in r["Messages"]:
    body = json.loads(m["Body"])
    if "Records" not in body:
        print("jaanch wala message:", body["Event"])
        continue
    o = body["Records"][0]["s3"]["object"]
    print("kachcha:", o["key"])
    print("sahi   :", unquote_plus(o["key"]), o["size"], "bytes")
```

### Line by line
- Mitane ke baad bhi 2 versions the. Delete marker hataya to file wapas. Par versioning ka matlab purani copies ka bhi **paisa**. Isliye `NoncurrentVersionExpiration` saath mein.
- `AbortIncompleteMultipartUpload`: adhoore bade uploads dikhte nahi par paisa khaate hain. Yeh niyam har bucket mein lagao.
- `IfNoneMatch="*"` aur `IfMatch` = **conditional write**. Do server ek saath likhein to ek hi jeetega. Dono fail `PreconditionFailed` hue.
- Bina sign ke link par 403. Bucket band hai, par link wale ko mil gaya.
- Link banane wale ki ijaazat hi link ki ijaazat hai. Role se banaya to role ki chaabi khatam hote hi link bhi khatam, chahe `ExpiresIn` lamba ho. Zyada se zyada 7 din.
- **Moto umar nahi jaanchta**: purana link yahan chalta rahega. Asli S3 `Request has expired` dega. Policy ki size wali had bhi asli par ek baar jaanch lo.
- Event mein key `+` aur `%2F` ke saath aayi. `unquote_plus` bhoole to space wali har file par `NoSuchKey`. Bahut purani, bahut aam galti.
- Filter `aaya/` ne `chhoti/` ko chhod diya. Agar photo chhoti karke **usi** prefix mein rakhte, to nayi file nayi event deti, woh phir nayi file... Yeh anant chakkar bill ko udata hai. Alag prefix ya alag bucket rakho.
- Event **kam se kam ek baar** aati hai: kabhi do baar, kabhi ulte kram mein. Isliye kaam idempotent (Chapter 13).

S3 mein likhne ke turant baad padhna sahi (nayi) cheez deta hai. Purane blog "eventual consistency" kehte hain, woh ab sach nahi.

**Bucket ka naam** sab AWS accounts mein anokha hona chahiye. Kisi ne `riya` le liya to tumhe nahi milega. 2026 se **account regional namespace** ka raasta bhi hai: naam sirf tumhare account aur region ka. Naye bucket ke liye docs yahi achha maante hain.

### Galti mat karna
- "File dikh nahi rahi" to bucket public kar dena. Presigned URL ya CloudFront lagao.
- User ki bheji file ka naam seedha key banana. Naam khud do: `aaya/{user}/{uuid}.jpg`. Upload hone ke baad size aur type phir se jaancho.
- Lakhon chhoti files ko Glacier mein bhejna. IA aur Glacier Instant mein 128 KB se chhoti file ka paisa bhi 128 KB ka lagta hai, aur bhejne ka bhi har file par kharcha hai.
- Policy mein HTTP khula rakhna. `aws:SecureTransport: false` par Deny laga do.
- S3 ko database samajhna. "Riya ke sabse naye 10" jaisa sawaal S3 se nahi, uski list DynamoDB ya PostgreSQL mein rakho.

### Yaad rakho
Bucket band, link thodi der ka, versioning ke saath lifecycle. Event do baar aa sakti hai, key ko kholna mat bhoolo.

### Practice
Q9.1 Function `purana(key, n)` likho jo kisi file ka n version peeche wala text de. (0 = abhi wala)
Q9.2 Storage class chuno: (a) website ki photo, (b) 7 saal ka GST record, (c) roz ka database backup, 30 din rakhna, (d) user ki purani photos, kabhi-kabhi turant dekhte hain.
Q9.3 Bucket policy likho jo `http` (bina TLS) ki har request mana kare. Lagao aur padh kar dikhao.
Q9.4 Do worker ek saath `ginti.json` badhate hain. `IfMatch` se `badhao()` likho jo haar kar dobara koshish kare.
Q9.5 Bucket mein versioning hai, 100 GB dikhta hai, bill 900 GB ka hai. Kya hua? Do ilaaj.

## 10. RDS aur Aurora: database ka hostel

### Kahani
Ghar mein gaay paalna: chaara, dawai, raat ko beemar, sab tum. Ya dairy se doodh lagwa lo: gaay unki, doodh tumhara. RDS database ki dairy hai. Aur dairy wale ne ek judwa gaay doosre gaon mein bhi rakhi hai, jo tabhi dikhti hai jab pehli beemar ho.

### Matlab kya hai
- **RDS** = AWS ka sambhala hua SQL database: machine, disk, patch, backup unka. **Engine** = PostgreSQL, MySQL, MariaDB, Oracle, SQL Server, Db2.
- **Aurora** = AWS ka apna engine, PostgreSQL aur MySQL jaisa bolta hai. Disk apne aap badhti hai, data teen AZ mein. **Aurora serverless** khud chhota-bada hota hai, aur khaali rahe to 0 tak ruk bhi sakta hai.
- **Multi-AZ** = doosre AZ mein judwa copy. Har commit dono jagah (synchronous). Pehla mara to doosra apne aap. **Bachne ke liye.**
- **Read replica** = alag copy, thodi der peeche (asynchronous). **Padhne ka bojh baantne ke liye.**
- **Automated backup** = 0 se 35 din tak. Usme se kisi bhi second par (**point-in-time restore**), lagbhag 5 minute pehle tak. Restore hamesha **naya** database banata hai.
- **Parameter group** = database ki settings ki file. **Subnet group** = kaunse private subnets mein rahega.
- **RDS Proxy** = beech ka pool. Hazaar Lambda, 50 connection.

| | Multi-AZ | Read replica |
|---|---|---|
| Kis liye | zinda rehna | tez padhna |
| Copy | saath-saath | thodi peeche |
| Padh sakte ho? | nahi (do standby wale **cluster** roop mein haan) | haan |
| Pehla mara to | khud badalta hai | tumhe promote karna padta hai |

### Code
Database maango. Password khud mat banao, RDS se kaho Secrets Manager mein rakhe:

```python
import nakli
import boto3
from botocore.exceptions import ClientError

rds = boto3.client("rds")
rds.create_db_parameter_group(
    DBParameterGroupName="dukaan-pg", Description="dheemi query likho",
    DBParameterGroupFamily="postgres18")
rds.modify_db_parameter_group(
    DBParameterGroupName="dukaan-pg", Parameters=[{
        "ParameterName": "log_min_duration_statement",
        "ParameterValue": "500", "ApplyMethod": "immediate"}])
d = rds.create_db_instance(
    DBInstanceIdentifier="dukaan", Engine="postgres",
    DBInstanceClass="db.t4g.small", AllocatedStorage=20,
    MaxAllocatedStorage=100, StorageType="gp3", StorageEncrypted=True,
    MasterUsername="malik", ManageMasterUserPassword=True,
    MultiAZ=True, BackupRetentionPeriod=14, PubliclyAccessible=False,
    DBParameterGroupName="dukaan-pg", DeletionProtection=True,
    Tags=[{"Key": "project", "Value": "practice"}])["DBInstance"]
print("Multi-AZ:", d["MultiAZ"], "| backup:", d["BackupRetentionPeriod"],
      "din | bahar se:", d["PubliclyAccessible"])

r = rds.create_db_instance_read_replica(
    DBInstanceIdentifier="dukaan-padhna",
    SourceDBInstanceIdentifier="dukaan")["DBInstance"]
print("replica kiska:", r["ReadReplicaSourceDBInstanceIdentifier"])

try:
    rds.delete_db_instance(DBInstanceIdentifier="dukaan",
                           SkipFinalSnapshot=True)
except ClientError as e:
    print("mitana mana:", e.response["Error"]["Code"])
```

Moto ka RDS sirf kagaz par hai. App se judna **asli PostgreSQL** par dekhte hain, jo isi computer par chal raha hai. Yahi code RDS par chalega, sirf pata badlega:

```python file=db.py
import os
import random
import time
import psycopg
from psycopg_pool import ConnectionPool

pool = ConnectionPool(
    os.environ["DATABASE_URL"], min_size=1, max_size=5, open=True,
    timeout=5, max_lifetime=1800,
    check=ConnectionPool.check_connection)   # mara hua connection mat do

def chalao(kaam, koshish=5, ruko=0.2):
    """Failover ke waqt connection tootta hai. Naya lekar dobara."""
    for n in range(1, koshish + 1):
        try:
            with pool.connection() as c:      # commit ya rollback khud
                return kaam(c)
        except psycopg.OperationalError:
            if n == koshish:
                raise
            print(f"  connection toota, koshish {n}")
            time.sleep(random.uniform(0, ruko * 2 ** n))
```

```python
import psycopg
from db import chalao, pool

chalao(lambda c: c.execute(
    "CREATE TABLE orders (id int PRIMARY KEY, rupaye int)"))
chalao(lambda c: c.execute("INSERT INTO orders VALUES (1, 80)"))

baar = 0
def toota_hua(c):
    global baar
    baar += 1
    if baar < 3:                    # failover jaisa: server ne kaat diya
        c.execute("SELECT pg_terminate_backend(pg_backend_pid())")
    return c.execute("SELECT sum(rupaye) FROM orders").fetchone()[0]

print("jawab:", chalao(toota_hua), "| koshish:", baar)
pool.close()
```

Pool ka ganit phir aa gaya, is baar Lambda ke saath:

```python
def connections(servers, pool): return servers * pool

HAD = 200                         # is database ki max_connections (maan lo)
for naam, n in [("4 server x pool 10", connections(4, 10)),
                ("ASG max 20 x pool 10", connections(20, 10)),
                ("500 Lambda x 1", connections(500, 1))]:
    print(f"{naam:<22}{n:>4}", "ok" if n < HAD * 0.8 else "KHATRA")
```

IAM se login: password ki jagah 15 minute ka token:

```python
import nakli
import boto3

token = boto3.client("rds").generate_db_auth_token(
    DBHostname="dukaan.abc.ap-south-1.rds.amazonaws.com", Port=5432,
    DBUsername="app")
print(token.split("&X-Amz-Date")[0][:74])
print("umar second mein:", token.split("X-Amz-Expires=")[1].split("&")[0])
```

### Line by line
- `ManageMasterUserPassword=True`: password RDS banata hai, Secrets Manager mein rakhta hai, khud badalta hai. Code ya Terraform mein password nahi.
- `MaxAllocatedStorage`: disk bharne lage to 100 GB tak khud badhegi. Disk **chhoti nahi** ki ja sakti. Bhar gayi disk wala database ruk jata hai.
- `DeletionProtection` ne galat `delete` rok diya. Production mein hamesha.
- `log_min_duration_statement=500`: aadhe second se dheemi query log mein. Default parameter group badla nahi ja sakta, isliye pehle din apna banao.
- Failover mein database ka **naam wahi** rehta hai, uske peeche ka IP badalta hai. Docs: normal Multi-AZ mein 60 se 120 second. App ko bas dobara judna aana chahiye. Hamare code ne do baar toota connection jhela aur teesri baar jawab diya.
- Dobara koshish sirf us kaam par jo do baar chalne se kharab na ho. `INSERT` commit ho kar jawab kho sakta hai. Isliye id pehle se banao, ya `ON CONFLICT DO NOTHING`.
- 500 Lambda ke 500 connection. Lambda ke saath RDS Proxy, ya DynamoDB socho.
- RDS se hamesha TLS par judo: `sslmode=verify-full` aur AWS ka CA bundle.

**Kaunsa?** Chhoti-beech ki app: RDS PostgreSQL. Bahut read, tez failover, bada data: Aurora. Kabhi-kabhi chalne wali: Aurora serverless, 0 tak rukne ke saath (jagne mein thodi der lagti hai, aur koi connection khula raha to rukega hi nahi). Kai region mein likhna: DynamoDB global tables ya Aurora DSQL docs mein dekho.

**Kharcha kahan chhupa hai:**

- Database **24 ghante** chalta hai, chahe raat ko koi na ho. Stop kar sakte ho, par RDS 7 din baad use khud chalu kar deta hai.
- Multi-AZ mein do machine ka paisa. Har replica ek aur.
- **Extended Support**: purana major version, jiski umar khatam, us par alag paisa apne aap lagta hai. Version samay par badhao.
- Hamesha chalne wale ke liye Database Savings Plans ya reserved instances.

**Safai:** `DeletionProtection` band karo, replica pehle mitao, phir database. Final snapshot ka bhi paisa hai.

### Galti mat karna
- "Multi-AZ hai to backup kyun?" Kisi ne `DELETE FROM users` chalaya to woh judwa par bhi usi pal chala. Judwa machine ke liye hai, galti ke liye backup.
- Backup hai par kabhi restore nahi kiya. Har kuch mahine nayi jagah restore karke dekho, aur samay likho (Chapter 25).
- Replica se turant padhna jo abhi likha. Lag ki wajah se user bolega "mera order gayab". Apna likha primary se padho.
- App ko master user dena. Alag user banao, sirf zaroori ijaazat.
- Laptop se jodne ke liye `PubliclyAccessible=True`. SSM port forwarding hai na.

### Yaad rakho
Multi-AZ zinda rakhta hai, replica tez karta hai, backup galti se bachata hai. Teeno alag kaam. App dobara judna jaane.

### Practice
Q10.1 Kaunsa ilaaj: (a) report ki query se app dheemi, (b) AZ band ho gaya, (c) intern ne table mita di, (d) 800 Lambda jud rahe hain.
Q10.2 Function `url_chuno(likhna, abhi_likha)` likho jo primary ya replica ka pata de. Likhne ke 5 second baad tak us user ko primary mile.
Q10.3 `chalao` mein `UniqueViolation` par bhi retry karna chahiye? Kaaran likho aur chala kar dikhao.
Q10.4 10:42 par galat `UPDATE` chala, 10:50 par pata chala. Point-in-time restore ke poore kadam likho, app chalu rakhte hue.
Q10.5 RDS, Aurora, ya EC2 par khud ka PostgreSQL: kab kya? Ek-ek line.

## 11. DynamoDB: khaane-khaane wali almari

### Kahani
Post office mein khaanon ki deewar hai. Har khaane par ek naam. Riya ki chitthi seedha Riya ke khaane mein, tareekh ke kram se. "Riya ki is mahine ki chitthiyan" ek pal mein mil jaati hain. Par "sab log jinhe laal lifafa aaya" poochho to **har khaana** kholna padega. DynamoDB mein pehle socho kya poochhoge, phir khaane banao.

### Matlab kya hai
- **DynamoDB** = AWS ka NoSQL database. Server nahi, connection pool nahi, bahut bade scale par bhi ek jaisi tezi.
- **Item** = ek row, 400 KB tak. **Attribute** = khaana. Har item ke khaane alag ho sakte hain.
- **Partition key (PK)** = kaunse khaane mein. Isi se machine tay hoti hai.
- **Sort key (SK)** = khaane ke andar kis kram mein.
- **Query** = ek PK, SK ka hissa. Tez. **Scan** = poori almari. Dheema aur mehnga.
- **Access pattern** = app kya-kya poochhegi. Design **isi se** shuru hota hai.
- **GSI** (Global Secondary Index) = wahi data, doosri key se saja hua. Thoda peeche rehta hai. Ab GSI ki key 4 PK aur 4 SK attributes tak jod kar ban sakti hai.
- **Condition** = "likho, par sirf agar...". Do log ek saath aayein to bachata hai.
- **TTL** = is samay ke baad khud mit jao. Muft. Par **turant nahi**: kuch din tak lag sakte hain.
- **Stream** = har badlaav ki khabar, kram se, 24 ghante tak. Lambda isse judta hai.

### Code
**Kadam 1: sawaal likho.** Mithai ki dukaan ki app:

| Sawaal | Kaise milega |
|---|---|
| Riya ki jaankari | PK `USER#riya`, SK `PROFILE` |
| Riya ke orders, naye pehle | PK `USER#riya`, SK `ORDER#` se shuru |
| Ek order | PK `USER#riya`, SK `ORDER#2026-01-05#o3` |
| Sab `naya` halat wale orders | GSI `halat-index` |

Alag cheezein (user, order) ek hi table mein: yahi **single-table design** hai. Ek hi Query mein user aur uske orders saath aa jaate hain.

```python file=almari.py
import nakli
import boto3
from boto3.dynamodb.conditions import Attr, Key

ddb = boto3.resource("dynamodb")

def banao():
    t = ddb.create_table(
        TableName="mithai", BillingMode="PAY_PER_REQUEST",
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"},
                   {"AttributeName": "sk", "KeyType": "RANGE"}],
        AttributeDefinitions=[
            {"AttributeName": n, "AttributeType": "S"}
            for n in ("pk", "sk", "halat", "din")],
        GlobalSecondaryIndexes=[{
            "IndexName": "halat-index",
            "KeySchema": [{"AttributeName": "halat", "KeyType": "HASH"},
                          {"AttributeName": "din", "KeyType": "RANGE"}],
            "Projection": {"ProjectionType": "ALL"}}],
        StreamSpecification={"StreamEnabled": True,
                             "StreamViewType": "NEW_AND_OLD_IMAGES"})
    t.wait_until_exists()
    return t

def order(user, din, oid, rupaye, halat="naya"):
    return {"pk": f"USER#{user}", "sk": f"ORDER#{din}#{oid}",
            "din": din, "rupaye": rupaye, "halat": halat}

table = ddb.Table("mithai")
```

```python
from almari import Attr, Key, banao, order, table

banao()
with table.batch_writer() as b:
    b.put_item({"pk": "USER#riya", "sk": "PROFILE", "naam": "Riya",
                "shehar": "Jaipur"})
    b.put_item(order("riya", "2026-01-05", "o3", 250))
    b.put_item(order("riya", "2026-01-02", "o1", 80, "pahuncha"))
    b.put_item(order("riya", "2026-02-01", "o9", 500))
    b.put_item(order("aman", "2026-01-03", "o2", 120))

def dikhao(r):
    return [f"{i['sk']} {i.get('rupaye', '')}" for i in r["Items"]]

r = table.query(KeyConditionExpression=Key("pk").eq("USER#riya")
                & Key("sk").begins_with("ORDER#2026-01"),
                ScanIndexForward=False)
print("Riya ka January :", dikhao(r))
r = table.query(IndexName="halat-index",
                KeyConditionExpression=Key("halat").eq("naya"))
print("sab naye        :", dikhao(r))
r = table.query(KeyConditionExpression=Key("pk").eq("USER#riya"))
print("Riya, ek baar mein:", len(r["Items"]), "items")

# Filter ka dhokha: padha sab, diya kam. Paisa padhne ka lagta hai
r = table.scan(FilterExpression=Attr("shehar").eq("Jaipur"))
print("scan: padhe", r["ScannedCount"], "diye", r["Count"])
```

**Do log, ek laddu.** Condition ke saath stock ghatana, aur order usi waqt banana:

```python
from botocore.exceptions import ClientError
from almari import order, table

table.put_item(Item={"pk": "CHEEZ#laddu", "sk": "STOCK", "bacha": 1})
client = table.meta.client

def khareedo(user, oid):
    try:
        client.transact_write_items(TransactItems=[
            {"Update": {
                "TableName": "mithai",
                "Key": {"pk": "CHEEZ#laddu", "sk": "STOCK"},
                "UpdateExpression": "SET bacha = bacha - :ek",
                "ConditionExpression": "bacha >= :ek",
                "ExpressionAttributeValues": {":ek": 1}}},
            {"Put": {
                "TableName": "mithai",
                "Item": order(user, "2026-03-01", oid, 20),
                "ConditionExpression": "attribute_not_exists(pk)"}}])
        return "mil gaya"
    except ClientError as e:
        if e.response["Error"]["Code"] != "TransactionCanceledException":
            raise
        why = [c.get("Code") for c in e.response["CancellationReasons"]]
        return f"nahi mila {why}"

print("riya:", khareedo("riya", "o20"))
print("aman:", khareedo("aman", "o21"))
print("bacha:", table.get_item(Key={"pk": "CHEEZ#laddu", "sk": "STOCK"},
                               ConsistentRead=True)["Item"]["bacha"])
```

**TTL aur stream:**

```python
import time
import boto3
from almari import Attr, table

table.meta.client.update_time_to_live(
    TableName="mithai", TimeToLiveSpecification={
        "Enabled": True, "AttributeName": "khatam"})
ab = int(time.time())
table.put_item(Item={"pk": "OTP#riya", "sk": "1", "khatam": ab - 60})
table.put_item(Item={"pk": "OTP#aman", "sk": "1", "khatam": ab + 300})

sab = table.scan(FilterExpression=Attr("khatam").exists())["Items"]
zinda = table.scan(FilterExpression=Attr("khatam").gt(ab))["Items"]
print("abhi pade hain:", len(sab), "| sach mein zinda:", len(zinda))

st = boto3.client("dynamodbstreams")
arn = table.latest_stream_arn
shard = st.describe_stream(StreamArn=arn)["StreamDescription"]["Shards"]
it = st.get_shard_iterator(
    StreamArn=arn, ShardId=shard[0]["ShardId"],
    ShardIteratorType="TRIM_HORIZON")["ShardIterator"]
for r in st.get_records(ShardIterator=it)["Records"]:
    n = r["dynamodb"].get("NewImage", {})
    if n.get("pk", {}).get("S") == "CHEEZ#laddu":
        print(r["eventName"], "bacha =", n["bacha"]["N"])
```

### Line by line
- SK mein tareekh `2026-01-05` jaisi likhi, taaki shabd ka kram hi samay ka kram ho. `5-1-2026` likhte to sab bigad jata.
- `ScanIndexForward=False` = ulta kram, naye pehle.
- `Key(...)` ka faisla padhne se **pehle** hota hai, `Filter` padhne ke **baad**. Scan ne 5 items padhe, 1 diya. 5 crore items hote to 5 crore ka paisa.
- Har Query ya Scan ek baar mein 1 MB tak padhta hai. Aage ke liye `LastEvaluatedKey`. Client ka paginator use karo.
- Aman ko laddu nahi mila aur uska order **bhi nahi bana**. Transaction mein sab ya kuch nahi. Kaaran ki list mein pehla `ConditionalCheckFailed`, doosra `None` hai: kis hisse ne roka, saaf dikha.
- `bacha - :ek` server par hota hai. Pehle padh kar phir likhte to do log ek hi laddu le jaate.
- TTL wala OTP abhi bhi pada hai. Isliye padhte waqt samay **khud** jaancho. TTL safai hai, suraksha nahi.
- Stream mein laddu ka `INSERT` (1) phir `MODIFY` (0) aaya. Isse search index, email, ya ginti banate hain, bina app ko chhede.

**On-demand ya provisioned?** On-demand: jitni request utna paisa, nayi app ke liye sahi shuruaat. Provisioned: "itni per second" pehle se, autoscaling ke saath. Barabar chalne wale kaam mein sasta ho sakta hai. Ek padhna 4 KB ki ikaai mein ginte hain, likhna 1 KB ki. Bada item likhna isliye mehnga hai.

**Garam khaana (hot partition).** Ek PK value par lagbhag 3000 read ya 1000 write units per second ki had hai. `PK = "aaj"` rakha to poori dunia ek khaane par. PK aisi ho jiski bahut alag values hon: user id, order id.

| DynamoDB lo | PostgreSQL lo |
|---|---|
| sawaal pehle se pata hain | sawaal roz naye aate hain |
| bahut zyada traffic, Lambda | join, report, group by |
| key se seedha padhna | rishte aur sakht niyam zyada |

### Galti mat karna
- Table banane ke baad sochna ki kya poochhna hai. Ulta karo.
- Paise ke liye `float`. boto3 mana kar deta hai, `Decimal` do.
- Backup sochna hi nahi. **Point-in-time recovery** (35 din tak) chalu karo. `DeletionProtectionEnabled` bhi.
- Hazaar items par ek-ek `get_item`. `batch_get_item` ya ek Query. Aur `UnprocessedKeys` dobara bhejna mat bhoolo (`batch_writer` yeh khud karta hai).
- GSI se padh kar turant faisla. GSI thoda peeche hota hai. Stock ka faisla hamesha main table par condition se.

### Yaad rakho
Pehle sawaal, phir key. Query haan, Scan nahi. Do log ladein to condition.

### Practice
Q11.1 "Aman ke January ke orders ka kul rupaya" nikaalo. DynamoDB jodta nahi, to jodna kahan hoga?
Q11.2 Naya order do baar bheja gaya (client ne retry kiya). Doosri baar kuch na bane, par error bhi na aaye. Function likho.
Q11.3 Page karke dikhao: Riya ke orders, 2 ek baar mein, agle page ka token string ke roop mein.
Q11.4 School app ke sawaal: (a) class ke bachche, (b) bachche ki haaziri mahine bhar, (c) aaj kaun gair-haazir. PK, SK, GSI likho.
Q11.5 Game mein ek superhit player ka score sab padhte hain, throttling aati hai. Do ilaaj likho.

## 12. ElastiCache, EFS, EBS, Backup: kaunsa dabba

### Kahani
Rasoi mein paani rakhne ke kai tareeke: haath mein glass (turant, par chhota), matka (apna, ek hi kamre mein), society ki tanki (sab ghar baantte hain), aur kuan (anant, sasta, par chalkar jaana). Sab paani hai, par haath dhone kuan par koi nahi jaata.

### Matlab kya hai
- **ElastiCache** = sambhala hua cache. **Valkey** ya **Redis OSS** (aur Memcached). Memory mein, isliye bahut tez. Valkey Redis ka khula (open source) bhai hai, wahi commands. AWS par Valkey ka daam Redis se kam rakha gaya hai.
- **EBS** (Elastic Block Store) = EC2 ki disk. Ek AZ mein. Aam taur par ek server se judi.
- **EFS** (Elastic File System) = baanti hui disk. Kai server, Lambda aur Fargate ek saath, kai AZ se.
- **Snapshot** = disk ki photo. Pehli poori, baad ki sirf badla hua hissa (**incremental**).
- **AWS Backup** = ek jagah se sab ka backup: RDS, DynamoDB, EBS, EFS, S3. **Vault** = backup ki tijori. **Vault Lock** = tijori jise tay samay se pehle koi khaali nahi kar sakta.

| Dabba | Kaisi cheez | Kitne log | Yaad rakho |
|---|---|---|---|
| S3 | files, backup, video | sab | HTTP se, disk jaisa nahi |
| EBS | server ki disk, database | aksar 1 server | AZ mein band. Server band ho to bhi paisa |
| Instance store | server ke andar ki disk | 1 | server ruka to **data gaya** |
| EFS | baanta hua folder | hazaron | mehnga, chhoti files dheemi |
| ElastiCache | session, cache, ginti | sab app server | memory, kho sakta hai |
| RDS / DynamoDB | asli data | sab | sach yahin rahta hai |

**Seedha niyam:** pehle S3 socho. Disk hi chahiye to EBS. Kai server ko **wahi folder** chahiye tabhi EFS. Baar-baar wahi sawaal ho to aage cache.

### Code
ElastiCache maangna. Asli mein yeh VPC ke andar private rehta hai:

```python
import nakli
import boto3

ec = boto3.client("elasticache")
r = ec.create_replication_group(
    ReplicationGroupId="dukaan", ReplicationGroupDescription="cache",
    Engine="valkey", CacheNodeType="cache.t4g.micro",
    NumCacheClusters=2, AutomaticFailoverEnabled=True,
    MultiAZEnabled=True, TransitEncryptionEnabled=True,
    AtRestEncryptionEnabled=True)["ReplicationGroup"]
print(r["Status"], "| failover:", r["AutomaticFailover"])
```

App ka code normal Redis client hi hai. Yahan isi computer ke asli Redis par:

```redis start
```

```python
import json
import os
import random
import redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True,
                         socket_timeout=1, socket_connect_timeout=1)
db_baar = 0

def db_se(id):
    global db_baar
    db_baar += 1
    return {"id": id, "naam": "laddu", "rupaye": 20}

def cheez(id, ttl=300):
    key = f"cheez:v1:{id}"
    try:
        if mila := r.get(key):
            return json.loads(mila)
    except redis.RedisError:
        return db_se(id)                 # cache mara to app na mare
    x = db_se(id)
    # sab ek saath khatam na hon: TTL mein thoda utaar-chadhaav
    r.set(key, json.dumps(x), ex=ttl + random.randint(0, 60))
    return x

for _ in range(5):
    cheez(7)
print("5 baar maanga, database gaye:", db_baar)

r.connection_pool = redis.ConnectionPool(host="127.0.0.1", port=1,
                                         decode_responses=True)
print("cache band:", cheez(7)["naam"], "| database:", db_baar)
```

EBS: disk, photo, aur anaath disk pakadna:

```python
import nakli
import boto3

ec2 = boto3.client("ec2")
v = ec2.create_volume(AvailabilityZone="ap-south-1a", Size=20,
                      VolumeType="gp3", Encrypted=True)
print("gp3 ke saath:", v["Iops"], "IOPS |", v["AvailabilityZone"])
snap = ec2.create_snapshot(VolumeId=v["VolumeId"], Description="roz")
ec2.get_waiter("snapshot_completed").wait(
    SnapshotIds=[snap["SnapshotId"]])

# doosre AZ mein le jaana ho to photo ke raaste
naya = ec2.create_volume(AvailabilityZone="ap-south-1b",
                         SnapshotId=snap["SnapshotId"],
                         VolumeType="gp3")
print("nayi disk:", naya["AvailabilityZone"], naya["Size"], "GB")

anaath = ec2.describe_volumes(Filters=[
    {"Name": "status", "Values": ["available"]}])["Volumes"]
print("kisi se judi nahi:", len(anaath), "disk,",
      sum(x["Size"] for x in anaath), "GB ka bill")
```

Roz ka backup, ek plan se, tag dekh kar:

```python
import nakli
import boto3

b = boto3.client("backup")
b.create_backup_vault(BackupVaultName="tijori")
b.put_backup_vault_lock_configuration(
    BackupVaultName="tijori", MinRetentionDays=7, MaxRetentionDays=400)
plan = b.create_backup_plan(BackupPlan={
    "BackupPlanName": "roz", "Rules": [{
        "RuleName": "raat", "TargetBackupVaultName": "tijori",
        "ScheduleExpression": "cron(30 20 * * ? *)",      # UTC!
        "StartWindowMinutes": 60,
        "Lifecycle": {"DeleteAfterDays": 35}}]})
rule = b.get_backup_plan(
    BackupPlanId=plan["BackupPlanId"])["BackupPlan"]["Rules"][0]
print(rule["RuleName"], rule["ScheduleExpression"],
      rule["Lifecycle"]["DeleteAfterDays"], "din")
```

Kaunsi cheez ka backup? **Selection** batata hai: `backup=roz` tag wali sab. Moto selection nahi samajhta, isliye sirf dikhaya:

```sh norun
aws backup create-backup-selection --backup-plan-id $PLAN \
  --backup-selection '{"SelectionName": "tag-wale",
    "IamRoleArn": "arn:aws:iam::123456789012:role/backup",
    "ListOfTags": [{"ConditionType": "STRINGEQUALS",
      "ConditionKey": "backup", "ConditionValue": "roz"}]}'
```

### Line by line
- 5 baar maanga, database 1 baar. Yahi **cache-aside** hai. Cache band hua to jawab phir bhi aaya, bas database se.
- Timeout 1 second. Bina timeout ke cache atka to poori app atkegi.
- Cache ki bimariyan (stampede, hot key, purana data) DevOps book Chapter 26 mein.
- gp3 ke saath 3000 IOPS size se alag milte hain. Purana gp2 abhi bhi kai account mein pada hai. gp3 aam taur par sasta aur behtar hai, chalte-chalte badal sakte ho.
- Disk apna AZ nahi chhod sakti. Server doosre AZ mein chahiye to snapshot se nayi disk.
- Do disk kisi se judi nahi thi, phir bhi 40 GB ka bill. Server terminate karne par alag se jodi disk aksar bach jaati hai.
- `cron(30 20 * * ? *)` UTC mein hai: India mein raat 2 baje. AWS ke zyada-tar cron UTC maante hain.
- `MinRetentionDays=7`: 7 din se pehle koi backup mita nahi sakta. Ransomware wale sabse pehle backup hi mitate hain.

### Galti mat karna
- Redis ko ekmatra sach maan lena. Cache khaali ho sakta hai. Cart jaisi cheez DynamoDB mein, cache aage.
- PostgreSQL ka data EFS par rakhna. Network wali baanti disk database ke liye nahi bani. EBS ya RDS.
- Backup usi account mein, usi admin ke haath. Zaroori data ki copy **alag account** ki tijori mein.
- Snapshot jamaa hote rehna. Lifecycle na ho to saalon ke photo ka bill.
- Backup ko "ho gaya" maan lena jab tak restore karke na dekho.

### Yaad rakho
Files S3, server ki disk EBS, baanta folder EFS, tezi ElastiCache, sach database mein. Backup alag tijori mein, aur restore ka abhyaas.

### Practice
Q12.1 Dabba chuno: (a) user ki profile photo, (b) login session, (c) 6 server jo wahi template folder padhte hain, (d) MongoDB khud chala rahe ho EC2 par, (e) 5 minute ka leaderboard.
Q12.2 Script likho jo 30 din se purane snapshots dhoondhe. "Aaj" ko argument banao aur `keep=haan` tag wale chhod do.
Q12.3 `cheez` function mein "yeh id hai hi nahi" ko bhi cache karo (30 second), taaki galat id baar-baar database na jaye.
Q12.4 India ke raat 1:15 baje backup chahiye. UTC cron likho. Function bhi likho jo IST ghanta-minute se cron banaye.
Q12.5 Cache ka hit rate 40% hai. 3 kaaran aur unka ilaaj.

## Revision Test 3

R3.1 S3 event se Lambda chalta hai aur file `meri photo.jpg` par `NoSuchKey`. Kyun?
R3.2 User ko 1 GB video upload karna hai. Tumhara server beech mein kyun nahi hona chahiye? Raasta likho.
R3.3 Multi-AZ, read replica, backup: har ek kis musibat ka ilaaj hai?
R3.4 DynamoDB mein `FilterExpression` lagaya, jawab chhota hai, bill bada. Samjhao.
R3.5 `UpdateItem` se view ginti 1 badhani hai, bina padhe. Expression likho.
R3.6 EC2 mita diya, phir bhi har mahine 20 GB ka bill. Kahan dekhoge?
R3.7 TTL `khatam` ab se 1 minute pehle ka hai, par item mil raha hai. Bug hai?
R3.8 Dukaan ki app: orders, menu ki photo, session, monthly report. Har ek ke liye service aur ek line ka kaaran.

## Project 3: Bill Locker

**Goal:** Ghar ke bill sambhalne wali service ka data hissa: file S3 mein, jaankari DynamoDB mein, upload aur download thodi der ke link se. Server ke andar se file kabhi nahi guzarti.

**Kaise dikhega:**

```text
maango -> {"id": "b1", "upload": {"url": ..., "fields": {...}}}
(browser seedha S3 ko bhejta hai)
S3 event -> halat: "ruka" se "pakka", size likha
dekho(riya, 2026-01) -> [b1 bijli 1200]
aman ne riya ka b1 maanga -> Nahi mila
```

**Niyam:**

- Key server banaye: `bill/{user}/{id}`. User ka diya naam sirf jaankari mein.
- Upload par size ki had 5 MB, sirf PDF ya JPEG.
- Jab tak S3 event na aaye, bill `ruka` halat mein. Download sirf `pakka` ka.
- Event do baar aaye to ginti ek hi baar badhe.
- Har user ke bills ki ginti usi transaction mein badhe.
- Doosre ka bill maango to "nahi mila", "mana hai" nahi.
- Bucket: sab public band, versioning, lifecycle.

**Steps:**

1. `locker.py` mein bucket aur table banane wala function.
2. Access patterns likho, phir PK aur SK.
3. `maango(user, mahina, naam, type)`: item `ruka`, aur presigned POST.
4. `s3_event(event)`: key kholo, HEAD se size, transaction se `pakka`.
5. `dekho(user, mahina)`, `link(user, mahina, id)`.
6. Tests `mock_aws` par: do baar event, doosra user, ruka hua download.

**Extra challenge:** Bill mitana: pehle halat `mitana hai`, phir S3 se, phir item. Beech mein toot jaye to dobara chalane par poora ho.
