### Q9.1
```python
import nakli
import boto3

s3 = boto3.client("s3")
B = "jawab-files"
s3.create_bucket(Bucket=B, CreateBucketConfiguration={
    "LocationConstraint": "ap-south-1"})
s3.put_bucket_versioning(
    Bucket=B, VersioningConfiguration={"Status": "Enabled"})
for t in ("ek", "do", "teen"):
    s3.put_object(Bucket=B, Key="a.txt", Body=t.encode())

def purana(key, n):
    v = s3.list_object_versions(Bucket=B, Prefix=key)["Versions"]
    v = [x for x in v if x["Key"] == key]      # "a.txt.bak" na aa jaye
    r = s3.get_object(Bucket=B, Key=key, VersionId=v[n]["VersionId"])
    return r["Body"].read().decode()

print(purana("a.txt", 0), purana("a.txt", 1), purana("a.txt", 2))
```

S3 har key ke versions naye se purane kram mein deta hai. `Prefix` sirf shuruaat milata hai, isliye poora naam bhi jaancha. 1000 se zyada versions hon to paginator chahiye.

### Q9.2
- (a) **Standard**, aage CloudFront. Roz padhi jaati hai.
- (b) **Glacier Deep Archive**. 7 saal rakhna hai, shayad kabhi na dekhein. Kam se kam 180 din ka niyam yahan koi dikkat nahi.
- (c) 30 din rakhna hai, isliye Standard ya **Standard-IA** (30 din ka niyam barabar baithta hai). Glacier Flexible galat: 30 din rakho, paisa 90 din ka.
- (d) **Intelligent-Tiering** (pata nahi kaunsi dekhenge) ya Glacier Instant Retrieval (pakka pata hai ki bahut kam).

### Q9.3
```python
import json
import nakli
import boto3

s3 = boto3.client("s3")
B = "jawab-files"
s3.create_bucket(Bucket=B, CreateBucketConfiguration={
    "LocationConstraint": "ap-south-1"})
policy = {"Version": "2012-10-17", "Statement": [{
    "Sid": "SirfTLS", "Effect": "Deny", "Principal": "*",
    "Action": "s3:*",
    "Resource": [f"arn:aws:s3:::{B}", f"arn:aws:s3:::{B}/*"],
    "Condition": {"Bool": {"aws:SecureTransport": "false"}}}]}
s3.put_bucket_policy(Bucket=B, Policy=json.dumps(policy))
p = json.loads(s3.get_bucket_policy(Bucket=B)["Policy"])["Statement"][0]
print(p["Effect"], p["Condition"])
print(*p["Resource"], sep="\n")
```

`Resource` mein do line: ek bucket ki (list karna), ek andar ki files ki. Deny hamesha Allow se jeetta hai.

### Q9.4
```python
import json
import threading
import nakli
import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3")
B = "jawab-files"
s3.create_bucket(Bucket=B, CreateBucketConfiguration={
    "LocationConstraint": "ap-south-1"})
s3.put_object(Bucket=B, Key="ginti.json", Body=b'{"n": 0}')

def badhao(koshish=50):
    for _ in range(koshish):
        r = s3.get_object(Bucket=B, Key="ginti.json")
        n = json.load(r["Body"])["n"]
        try:
            s3.put_object(Bucket=B, Key="ginti.json",
                          Body=json.dumps({"n": n + 1}), IfMatch=r["ETag"])
            return
        except ClientError as e:
            if e.response["Error"]["Code"] not in (
                    "PreconditionFailed", "ConditionalRequestConflict"):
                raise
    raise RuntimeError("bahut bheed")

log = [threading.Thread(target=lambda: [badhao() for _ in range(5)])
       for _ in range(2)]
[t.start() for t in log]
[t.join() for t in log]
print(json.load(s3.get_object(Bucket=B, Key="ginti.json")["Body"]))
```

Bina `IfMatch` ke do worker ek hi `n` padh kar ek badhat kho dete. Par sach mein ginti ke liye S3 nahi, DynamoDB ka `ADD` ya Redis ka `INCR` lo. S3 wala tareeka tab achha jab kabhi-kabhi likhna ho.

### Q9.5
Purane versions, delete marker ke neeche dabi files, ya adhoore multipart uploads. Teeno ka paisa lagta hai par aam list mein nahi dikhte.

Ilaaj 1: lifecycle mein `NoncurrentVersionExpiration` aur `AbortIncompleteMultipartUpload`. Ilaaj 2: `list-object-versions` ya **S3 Storage Lens** se dekho kaunsa prefix bhara hai, aur jo app wahi file baar-baar likh rahi hai use theek karo.

