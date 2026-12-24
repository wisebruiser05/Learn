### Q1.1
- (a) data center ka taala: AWS
- (b) EC2 ke andar Linux update: tum
- (c) RDS ka database patch: AWS lagata hai, par kab lage (maintenance window) aur bada version kab badle, yeh tum chunte ho
- (d) S3 ko public karna: tum
- (e) kharab disk: AWS

### Q1.2
Google Docs aur Gmail SaaS. EC2 IaaS. RDS PaaS. Lambda bhi PaaS ke khaane mein aata hai, log use FaaS bhi kehte hain.
### Q1.3
```python
import math

log = [40] * 24
zaroorat = [max(1, math.ceil(n / 5)) for n in log]
hamesha = max(zaroorat) * 24 * 4
jitna = sum(zaroorat) * 4
print(hamesha, jitna, f"{1 - jitna / hamesha:.0%}")
```
Bachat 0. Cloud ka faayda tab hai jab kaam ghatta-badhta ho. Barabar chalne wale kaam ke liye pehle se vaada karke sasta rate lete hain (Savings Plans, Chapter 5 aur 24).
### Q1.4
```python
def region(arn):
    return arn.split(":", 5)[3]

def same_region(a, b):
    ra, rb = region(a), region(b)
    if not ra or not rb:
        return "pata nahi: ARN mein region nahi likha"
    return ra == rb

L = "arn:aws:lambda:{}:123456789012:function:x"
print(same_region(L.format("ap-south-1"), L.format("ap-south-1")))
print(same_region(L.format("ap-south-1"), L.format("us-east-1")))
print(same_region(L.format("ap-south-1"), "arn:aws:s3:::riya"))
```
### Q1.5
1. **Kanoon aur bharosa.** Mareez ka data hai. Pehle vakeel ya compliance wale se poochho ki desh se bahar ja sakta hai ya nahi. Shak ho to India ka region.
2. **Doori.** Jaipur ke paas `ap-south-1` (Mumbai) aur `ap-south-2` (Hyderabad) hain.
3. **Services.** Jo chahiye woh us region mein hai ya nahi, AWS ki regional services list mein dekho.

Daam chautha hai. Yahan pehle teen zyada bhaari hain.
### Q2.1
Nahi. Normal budget sirf email karta hai. Uska data bhi din mein teen baar tak hi badalta hai, to khabar ghanton baad aa sakti hai. Khud rokna ho to budget action (jo policy laga kar naya banana rok de) ya apna Lambda lagana padta hai. Woh bhi turant nahi hota.
### Q2.2
```python
import nakli
import boto3

khabar = [{"Notification": {
               "NotificationType": "ACTUAL",
               "ComparisonOperator": "GREATER_THAN", "Threshold": had},
           "Subscribers": [{"SubscriptionType": "EMAIL",
                            "Address": "riya@example.com"}]}
          for had in (50, 80, 100)]

kaun = boto3.client("sts").get_caller_identity()["Account"]
b = boto3.client("budgets")
b.create_budget(
    AccountId=kaun, NotificationsWithSubscribers=khabar,
    Budget={"BudgetName": "practice", "TimeUnit": "MONTHLY",
            "BudgetType": "COST",
            "BudgetLimit": {"Amount": "5", "Unit": "USD"}})
r = b.describe_notifications_for_budget(
    AccountId=kaun, BudgetName="practice")["Notifications"]
print(len(r), [n["Threshold"] for n in r])
```
### Q2.3
Khatre:

- Kisne kya kiya, log mein sirf "root" dikhega.
- Ek insaan gaya to sabka password badlo.
- Root ko koi policy nahi rokti. Ek galat click se sab ja sakta hai.