### Q10.1
- (a) Read replica. Report uspar chalao. Pehle query aur index dekho.
- (b) Multi-AZ. Standby apne aap aage aata hai.
- (c) Backup: point-in-time restore. Multi-AZ aur replica dono par table mit chuki hogi.
- (d) RDS Proxy, ya Lambda ki concurrency par had.

### Q10.2
```python
import time

likha = {}                               # user -> kab likha

def url_chuno(user, likhna, ab=None):
    ab = time.monotonic() if ab is None else ab
    if likhna:
        likha[user] = ab
        return "primary"
    if ab - likha.get(user, float("-inf")) < 5:
        return "primary"
    return "replica"

print(url_chuno("riya", True, ab=100))
print(url_chuno("riya", False, ab=103), url_chuno("aman", False, ab=103))
print(url_chuno("riya", False, ab=106))
```

Kai server hon to `likha` Redis mein, ya user ki cookie mein rakho. Har server ki apni memory alag hoti hai.

### Q10.3
Nahi. `UniqueViolation` ka matlab: yeh id pehle se hai. Sau baar bhejo, sau baar yahi jawab. Retry sirf us galti par jo **khud theek ho sakti hai** (connection toota, failover).

```python
import os
import psycopg

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as c:
    c.execute("CREATE TABLE IF NOT EXISTS o (id int PRIMARY KEY)")
    c.execute("INSERT INTO o VALUES (1) ON CONFLICT DO NOTHING")
    for n in range(2):
        try:
            c.execute("INSERT INTO o VALUES (1)")
        except psycopg.OperationalError:
            print("dobara koshish karo")
        except psycopg.errors.UniqueViolation:
            print("koshish", n + 1, ": id pehle se hai")
    r = c.execute("INSERT INTO o VALUES (1) ON CONFLICT DO NOTHING")
    print("ON CONFLICT ke saath, nayi rows:", r.rowcount)
```

`UniqueViolation` `OperationalError` nahi hai, isliye hamara `chalao` use seedha upar bhej deta hai. Sahi hai.

### Q10.4
1. Nuksaan roko: jo code galat `UPDATE` chala raha hai use band karo. App ko sirf padhne par kar sako to karo.
2. Point-in-time restore: samay 10:41, **naya** database `dukaan-10-41`. Purana chalta rehta hai.
3. Naye par jaancho: kya data sahi hai?
4. Sirf bigdi hui rows naye se nikaalo, purane mein transaction ke andar wapas dalo. 10:41 ke baad ke sahi orders bach jaate hain.
5. Agar sab kuch bigda hai tabhi app ka pata naye database par badlo. Phir 10:41 ke baad ka data kho jata hai, yeh faisla akele mat lo.
6. Jaanch ke baad restore wala database mitao, warna uska bill chalta rahega. Aur post-mortem likho.

### Q10.5
- **RDS:** aam app. Kam jhanjhat, normal PostgreSQL.
- **Aurora:** bahut read replica, tez failover, bada data, ya 0 tak rukne wala serverless.
- **EC2 par khud:** jab koi extension, version ya setting chahiye jo RDS nahi deta, **aur** team ke paas backup, patch, failover sambhalne wala insaan hai.

### Q11.1
```python
import nakli
import boto3
from boto3.dynamodb.conditions import Key

t = boto3.resource("dynamodb").create_table(
    TableName="mithai", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"},
               {"AttributeName": "sk", "KeyType": "RANGE"}],
    AttributeDefinitions=[{"AttributeName": n, "AttributeType": "S"}
                          for n in ("pk", "sk")])
for din, oid, r in [("2026-01-03", "o2", 120), ("2026-01-09", "o5", 80),
                    ("2026-02-01", "o7", 999)]:
    t.put_item(Item={"pk": "USER#aman", "sk": f"ORDER#{din}#{oid}",
                     "rupaye": r})

def kul(user, mahina):
    jod, aage = 0, {}
    while True:
        r = t.query(KeyConditionExpression=Key("pk").eq(f"USER#{user}")
                    & Key("sk").begins_with(f"ORDER#{mahina}"), **aage)
        jod += sum(i["rupaye"] for i in r["Items"])
        if "LastEvaluatedKey" not in r:
            return jod
        aage = {"ExclusiveStartKey": r["LastEvaluatedKey"]}

print(kul("aman", "2026-01"))
```

Jodna app mein hota hai. Baar-baar poochha jaye to `MAHINA#2026-01` wala ek item rakho aur har order ke saath `ADD` se badhao, ya stream se.

### Q11.2
```python
import nakli
import boto3

t = boto3.resource("dynamodb").create_table(
    TableName="orders", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])

def naya(oid, rupaye):
    try:
        t.put_item(Item={"id": oid, "rupaye": rupaye},
                   ConditionExpression="attribute_not_exists(id)")
        return "bana"
    except t.meta.client.exceptions.ConditionalCheckFailedException:
        purana = t.get_item(Key={"id": oid},
                            ConsistentRead=True)["Item"]
        if purana["rupaye"] != rupaye:
            raise ValueError("wahi id, alag order")
        return "pehle se tha"

print(naya("o1", 80), "|", naya("o1", 80))
try:
    naya("o1", 90)
except ValueError as e:
    print("galti:", e)
```

Id client banata hai aur retry mein wahi bhejta hai. Wahi id par alag order aaye to chup mat raho.

### Q11.3
```python
import base64
import json
import nakli
import boto3
from boto3.dynamodb.conditions import Key

t = boto3.resource("dynamodb").create_table(
    TableName="mithai", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"},
               {"AttributeName": "sk", "KeyType": "RANGE"}],
    AttributeDefinitions=[{"AttributeName": n, "AttributeType": "S"}
                          for n in ("pk", "sk")])
for n in range(1, 6):
    t.put_item(Item={"pk": "USER#riya", "sk": f"ORDER#{n}"})

def page(user, token=None, kitne=2):
    aage = {}
    if token:
        sk = json.loads(base64.urlsafe_b64decode(token))
        aage = {"ExclusiveStartKey": {"pk": f"USER#{user}", "sk": sk}}
    r = t.query(KeyConditionExpression=Key("pk").eq(f"USER#{user}"),
                Limit=kitne, **aage)
    k = r.get("LastEvaluatedKey")
    agla = k and base64.urlsafe_b64encode(
        json.dumps(k["sk"]).encode()).decode()
    return [i["sk"] for i in r["Items"]], agla

token = None
while True:
    items, token = page("riya", token)
    print(items, token)
    if not token:
        break
```

Token mein sirf SK rakha. PK login se aata hai. Poori key token mein rakhte to koi `USER#aman` likh kar bhej deta.

### Q11.4
- (a) PK `CLASS#7B`, SK `ROLL#012`. Query se poori class, roll number ke kram mein.
- (b) PK `BACHCHA#riya`, SK `HAZIRI#2026-01-05`. `begins_with(HAZIRI#2026-01)`.
- (c) GSI: PK `din` (`2026-01-05`) aur SK `gairhazir`. Yeh khaana sirf un items mein rakho jo gair-haazir hain. Jis item mein GSI ki key nahi, woh index mein aata hi nahi. Isse **sparse index** kehte hain: chhota aur sasta.

Bade school-samuh mein ek din ki PK garam ho sakti hai, tab `SCHOOL#12#2026-01-05`.

### Q11.5
1. **Aage cache**: ElastiCache mein 1 second ke liye bhi rakho to lakhon read ek ho jaate hain. DAX (DynamoDB ka apna cache) bhi hai.
2. **Copies baanto**: wahi score `PLAYER#7#0` se `PLAYER#7#9` tak 10 item mein, padhne wala koi ek chune. Likhna 10 guna, padhna 10 hisson mein.

Pehle cache. Doosra tab jab likhna garam ho.

### Q12.1
- (a) S3 (aage CloudFront).
- (b) ElastiCache, ya DynamoDB TTL ke saath.
- (c) EFS. Par pehle socho: templates Docker image mein hi daal do to EFS ki zaroorat hi nahi.
- (d) EBS gp3, snapshot ke saath.
- (e) ElastiCache ka sorted set.

### Q12.2
```python
from datetime import datetime, timedelta, timezone
import nakli
import boto3

ec2 = boto3.client("ec2")
v = ec2.create_volume(AvailabilityZone="ap-south-1a", Size=5)["VolumeId"]
for keep in ("haan", None, None):
    tags = [{"Key": "project", "Value": "practice"}]
    tags += [{"Key": "keep", "Value": keep}] if keep else []
    ec2.create_snapshot(VolumeId=v, TagSpecifications=[
        {"ResourceType": "snapshot", "Tags": tags}])

def purane(aaj, din=30):
    had = aaj - timedelta(days=din)
    pages = ec2.get_paginator("describe_snapshots").paginate(
        OwnerIds=["self"], Filters=[
            {"Name": "tag:project", "Values": ["practice"]}])
    for p in pages:
        for s in p["Snapshots"]:
            t = {x["Key"]: x["Value"] for x in s.get("Tags", [])}
            if s["StartTime"] < had and t.get("keep") != "haan":
                yield s["SnapshotId"]

aaj = datetime.now(timezone.utc)
print("aaj:", len(list(purane(aaj))))
print("40 din baad:", len(list(purane(aaj + timedelta(days=40)))))
```