Sahi: root ka password aur MFA locker mein. Har insaan ka Identity Center mein apna user, apni MFA. Kaam ke hisaab se ijaazat: developer, sirf dekhne wala, billing wala.
### Q2.4
```python
import nakli
import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3")

def tags(bucket):
    try:
        r = s3.get_bucket_tagging(Bucket=bucket)["TagSet"]
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchTagSet":
            return {}
        raise
    return {t["Key"]: t["Value"] for t in r}

def safai():
    for b in s3.list_buckets()["Buckets"]:
        naam = b["Name"]
        if tags(naam).get("project") != "practice":
            continue
        if s3.list_objects_v2(Bucket=naam, MaxKeys=1)["KeyCount"]:
            print("bhara hai, chhod diya:", naam)
        else:
            s3.delete_bucket(Bucket=naam)
            print("mitaya:", naam)

for naam, project in [("a-khaali", "practice"), ("b-bhara", "practice"),
                      ("c-dukaan", "dukaan")]:
    s3.create_bucket(Bucket=naam, CreateBucketConfiguration={
        "LocationConstraint": "ap-south-1"})
    s3.put_bucket_tagging(Bucket=naam, Tagging={"TagSet": [
        {"Key": "project", "Value": project}]})
s3.put_object(Bucket="b-bhara", Key="x", Body=b"1")
safai()
print([b["Name"] for b in s3.list_buckets()["Buckets"]])
```
### Q2.5
Free plan 6 mahine ya credit khatam hone par band ho jata hai. Project 8 mahine chalna hai, to usse pehle paid plan mein upgrade karna hoga, nahi to account band aur baad mein data mit jata hai. Calendar mein 5 mahine par yaad lagao, budget pehle se banao, aur data ka backup account ke bahar bhi rakho.
### Q3.1
```python file=iam_dimaag.py
from fnmatch import fnmatchcase

def ek_ya_list(x):
    return [x] if isinstance(x, str) else x

def lagta_hai(st, action, resource):
    return (any(fnmatchcase(action.lower(), a.lower())
                for a in ek_ya_list(st["Action"]))
            and any(fnmatchcase(resource, r)
                    for r in ek_ya_list(st["Resource"])))

def faisla(policies, action, resource):
    mile = [st["Effect"] for p in policies for st in p["Statement"]
            if lagta_hai(st, action, resource)]
    if "Deny" in mile:
        return "MANA (saaf Deny)"
    return "HAAN" if "Allow" in mile else "MANA (kisi ne haan nahi kaha)"
```
```python
from iam_dimaag import faisla

B = "arn:aws:s3:::dukaan-bill"
p = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Allow", "Action": "s3:ListBucket", "Resource": B},
    {"Effect": "Allow", "Action": "s3:GetObject", "Resource": B + "/*"}]}

for action, res in [("s3:ListBucket", B), ("s3:GetObject", B + "/1.pdf"),
                    ("s3:PutObject", B + "/1.pdf"),
                    ("s3:GetObject", "arn:aws:s3:::doosra/1.pdf")]:
    print(action, faisla([p], action, res))
```
### Q3.2
Nahi. SCP poore account par deewar hai. Wahan saaf Deny hai, isliye andar ki Admin policy bhi kaam nahi aayegi. Ek baat: SCP company ke **management account** par nahi lagta. Isliye us account mein app mat chalao.
### Q3.3
```python
def khatarnaak(policy):
    sts = policy["Statement"]
    sts = [sts] if isinstance(sts, dict) else sts
    bura = []
    for st in sts:
        if st["Effect"] != "Allow":
            continue
        for khaana in ("Action", "Resource"):
            v = st.get(khaana, [])
            if "*" in ([v] if isinstance(v, str) else v):
                bura.append(khaana)
    return bura

print(khatarnaak({"Statement": {"Effect": "Allow", "Action": "*",
                                "Resource": "*"}}))
print(khatarnaak({"Statement": [{"Effect": "Allow", "Resource": ["*"],
                                 "Action": "s3:ListAllMyBuckets"}]}))
print(khatarnaak({"Statement": [{"Effect": "Deny", "Action": "*",
                                 "Resource": "*"}]}))
```
Doosre case mein `Resource: "*"` theek hai: kuch actions kisi ek cheez par hote hi nahi. Isliye script shak batati hai, faisla insaan karta hai.
### Q3.4
Trust policy:
```json norun
{"Version": "2012-10-17",
 "Statement": [{"Effect": "Allow",
   "Principal": {"Service": "lambda.amazonaws.com"},
   "Action": "sts:AssumeRole"}]}
```
Permission policy:
```json norun
{"Version": "2012-10-17",
 "Statement": [{"Effect": "Allow",
   "Action": ["dynamodb:PutItem", "dynamodb:UpdateItem"],
   "Resource":
     "arn:aws:dynamodb:ap-south-1:123456789012:table/orders"}]}
```
Logs ke liye `AWSLambdaBasicExecutionRole` alag se jodte hain.
### Q3.5
```python
from fnmatch import fnmatchcase

def milta(pattern, value):
    pattern = [pattern] if isinstance(pattern, str) else pattern
    return any(fnmatchcase(value.lower(), p.lower()) for p in pattern)

def lagta_hai(st, action, resource):
    if "NotAction" in st:
        action_ok = not milta(st["NotAction"], action)
    else:
        action_ok = milta(st["Action"], action)
    return action_ok and milta(st["Resource"], resource)

st = {"Effect": "Deny", "NotAction": "iam:*", "Resource": "*"}
print("s3:GetObject par Deny lagta hai?",
      lagta_hai(st, "s3:GetObject", "x"))
print("iam:ListUsers par Deny lagta hai?",
      lagta_hai(st, "iam:ListUsers", "x"))
```
`Deny NotAction iam:*` = "IAM ko chhod kar **sab kuch** mana". IAM ki ijaazat isse milti nahi, bas is Deny se bach jaati hai. Uske liye alag Allow chahiye. Aam use: "jab tak MFA na ho, MFA lagane ke alawa kuch mat karo".
### Q4.1
```python
import nakli
import boto3

s3 = boto3.client("s3")
s3.create_bucket(Bucket="mandi-bori", CreateBucketConfiguration={
    "LocationConstraint": "ap-south-1"})
for n in range(1, 8):
    s3.put_object(Bucket="mandi-bori", Key=f"bori-{n}.txt", Body=b"x")

p = s3.get_paginator("list_objects_v2").paginate(
    Bucket="mandi-bori", PaginationConfig={"PageSize": 3})
print([k for k in p.search("Contents[].Key") if k >= "bori-5.txt"])

# behtar: server ko hi bolo ki kahan se shuru kare
r = s3.list_objects_v2(Bucket="mandi-bori", StartAfter="bori-4.txt")
print([o["Key"] for o in r["Contents"]])
```
Pehla tareeka sab mangwa kar chhaantta hai. Lakhon files ho to doosra behtar, kyunki kam pages aate hain.
### Q4.2
```python
import nakli
import boto3
from botocore.exceptions import ClientError

class BucketGayab(Exception):
    pass

s3 = boto3.client("s3")

def padho(bucket, key):
    try:
        r = s3.get_object(Bucket=bucket, Key=key)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "NoSuchKey":
            return None
        if code == "NoSuchBucket":
            raise BucketGayab(f"'{bucket}' nahi mila. Region sahi hai?"
                              ) from e
        raise
    return r["Body"].read().decode()

try:
    padho("koi-nahi", "a.txt")
except BucketGayab as e:
    print(e)
```
### Q4.3
Haan: `ThrottlingException` (thoda ruk kar), `InternalError` (unki taraf ki galti), connection toot gaya.

Nahi: `AccessDenied`, `NoSuchKey`, `ValidationException`. Wahi request 100 baar bhejo, jawab wahi aayega. Code ya policy theek karo.

Connection tootne par ek dhyan: ho sakta hai kaam ho chuka ho, sirf jawab na aaya ho. Isliye likhne wale kaam idempotent hone chahiye.
### Q4.4
```python
import nakli
import boto3

s3 = boto3.client("s3")

def sab_mitao(bucket):
    kul = 0
    pages = s3.get_paginator("list_objects_v2").paginate(Bucket=bucket)
    for page in pages:
        keys = [{"Key": o["Key"]} for o in page.get("Contents", [])]
        if not keys:
            continue
        r = s3.delete_objects(Bucket=bucket,
                              Delete={"Objects": keys, "Quiet": True})
        if r.get("Errors"):
            raise RuntimeError(r["Errors"][:3])
        kul += len(keys)
    s3.delete_bucket(Bucket=bucket)
    return kul

s3.create_bucket(Bucket="kachra", CreateBucketConfiguration={
    "LocationConstraint": "ap-south-1"})
for n in range(12):
    s3.put_object(Bucket="kachra", Key=str(n), Body=b"")
print(sab_mitao("kachra"), "mitaye")
print([b["Name"] for b in s3.list_buckets()["Buckets"]])
```
`delete_objects` poora fail na ho kar bhi kuch cheezein chhod sakta hai. Isliye `Errors` dekhna zaroori hai.
### Q4.5
```python pytest
import boto3
import pytest
from moto import mock_aws

def gino(bucket):
    pages = boto3.client("s3").get_paginator(
        "list_objects_v2").paginate(Bucket=bucket)
    return sum(p["KeyCount"] for p in pages)

@pytest.fixture
def s3(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "ap-south-1")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "nakli")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "nakli")
    for n in ("AWS_PROFILE", "AWS_ENDPOINT_URL"):
        monkeypatch.delenv(n, raising=False)
    with mock_aws():
        c = boto3.client("s3")
        c.create_bucket(Bucket="bada", CreateBucketConfiguration={
            "LocationConstraint": "ap-south-1"})
        yield c

def test_1000_se_zyada(s3):
    for n in range(1005):
        s3.put_object(Bucket="bada", Key=str(n), Body=b"")
    assert len(s3.list_objects_v2(Bucket="bada")["Contents"]) == 1000
    assert gino("bada") == 1005
```
Pehla `assert` dikhata hai ki bina paginator ke bug sach mein hota.
### R1.1
Region = shehar (Mumbai). AZ = usi shehar ke alag station: ek par bijli gayi to doosre se train mil jayegi. Edge location = chhote kasbon ki ticket khidki: poori train wahan nahi, par aam cheez paas mein mil jaati hai.
### R1.2
EC2 par khud ka database: OS update, database install aur patch, backup, replica, disk bharna, ijaazat, data. Sab tumhara. RDS: machine, OS aur database ka patch, backup ka auzaar AWS sambhalta hai. Tumhare hisse mein: kaun jud sakta hai, password, backup kitne din, sahi size, index aur dheemi query, aur data.
### R1.3
1. Root par MFA (do device), root ki access key nahi.
2. Contact email aur phone sahi.
3. Budget, actual aur forecast email ke saath.
4. Billing alerts aur alarm, `us-east-1` mein.
5. Identity Center mein roz ka user, phir root se logout.