Function sirf **dhoondhta** hai, mitata nahi. List dekho, phir mitao. `OwnerIds=["self"]` bhoole to duniya bhar ke public snapshots aa jaate. Tag ka filter apne project tak rakhta hai (moto mein bahut se namoona snapshots pehle se bhi pade hain). Yeh kaam **Data Lifecycle Manager** ya AWS Backup khud bhi karta hai.

### Q12.3
```redis start
```

```python
import json
import os
import redis

r = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
db, gaye = {7: "laddu"}, 0

def cheez(id):
    global gaye
    mila = r.get(f"c:{id}")
    if mila is not None:
        return json.loads(mila)
    gaye += 1
    x = db.get(id)
    r.set(f"c:{id}", json.dumps(x), ex=300 if x else 30)
    return x

print([cheez(999) for _ in range(4)], "database gaye:", gaye)
print(cheez(7), cheez(7), "database gaye:", gaye)
```

`None` ko `"null"` likh kar rakha. `if mila:` nahi, `is not None` likha: khaali jawab bhi jawab hai. Umar chhoti, taaki nayi cheez jaldi dikhe. Aur nayi cheez banate waqt uski key mita do.

### Q12.4
```python
def ist_cron(ghanta, minute):
    kul = (ghanta * 60 + minute - 330) % (24 * 60)      # IST = UTC + 5:30
    return f"cron({kul % 60} {kul // 60} * * ? *)"

print(ist_cron(1, 15))
print(ist_cron(9, 0), ist_cron(5, 30))
```

1:15 raat IST = pichhle din 19:45 UTC. Roz chalana ho to koi fark nahi, par "sirf Somwar" likhna ho to din bhi ek peeche jaata hai. EventBridge Scheduler mein timezone seedha de sakte ho.

### Q12.5
1. **TTL bahut chhota:** 5 second ki umar, 1 minute mein ek baar maang. Umar badhao, badlaav par key mitao.
2. **Key mein faltu cheez:** `?utm=...` ya user id key mein, jabki jawab sabka same. Key saaf karo.
3. **Memory kam:** cache bhar kar purani cheezein phenk raha hai (`evictions` dekho). Bada node, ya chhoti values.

Aur ek: jo cheez hai hi har baar alag, use cache mat karo.

### R3.1
Event mein key URL ki tarah lipti aati hai: `meri+photo.jpg`. Us naam ki file hai hi nahi. `unquote_plus` se kholo.

### R3.2
1 GB tumhare server ki memory, network aur samay se do baar guzrega (aana, phir S3 jaana). API Gateway aur Lambda ki had bhi MB mein hai. Raasta: server **multipart** ke har tukde ka presigned URL de, browser seedha S3 ko bheje, ant mein server upload poora kare. S3 ka event batata hai ki file aa gayi.

### R3.3
- **Multi-AZ:** machine ya AZ mara. App kuch pal mein wapas.
- **Read replica:** padhne ka bojh zyada.
- **Backup:** insaan ya code ne data bigada ya mitaya.

### R3.4
Filter padhne ke **baad** lagta hai. DynamoDB ne sab items padhe, unka paisa liya, phir zyada-tar phenk diye. Ilaaj: jo filter kar rahe ho use key ya GSI mein lao.

### R3.5
```python
import nakli
import boto3

t = boto3.resource("dynamodb").create_table(
    TableName="page", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])
for _ in range(3):
    r = t.update_item(Key={"id": "ghar"},
                      UpdateExpression="ADD dekha :ek",
                      ExpressionAttributeValues={":ek": 1},
                      ReturnValues="UPDATED_NEW")
print(r["Attributes"]["dekha"])
```

`ADD` item na ho to 0 se shuru kar deta hai. Dhyaan: network toota aur SDK ne dobara bheja to ek view do baar gin sakta hai. View ke liye chalega, paise ke liye nahi.

### R3.6
EBS volumes, halat `available` (kisi se judi nahi). Phir snapshots. Aage se `DeleteOnTermination` sahi rakho, aur har region dekho.