### R1.4
- `GetObject`: haan (`s3:*`).
- `PutObject`: mana (saaf Deny).
- `ec2:RunInstances`: mana (kisi ne haan nahi kaha).

### R1.5
User ki chaabi lambi umar ki hoti hai aur kahin rakhni padti hai. Role thodi der ki chaabi deta hai jo khud badalti rehti hai. EC2 ko **role** (instance profile ke zariye): disk par koi secret nahi, server chori ho to bhi purani chaabi jald bekaar.
### R1.6
Ek call zyada se zyada 1000 objects deti hai. Baaki ke liye `IsTruncated` sach hota hai aur agla token aata hai. Ilaaj: `get_paginator("list_objects_v2")`. Aur 1000 se zyada objects wala test.
### R1.7
1. Key ko turant **deactivate** karo (delete baad mein, taaki jaanch ho sake).
2. App ko nayi pehchaan do, ho sake to role.
3. Us user ne jo thodi der wali chaabi banayi hogi, uske liye user par saaf Deny lagao.
4. CloudTrail mein us key ke kaam dekho: naye users, naye servers, doosre regions mein bhi.
5. Anjaan cheezein mitao, AWS Support ko batao, bill dekho.
6. Git history saaf karo aur secret scanning chalu karo, taaki dobara na ho.