### R3.7
Bug nahi. TTL ka mitana kuch din tak le sakta hai. Padhte waqt `khatam > ab` khud jaancho.

### R3.8
- Orders: DynamoDB (sawaal tay hain) ya RDS (report bhi chahiye). Dono sahi, kaaran batao.
- Menu ki photo: S3 + CloudFront. File hai, sab dekhte hain.
- Session: ElastiCache, ya DynamoDB TTL ke saath. Khatam hone wali chhoti cheez.
- Monthly report: RDS replica par SQL, ya data S3 mein bhej kar **Athena** se SQL. Chalti dukaan ke database par bhaari query nahi.

### P3
```python file=locker.py
import uuid
from urllib.parse import unquote_plus
import boto3
from botocore.exceptions import ClientError

BUCKET, TABLE, HAD = "bill-locker-files", "bill-locker", 5 * 1024 * 1024
TYPES = {"application/pdf", "image/jpeg"}

class NahiMila(Exception):
    pass

class Locker:
    def __init__(self):
        self.s3 = boto3.client("s3")
        self.ddb = boto3.client("dynamodb")
        self.t = boto3.resource("dynamodb").Table(TABLE)

    def banao(self):
        self.s3.create_bucket(Bucket=BUCKET, CreateBucketConfiguration={
            "LocationConstraint": "ap-south-1"})
        self.s3.put_public_access_block(
            Bucket=BUCKET, PublicAccessBlockConfiguration=dict.fromkeys(
                ("BlockPublicAcls", "IgnorePublicAcls",
                 "BlockPublicPolicy", "RestrictPublicBuckets"), True))
        self.s3.put_bucket_versioning(
            Bucket=BUCKET, VersioningConfiguration={"Status": "Enabled"})
        self.s3.put_bucket_lifecycle_configuration(
            Bucket=BUCKET, LifecycleConfiguration={"Rules": [{
                "ID": "purana", "Status": "Enabled",
                "Filter": {"Prefix": "bill/"},
                "Transitions": [{"Days": 90,
                                 "StorageClass": "GLACIER_IR"}],
                "NoncurrentVersionExpiration": {"NoncurrentDays": 30},
                "AbortIncompleteMultipartUpload": {
                    "DaysAfterInitiation": 7}}]})
        self.ddb.create_table(
            TableName=TABLE, BillingMode="PAY_PER_REQUEST",
            KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"},
                       {"AttributeName": "sk", "KeyType": "RANGE"}],
            AttributeDefinitions=[
                {"AttributeName": n, "AttributeType": "S"}
                for n in ("pk", "sk")])

    def maango(self, user, mahina, naam, type_, rupaye):
        if type_ not in TYPES:
            raise ValueError("sirf PDF ya JPEG")
        id = uuid.uuid4().hex
        key = f"bill/{user}/{mahina}/{id}"        # naam key mein nahi
        self.t.put_item(Item={
            "pk": f"USER#{user}", "sk": f"BILL#{mahina}#{id}",
            "naam": naam, "rupaye": rupaye, "halat": "ruka", "key": key})
        form = self.s3.generate_presigned_post(
            BUCKET, key, ExpiresIn=300, Fields={"Content-Type": type_},
            Conditions=[["content-length-range", 1, HAD],
                        {"Content-Type": type_}])
        return id, form

    def s3_event(self, event):
        for r in event.get("Records", []):
            key = unquote_plus(r["s3"]["object"]["key"])
            _, user, mahina, id = key.split("/")
            size = self.s3.head_object(
                Bucket=BUCKET, Key=key)["ContentLength"]
            try:
                self.ddb.transact_write_items(TransactItems=[
                    self._pakka(user, mahina, id, size),
                    self._ginti(user)])
            except ClientError as e:
                kyun = e.response.get("CancellationReasons", [{}])
                if kyun[0].get("Code") != "ConditionalCheckFailed":
                    raise                  # asli galti: event wapas aaye
                # warna: yeh event pehle hi ho chuka hai

    def _pakka(self, user, mahina, id, size):
        return {"Update": {
            "TableName": TABLE,
            "Key": {"pk": {"S": f"USER#{user}"},
                    "sk": {"S": f"BILL#{mahina}#{id}"}},
            "UpdateExpression": "SET halat = :p, bytes_ = :s",
            "ConditionExpression": "halat = :r",
            "ExpressionAttributeValues": {
                ":p": {"S": "pakka"}, ":r": {"S": "ruka"},
                ":s": {"N": str(size)}}}}

    def _ginti(self, user):
        return {"Update": {
            "TableName": TABLE,
            "Key": {"pk": {"S": f"USER#{user}"}, "sk": {"S": "GINTI"}},
            "UpdateExpression": "ADD bills :ek",
            "ExpressionAttributeValues": {":ek": {"N": "1"}}}}

    def dekho(self, user, mahina):
        r = self.t.query(
            KeyConditionExpression="pk = :p AND begins_with(sk, :s)",
            ExpressionAttributeValues={
                ":p": f"USER#{user}", ":s": f"BILL#{mahina}#"})
        return [(i["naam"], int(i["rupaye"]), i["halat"])
                for i in r["Items"]]

    def ginti(self, user):
        r = self.t.get_item(Key={"pk": f"USER#{user}", "sk": "GINTI"})
        return int(r.get("Item", {}).get("bills", 0))

    def link(self, user, mahina, id):
        i = self.t.get_item(Key={"pk": f"USER#{user}",
                                 "sk": f"BILL#{mahina}#{id}"}).get("Item")
        if not i or i["halat"] != "pakka":
            raise NahiMila()
        return self.s3.generate_presigned_url(
            "get_object", ExpiresIn=300,
            Params={"Bucket": BUCKET, "Key": i["key"]})
```

```python pytest
import boto3
import pytest
import requests
from moto import mock_aws
from locker import BUCKET, Locker, NahiMila

@pytest.fixture
def L(monkeypatch):
    for k in ("AWS_PROFILE", "AWS_ENDPOINT_URL"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("AWS_DEFAULT_REGION", "ap-south-1")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "nakli")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "nakli")
    with mock_aws():
        x = Locker()
        x.banao()
        yield x

def bhejo(form):
    r = requests.post(form["url"], data=form["fields"],
                      files={"file": b"%PDF bill"})
    assert r.status_code == 204
    key = form["fields"]["key"].replace("/", "%2F")
    return {"Records": [{"s3": {"object": {"key": key}}}]}

def test_poora_safar(L):
    id, form = L.maango("riya", "2026-01", "bijli", "application/pdf", 1200)
    assert L.dekho("riya", "2026-01") == [("bijli", 1200, "ruka")]
    L.s3_event(bhejo(form))
    assert L.dekho("riya", "2026-01") == [("bijli", 1200, "pakka")]
    assert requests.get(L.link("riya", "2026-01", id)).content[:4] == b"%PDF"

def test_event_do_baar(L):
    _, form = L.maango("riya", "2026-01", "gas", "image/jpeg", 900)
    e = bhejo(form)
    L.s3_event(e)
    L.s3_event(e)
    assert L.ginti("riya") == 1

def test_ruka_hua_nahi_milta(L):
    id, _ = L.maango("riya", "2026-01", "gas", "image/jpeg", 900)
    with pytest.raises(NahiMila):
        L.link("riya", "2026-01", id)

def test_doosra_user(L):
    id, form = L.maango("riya", "2026-01", "gas", "image/jpeg", 900)
    L.s3_event(bhejo(form))
    with pytest.raises(NahiMila):
        L.link("aman", "2026-01", id)

def test_galat_type(L):
    with pytest.raises(ValueError):
        L.maango("riya", "2026-01", "x", "application/x-sh", 1)

def test_public_band(L):
    r = boto3.client("s3").get_public_access_block(Bucket=BUCKET)
    assert all(r["PublicAccessBlockConfiguration"].values())
```

- `halat = :r` wali condition hi do baar aane wali event ko rokti hai, aur ginti usi transaction mein hai. Ya dono, ya kuch nahi.
- Aman ko "nahi mila" aata hai kyunki uske PK mein woh bill hai hi nahi. Jaanch alag se likhni nahi padi, design ne khud kar di.
- Content-Type client ka daawa hai. Asli app mein pehle kuch bytes dekh kar type jaancho, aur virus jaanch ke liye **GuardDuty Malware Protection for S3** docs mein dekho.
- Upload kabhi na aaye to item `ruka` pada rahega. `khatam` naam ka TTL lagao, aur `pakka` hone par `REMOVE khatam`.

- `size`, `name`, `status` DynamoDB ke **reserved words** hain, expression mein seedhe nahi likh sakte. Isliye `bytes_`. Doosra raasta `ExpressionAttributeNames`.

**Safai:** asli account mein pehle bucket ke **sab versions** mitao (khaali bucket hi mit-ti hai), phir bucket, phir table.