### P1
**Checkup.** Har jaanch ek chhota function hai:
```python file=chowkidar.py
import sys
from dataclasses import dataclass
import boto3
from botocore.exceptions import ClientError

ZAROORI_TAGS = {"malik", "project"}

@dataclass
class Baat:
    level: str          # KHATRA, KAMI, OK
    text: str

def pages(client, kaam, khaana, **kw):
    for page in client.get_paginator(kaam).paginate(**kw):
        yield from page[khaana]

def ek_ya_list(x):
    return x if isinstance(x, list) else [x]

def mfa():
    s = boto3.client("iam").get_account_summary()["SummaryMap"]
    if s.get("AccountMFAEnabled"):
        return [Baat("OK", "root par MFA hai")]
    return [Baat("KHATRA", "root par MFA nahi")]

def keys():
    iam, baatein = boto3.client("iam"), []
    for u in pages(iam, "list_users", "Users"):
        n = sum(k["Status"] == "Active" for k in pages(
            iam, "list_access_keys", "AccessKeyMetadata",
            UserName=u["UserName"]))
        if n:
            level = "KHATRA" if n > 1 else "KAMI"
            baatein.append(Baat(
                level, f"user {u['UserName']}: {n} access key"))
    return baatein or [Baat("OK", "koi access key nahi")]

def policies():
    iam, baatein = boto3.client("iam"), []
    for p in pages(iam, "list_policies", "Policies", Scope="Local"):
        doc = iam.get_policy_version(
            PolicyArn=p["Arn"], VersionId=p["DefaultVersionId"]
        )["PolicyVersion"]["Document"]
        for st in ek_ya_list(doc["Statement"]):
            if (st["Effect"] == "Allow"
                    and "*" in ek_ya_list(st.get("Action", []))
                    and "*" in ek_ya_list(st.get("Resource", []))):
                baatein.append(Baat(
                    "KHATRA", f"policy {p['PolicyName']}: "
                              "Action aur Resource dono *"))
    return baatein or [Baat("OK", "policies mein khula * nahi")]

def budget():
    kaun = boto3.client("sts").get_caller_identity()["Account"]
    if boto3.client("budgets").describe_budgets(
            AccountId=kaun).get("Budgets"):
        return [Baat("OK", "budget hai")]
    return [Baat("KAMI", "koi budget nahi")]

def tags():
    s3, baatein = boto3.client("s3"), []
    for b in s3.list_buckets()["Buckets"]:
        try:
            t = s3.get_bucket_tagging(Bucket=b["Name"])["TagSet"]
        except ClientError as e:
            if e.response["Error"]["Code"] != "NoSuchTagSet":
                raise
            t = []
        kami = sorted(ZAROORI_TAGS - {x["Key"] for x in t})
        if kami:
            baatein.append(Baat("KAMI", f"bucket {b['Name']}: tag nahi "
                                        f"({', '.join(kami)})"))
    return baatein or [Baat("OK", "sab buckets par tag hai")]

JAANCH = [mfa, keys, policies, budget, tags]

def report():
    return [b for f in JAANCH for b in f()]

def exit_code(baatein):
    return int(any(b.level == "KHATRA" for b in baatein))

def main():
    baatein = report()
    for b in baatein:
        print(f"{'[' + b.level + ']':<9}{b.text}")
    bura = sum(b.level != "OK" for b in baatein)
    print(f"{bura} baatein theek karni hain" if bura else "Sab theek")
    return exit_code(baatein)

if __name__ == "__main__":
    sys.exit(main())
```
**Ek kharab account banakar chalao:**
```python
import json
import nakli
import boto3
import chowkidar

iam, s3 = boto3.client("iam"), boto3.client("s3")
iam.create_user(UserName="aman")
for _ in range(2):
    iam.create_access_key(UserName="aman")
iam.create_policy(PolicyName="sab-kuch", PolicyDocument=json.dumps({
    "Version": "2012-10-17",
    "Statement": {"Effect": "Allow", "Action": "*", "Resource": "*"}}))
s3.create_bucket(Bucket="kiska-hai", CreateBucketConfiguration={
    "LocationConstraint": "ap-south-1"})
print("exit code:", chowkidar.main())
```
**Tests:**
```python pytest
import boto3
import pytest
from moto import mock_aws
import chowkidar

@pytest.fixture(autouse=True)
def aws(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "ap-south-1")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "nakli")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "nakli")
    for n in ("AWS_PROFILE", "AWS_ENDPOINT_URL"):
        monkeypatch.delenv(n, raising=False)
    with mock_aws():
        yield

def texts(level):
    return [b.text for b in chowkidar.report() if b.level == level]

def test_khaali_account():
    assert texts("KHATRA") == ["root par MFA nahi"]
    assert "koi budget nahi" in texts("KAMI")

def test_do_key_khatra_ek_key_kami():
    iam = boto3.client("iam")
    iam.create_user(UserName="aman")
    iam.create_access_key(UserName="aman")
    assert "user aman: 1 access key" in texts("KAMI")
    iam.create_access_key(UserName="aman")
    assert "user aman: 2 access key" in texts("KHATRA")

def test_budget_aur_tag_theek():
    boto3.client("budgets").create_budget(
        AccountId="123456789012",
        Budget={"BudgetName": "b", "TimeUnit": "MONTHLY",
                "BudgetType": "COST",
                "BudgetLimit": {"Amount": "5", "Unit": "USD"}})
    s3 = boto3.client("s3")
    s3.create_bucket(Bucket="theek", CreateBucketConfiguration={
        "LocationConstraint": "ap-south-1"})
    s3.put_bucket_tagging(Bucket="theek", Tagging={"TagSet": [
        {"Key": "malik", "Value": "riya"},
        {"Key": "project", "Value": "x"}]})
    assert "budget hai" in texts("OK")
    assert not texts("KAMI")

def test_exit_code():
    assert chowkidar.exit_code([chowkidar.Baat("KAMI", "x")]) == 0
    assert chowkidar.exit_code([chowkidar.Baat("KHATRA", "x")]) == 1
```
Moto mein root ka MFA lagane ka tareeka nahi hai, isliye "MFA hai" wala raasta yahan test nahi hua. Asli account mein is script ko sirf padhne ki ijaazat wala role do (`SecurityAudit` policy). Extra challenge ke liye `list_access_keys` har key ka `CreateDate` deta hai: `purani(create_date, aaj)` alag function banao.
