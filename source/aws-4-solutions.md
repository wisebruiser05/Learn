### Q13.1
300 x 0.4 = **120** environment ek saath. Har ek 1 connection rakhe to 120, database 100 jhelta hai.

Raaste: `ReservedConcurrentExecutions` 80 (baaki ko 429, phir client retry). Ya RDS Proxy beech mein. Ya kaam ko 400 se 200 ms karo: turant 60 rah jaate hain. Likhne wala kaam ho to queue mein dalo aur worker 20 rakho.

### Q13.2
```python
from bulao import Context

def handler(event, context):
    ho_gaya = event.get("shuru", 0)
    for n in event["kaam"][ho_gaya:]:
        if context.get_remaining_time_in_millis() < 2000:
            return {"poora": False, "shuru": ho_gaya}
        context.ms -= 3000                 # har kaam 3 second ka (naatak)
        ho_gaya += 1
    return {"poora": True, "shuru": ho_gaya}

e = {"kaam": list("abcde")}
r = handler(e, Context(10_000))
print(r)
print(handler({**e, "shuru": r["shuru"]}, Context(10_000)))
```

Adhoora jawab lekar kaun dobara bulaye? Step Functions ka loop, ya baaki kaam queue mein. Khud ko bulane wala Lambda mat banao.

### Q13.3
```python
user = None

def galat(event):
    global user
    if "user" in event:
        user = event["user"]
    return f"namaste {user}"

print(galat({"user": "riya"}))
print(galat({}), "<- yeh Aman ki request thi, bina login")

def sahi(event):
    u = event.get("user")              # har request ka apna
    return f"namaste {u}" if u else "login karo"

print(sahi({"user": "riya"}), "|", sahi({}))
```

Environment garam tha, to pichli request ka naam bacha reh gaya. Test mein yeh nahi dikhta, bheed mein dikhta hai.

### Q13.4
```python
import nakli
import boto3

t = boto3.resource("dynamodb").create_table(
    TableName="ek", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])

def ek_baar(key, kaam):
    try:
        t.put_item(Item={"id": key},
                   ConditionExpression="attribute_not_exists(id)")
    except t.meta.client.exceptions.ConditionalCheckFailedException:
        i = t.get_item(Key={"id": key}, ConsistentRead=True).get("Item", {})
        if "jawab" in i:
            return i["jawab"]
        raise RuntimeError("chal raha hai")
    try:
        j = kaam()
    except Exception:
        t.delete_item(Key={"id": key},
                      ConditionExpression="attribute_not_exists(jawab)")
        raise
    t.update_item(Key={"id": key}, UpdateExpression="SET jawab = :j",
                  ExpressionAttributeValues={":j": j})
    return j

n = 0
def kaam():
    global n
    n += 1
    if n == 1:
        raise TimeoutError("bank so raha hai")
    return "kata"

try:
    ek_baar("o1", kaam)
except TimeoutError as e:
    print("pehli:", e)
print("turant doosri:", ek_baar("o1", kaam), "| phir:", ek_baar("o1", kaam))
```

Dhyaan: timeout ka matlab "nahi kata" nahi hai, "pata nahi" hai. Bank ko bhi wahi key bhejo. `rok` wala samay chhota karke yahan hataya, asli code mein dono rakho.

### Q13.5
- (a) Haan. S3 event, chhota kaam.
- (b) Nahi. Container (Fargate), ya API Gateway WebSocket ke saath Lambda.
- (c) Haan. 10 minute 30 ki had ke andar, Scheduler se.
- (d) Nahi. AWS Batch, Fargate, ya MediaConvert (video ki taiyaar service). Ya chhote tukdon mein baant kar.

### Q14.1
- (a) HTTP API. JWT authorizer andar se.
- (b) REST API. API key + usage plan. Login alag se bhi rakho.
- (c) REST API private endpoint ke saath, ya andar ka ALB.

### Q14.2
```python
import json
from bulao import Context, http

orders = {"riya": [{"id": "1", "kitne": 2}]}

def mere(event):
    c = event["requestContext"].get("authorizer", {})
    u = c.get("jwt", {}).get("claims", {}).get("sub")
    if not u:
        return {"statusCode": 401, "body": "{}"}
    return {"statusCode": 200, "body": json.dumps(orders.get(u, []))}

def handler(e, ctx):
    return {"GET /orders": mere}[e["routeKey"]](e)

for u in ("riya", "aman"):
    e = http("GET", "/orders", claims={"sub": u}, query={"user": "riya"})
    print(u, handler(e, Context())["body"])
```

Aman ne `?user=riya` bhi lagaya, code ne dekha hi nahi. User sirf token se.

### Q14.3
```python
import json
from bulao import Context, http

orders, keys = [], {}

def handler(event, context):
    u = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    k = event["headers"].get("idempotency-key")
    if not k:
        return {"statusCode": 400, "body": "Idempotency-Key chahiye"}
    b = event["body"]
    if (u, k) in keys:
        purani, jawab = keys[u, k]
        return jawab if purani == b else {
            "statusCode": 422, "body": "wahi key, alag order"}
    orders.append(json.loads(b))
    jawab = {"statusCode": 201, "body": json.dumps({"no": len(orders)})}
    keys[u, k] = (b, jawab)
    return jawab

def bhejo(d, k="k1"):
    e = http("POST", "/orders", d, claims={"sub": "riya"})
    e["headers"]["idempotency-key"] = k
    r = handler(e, Context())
    print(r["statusCode"], r["body"])

bhejo({"id": 1})
bhejo({"id": 1})
bhejo({"id": 2})
print("bane:", len(orders))
```

Key ke saath user bhi: Aman ka `k1` aur Riya ka `k1` alag. HTTP API headers ke naam chhote akshar mein deta hai. Asli mein `keys` DynamoDB mein, kyunki har environment ki memory alag.

### Q14.4
```python
from bulao import http

def kya(event):
    if event.get("version") == "2.0":
        h = event["requestContext"]["http"]
        return h["method"], event["rawPath"]
    return event["httpMethod"], event["path"]

print(kya(http("GET", "/menu/1")))
print(kya({"version": "1.0", "httpMethod": "POST", "path": "/orders"}))
```

REST API ke event mein `version` khaana hota hi nahi. Isliye `== "2.0"` jaancha, `"version" in event` nahi.

### Q14.5
HTTP API 30 second par haar gaya aur client ko galti di, par Lambda chalta raha aur kaam **poora** kar diya. Client ne retry kiya to do baar ho jayega.

Theek: kaam queue mein dalo, 202 aur id do, client `GET /kaam/{id}` se poochhe. Aur idempotency key. Pehle yeh bhi dekho ki 41 second kyun lag rahe hain.

### Q15.1
- (a) SNS + har team ki SQS (ya EventBridge).
- (b) SQS. Worker ki tadaad par had lagao.
- (c) EventBridge. AWS services ki khabrein wahan khud aati hain.
- (d) SQS FIFO, `MessageGroupId` = khaata number.

### Q15.2
30 second baad message doosre karigar ko bhi dikh jayega. Ek kaam do, teen, das log ek saath karenge, aur `maxReceiveCount` paar hokar DLQ mein bhi chala jayega jabki kaam theek tha.

Ilaaj: visibility 5 minute se kaafi zyada (Lambda ke saath 6 guna). Ya kaam ke beech **heartbeat**: `change_message_visibility` se samay badhate raho. Saath mein kaam idempotent.

### Q15.3
```python
import json
import nakli
import boto3

sqs = boto3.client("sqs")
q = sqs.create_queue(QueueName="kaam", Attributes={
    "VisibilityTimeout": "0"})["QueueUrl"]
for n in (1, -1, 3):
    sqs.send_message(QueueUrl=q, MessageBody=json.dumps(n))

def kaam(n):
    if n < 0:
        raise ValueError("kharab")
    return n

bana = []
r = sqs.receive_message(QueueUrl=q, MaxNumberOfMessages=10)
for m in r["Messages"]:
    try:
        bana.append(kaam(json.loads(m["Body"])))
    except ValueError as e:
        print("chhoda:", e)
        continue                       # delete nahi: wapas aayega
    sqs.delete_message(QueueUrl=q, ReceiptHandle=m["ReceiptHandle"])
r = sqs.receive_message(QueueUrl=q, MaxNumberOfMessages=10)
print("bane:", bana, "| bacha:", [m["Body"] for m in r["Messages"]])
```

Visibility 0 sirf turant dikhane ke liye. Delete hamesha kaam ke **baad**.

### Q15.4
```python
import nakli
import boto3

sqs = boto3.client("sqs")
dlq = sqs.create_queue(QueueName="dlq")["QueueUrl"]
q = sqs.create_queue(QueueName="asli")["QueueUrl"]
for n in range(12):
    sqs.send_message(QueueUrl=dlq, MessageBody=f"m{n}")

def wapas_bhejo(dlq, q, had=1000):
    n = 0
    while n < had:
        m = sqs.receive_message(QueueUrl=dlq,
                                MaxNumberOfMessages=10).get("Messages")
        if not m:
            break
        for x in m:
            sqs.send_message(QueueUrl=q, MessageBody=x["Body"])
            sqs.delete_message(QueueUrl=dlq,
                               ReceiptHandle=x["ReceiptHandle"])
            n += 1
    return n

print("bheje:", wapas_bhejo(dlq, q), "| ab DLQ:", wapas_bhejo(dlq, q))
```

Pehle bhejo, phir delete. Beech mein toota to message do jagah hoga (idempotent worker sambhal lega). Ulta kiya to message kho jata. Asli AWS mein console ka "Start DLQ redrive" ya `start-message-move-task` yahi karta hai.

### Q15.5
```python
import json
import nakli
import boto3

pattern = {"detail": {
    "shehar": ["Jaipur"],
    "rupaye": [{"numeric": [">=", 100, "<=", 500]}],
    "test": [{"exists": False}]}}
ev, sqs = boto3.client("events"), boto3.client("sqs")
q = sqs.create_queue(QueueName="q")["QueueUrl"]
ev.put_rule(Name="r", EventPattern=json.dumps(pattern))
ev.put_targets(Rule="r", Targets=[
    {"Id": "q", "Arn": "arn:aws:sqs:ap-south-1:123456789012:q"}])
for n, d in enumerate([
        {"shehar": "Jaipur", "rupaye": 300},
        {"shehar": "Jaipur", "rupaye": 501},
        {"shehar": "Kota", "rupaye": 300},
        {"shehar": "Jaipur", "rupaye": 300, "test": True}]):
    ev.put_events(Entries=[{"Source": "x", "DetailType": "y",
                            "Detail": json.dumps(d | {"n": n})}])
r = sqs.receive_message(QueueUrl=q, MaxNumberOfMessages=10)
print([json.loads(m["Body"])["detail"]["n"] for m in r["Messages"]])
```

Sirf pehla (0) mila.

### Q16.1
- (a) Khabrein (SNS ya EventBridge). Teams ek doosre ko nahi jaanti.
- (b) Step Functions Standard. Lamba, insaan, itihaas chahiye.
- (c) Seedha code. Naksha yahan sirf bojh.

### Q16.2
```python
import json
import logging
import os
import time
import nakli
import boto3
from moto import mock_aws

os.environ.pop("AWS_ENDPOINT_URL")
logging.getLogger("moto").setLevel(logging.CRITICAL + 1)
mock_aws(config={"stepfunctions": {"execute_state_machine": True}}).start()

naksha = {"StartAt": "Sab", "States": {"Sab": {
    "Type": "Map", "ItemsPath": "$.items", "MaxConcurrency": 3,
    "ResultPath": None, "End": True,
    "ItemProcessor": {"StartAt": "Likho", "States": {"Likho": {
        "Type": "Task", "End": True,
        "Resource": "arn:aws:states:::dynamodb:putItem",
        "Parameters": {"TableName": "khata",
                       "Item": {"id": {"S.$": "$.id"}}}}}}}}}

ddb, sfn = boto3.client("dynamodb"), boto3.client("stepfunctions")
ddb.create_table(
    TableName="khata", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])
arn = sfn.create_state_machine(
    name="sab", definition=json.dumps(naksha),
    roleArn="arn:aws:iam::123456789012:role/x")["stateMachineArn"]
e = sfn.start_execution(stateMachineArn=arn, name="ek", input=json.dumps(
    {"items": [{"id": f"o{n}"} for n in range(5)]}))["executionArn"]
for _ in range(100):
    r = sfn.describe_execution(executionArn=e)
    if r["status"] != "RUNNING":
        break
    time.sleep(0.1)
rows = ddb.scan(TableName="khata")["Items"]
print(r["status"], sorted(i["id"]["S"] for i in rows))
```

### Q16.3
```python
def jaancho(naksha):
    st, dikkat = naksha["States"], []
    if naksha["StartAt"] not in st:
        dikkat.append("StartAt galat")
    for naam, s in st.items():
        agle = [s.get("Next"), s.get("Default")]
        agle += [c["Next"] for c in s.get("Choices", []) + s.get("Catch", [])]
        dikkat += [f"{naam} -> {a} hai hi nahi"
                   for a in agle if a and a not in st]
        if s["Type"] == "Task" and "Catch" not in s:
            dikkat.append(f"{naam} mein Catch nahi")
        if s["Type"] not in ("Succeed", "Fail", "Choice") \
                and not (s.get("Next") or s.get("End")):
            dikkat.append(f"{naam} ke baad kya?")
    return dikkat

print(jaancho({"StartAt": "A", "States": {
    "A": {"Type": "Task", "Next": "B", "Catch": [{"Next": "Z"}]},
    "B": {"Type": "Task", "End": True},
    "C": {"Type": "Pass"}}}))
```

`safar.json` par chalao to `StockWapas` pakda jayega: usme Catch nahi hai. Yeh asli sawaal hai: **ulta kadam** bhi fail ho gaya to? Retry zyada baar, phir insaan ko alarm.

### Q16.4
`"TimeoutSeconds": 86400`. Us ke baad `States.Timeout` galti banti hai, `Catch` mein `States.ALL` use pakadta hai, `StockWapas`, phir `NahiHua`. Malik chup raha to laddu hamesha ke liye atka nahi.

### Q16.5
Kadam: hotel book, train book, cab book (fail). Ulte kadam **ulte kram** mein: train cancel, hotel cancel, phir user ko batao.

Har ulta kadam bhi idempotent, retry ke saath. Aur socho: train cancel par paisa kat-ta hai? Tab cab pehle book karo. Jo kadam ulta karna mehnga ho, use **sabse baad** mein rakho.

### Q17.1
- (a) Env var. Secret nahi hai.
- (b) Secrets Manager (ya Parameter Store SecureString agar haath se badalte ho).
- (c) Secrets Manager, RDS ka apna managed password.
- (d) Kahin nahi. Lambda ka role.

### Q17.2
```python
class Mana(Exception):
    pass

def malik_chahiye(claims):
    g = claims.get("cognito:groups") or []
    if isinstance(g, str):             # HTTP API se "[a b]" jaisi string
        g = g.strip("[]").replace(",", " ").split()
    if "malik" not in g:
        raise Mana()

for c in ({"cognito:groups": ["malik"]}, {"cognito:groups": "[malik staff]"},
          {"cognito:groups": ["nakli-malik"]}, {}):
    try:
        malik_chahiye(c)
        print("andar")
    except Mana:
        print("mana")
```

List mein poora naam milaya. String mein seedha `"malik" in g` likhte to `nakli-malik` bhi andar aa jata. API Gateway claims ko string bana kar de sakta hai, isliye dono shakal sambhali.

### Q17.3
```python
class Secret:
    def __init__(self, laao, umar, ab):
        self.laao, self.umar, self.ab, self.kab = laao, umar, ab, None

    def lo(self):
        if self.kab is None or self.ab() - self.kab > self.umar:
            self.value, self.kab = self.laao(), self.ab()
        return self.value

samay, khola = [0], []
s = Secret(lambda: khola.append(samay[0]) or "p", 300, lambda: samay[0])
for t in (0, 100, 300, 301, 500, 602):
    samay[0] = t
    s.lo()
print("kab-kab khuli:", khola)
```

0 par, 301 par (300 se zyada), 602 par. Ghadi bahar se dene se test ko sach mein 5 minute rukna nahi pada.

### Q17.4
Access token ek signed parchi hai. API sirf signature aur `exp` dekhti hai, Cognito se nahi poochhti. Isliye logout ka pata nahi.

1. Token ki umar chhoti (5 se 15 minute), refresh token turant radd (`global-sign-out`).
2. Bahut zaroori kaam (paisa) par har baar pooch lo: radd kiye gaye `jti` ki chhoti list DynamoDB ya Redis mein, TTL ke saath.

### Q17.5
1. `GenerateDataKey`: khuli chaabi aur band chaabi dono milti hain.
2. Khuli chaabi se file ko tukdon mein AES-GCM se encrypt karo.
3. Encrypted file ke saath **band** chaabi rakho.
4. Khuli chaabi memory se hatao. Bas file likhne tak uski zaroorat thi.

Asli mein khud mat likho: S3 ka SSE-KMS, ya **AWS Encryption SDK**.

### R4.1
Faida: model, client, secret, menu jaisi cheez jo sabke liye same hai. Khatra: user ka data, aur woh cheez jo badalti hai (purana dikhega). Aur har environment ki apni cache hai, ek mein mitaya to doosre mein bachi hai.

### R4.2
30 second baad message doosre Lambda ko bhi milega jabki pehla chal raha hai. Lambda mapping banate waqt AWS yeh rok deta hai, par baad mein function timeout badhaya to nahi rokta. Queue pehle badhao, phir function.

### R4.3
API Gateway ka stage ya route throttle, account ki API Gateway had, WAF ka rate rule. Lambda ki concurrency bhari ho to bhi galti aati hai. Metrics dekh kar pehchano kaunsi parat.

### R4.4
Lambda ya database band ho to message queue mein **ruka** rahta hai (14 din tak), apni raftaar se nikalta hai, DLQ saaf dikhta hai, aur `batchItemFailures`. Seedha wala chhota aur kam zaroori kaam ke liye theek.

### R4.5
Task ka jawab poore input ki **jagah** le leta hai. Agla kadam jo `$.order` dhoondhta hai use nahi milta, machine fail. `ResultPath: null` ya `"$.kuch"` likho.

### R4.6
ID token app ko batata hai ki user kaun hai. API ke liye access token hai, jisme `client_id` aur scope hote hain. API `token_use` jaanch nahi rahi, matlab doosri jagah ke liye bana pass bhi chal raha hai.

### R4.7
```python
import nakli
import boto3

t = boto3.resource("dynamodb").create_table(
    TableName="dekhe", BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])

def pehli_baar(mid):
    try:
        t.put_item(Item={"id": mid},
                   ConditionExpression="attribute_not_exists(id)")
        return True
    except t.meta.client.exceptions.ConditionalCheckFailedException:
        return False

print([pehli_baar(m) for m in ("m1", "m2", "m1")])
```

Kami: `put` ke baad kaam se pehle mare to message kho gaya. Isliye jahan ho sake nishaan aur kaam **ek transaction** mein (Project 4 dekho).

### R4.8
Order DynamoDB mein (order + "email baaki" ek transaction mein) -> stream ya outbox -> SNS -> **email queue** (SQS, 4 din tak rakhe) -> Lambda -> email service.

Service band: Lambda fail, message wapas queue mein, visibility ke hisaab se dobara. `maxReceiveCount` itna ho ki 1 ghanta nikal jaye, ya fail par visibility badhate jao. Phir DLQ aur alarm. Email bhejne ko idempotent rakho, warna 1 ghante baad 5 email jayenge.

### P4
```python file=common.py
import boto3
from botocore.exceptions import ClientError

ddb, sqs = boto3.client("dynamodb"), boto3.client("sqs")
TABLE, QUEUE = "mithai-line", "mithai-kaam"

def k(pk, sk="-"):
    return {"pk": {"S": pk}, "sk": {"S": sk}}

def lo(pk, sk="-"):
    return ddb.get_item(TableName=TABLE, Key=k(pk, sk),
                        ConsistentRead=True).get("Item")

def saath(*items):
    """Transaction. Fail to kaunsa hissa, uski list lautao."""
    try:
        ddb.transact_write_items(TransactItems=list(items))
        return None
    except ClientError as e:
        kyun = [r.get("Code") for r in
                e.response.get("CancellationReasons", [])]
        if "ConditionalCheckFailed" not in kyun:
            raise
        return kyun

def put(item):
    return {"Put": {"TableName": TABLE, "Item": item,
                    "ConditionExpression": "attribute_not_exists(pk)"}}

def badlo(key, expr, cond, **v):
    return {"Update": {
        "TableName": TABLE, "Key": key, "UpdateExpression": expr,
        "ConditionExpression": cond,
        "ExpressionAttributeValues": {f":{a}": b for a, b in v.items()}}}
```

```python file=api.py
import json
import uuid
from common import QUEUE, TABLE, ddb, k, lo, put, saath, sqs

def jawab(status, d):
    return {"statusCode": status, "body": json.dumps(d),
            "headers": {"content-type": "application/json"}}

def bhejo():
    """Outbox: baaki message queue mein, phir nishaan hatao."""
    url = sqs.get_queue_url(QueueName=QUEUE)["QueueUrl"]
    r = ddb.query(TableName=TABLE, KeyConditionExpression="pk = :p",
                  ExpressionAttributeValues={":p": {"S": "BAAKI"}})
    for i in r["Items"]:
        sqs.send_message(QueueUrl=url, MessageBody=json.dumps(
            {"order": i["sk"]["S"]}))
        ddb.delete_item(TableName=TABLE, Key=k("BAAKI", i["sk"]["S"]))
    return len(r["Items"])

def naya(event, user):
    key = event["headers"].get("idempotency-key")
    try:
        d = json.loads(event.get("body") or "")
        cheez, kitne = d["cheez"], d["kitne"]
    except (ValueError, KeyError, TypeError):
        return jawab(400, {"galti": "cheez aur kitne chahiye"})
    if not key or not isinstance(cheez, str) \
            or type(kitne) is not int or not 1 <= kitne <= 50:
        return jawab(422, {"galti": "key, cheez ya kitne galat"})
    oid, sach = uuid.uuid4().hex, f"{cheez}:{kitne}"
    kyun = saath(
        put({**k(f"KEY#{user}#{key}"), "oid": {"S": oid},
             "sach": {"S": sach}}),
        put({**k(f"ORDER#{oid}"), "user_": {"S": user},
             "cheez": {"S": cheez}, "kitne": {"N": str(kitne)},
             "halat": {"S": "aaya"}}),
        put(k("BAAKI", oid)))
    if kyun:
        purana = lo(f"KEY#{user}#{key}")
        if purana["sach"]["S"] != sach:
            return jawab(422, {"galti": "wahi key, alag order"})
        oid = purana["oid"]["S"]
    try:
        bhejo()                 # na ho paya to samay wala Lambda bhejega
    except Exception as e:
        print(json.dumps({"level": "warn", "kya": repr(e)[:80]}))
    return jawab(202, {"id": oid, "halat": "aaya"})

def dekho(event, user):
    o = lo("ORDER#" + event["pathParameters"]["id"])
    if not o or o["user_"]["S"] != user:
        return jawab(404, {"galti": "nahi mila"})
    return jawab(200, {"halat": o["halat"]["S"]})

ROUTES = {"POST /orders": naya, "GET /orders/{id}": dekho}

def handler(event, context):
    user = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    return ROUTES[event["routeKey"]](event, user)
```

```python file=worker.py
import json
from common import badlo, k, lo, saath

def ek(oid):
    o = lo("ORDER#" + oid)
    if not o or o["halat"]["S"] != "aaya":
        return                              # do baar aaya message
    aaya, order = {"S": "aaya"}, k("ORDER#" + oid)
    kyun = saath(
        badlo(order, "SET halat = :n", "halat = :a",
              n={"S": "taiyaar"}, a=aaya),
        badlo(k("STOCK#" + o["cheez"]["S"]), "SET bacha = bacha - :k",
              "bacha >= :k", k=o["kitne"]))
    if kyun and kyun[0] != "ConditionalCheckFailed":     # stock ne roka
        saath(badlo(order, "SET halat = :n", "halat = :a",
                    n={"S": "nahi_bacha"}, a=aaya))

def handler(event, context):
    fail = []
    for r in event["Records"]:
        try:
            ek(json.loads(r["body"])["order"])
        except Exception as e:
            print(json.dumps({"level": "error", "m": r["messageId"],
                              "kya": type(e).__name__}))
            fail.append({"itemIdentifier": r["messageId"]})
    return {"batchItemFailures": fail}
```

```python pytest
import json
import os

for n in ("AWS_PROFILE", "AWS_ENDPOINT_URL"):
    os.environ.pop(n, None)
os.environ.update(AWS_DEFAULT_REGION="ap-south-1",
                  AWS_ACCESS_KEY_ID="nakli", AWS_SECRET_ACCESS_KEY="nakli")
import pytest
from moto import mock_aws
import api
import worker
from bulao import Context, http, sqs as sqs_event
from common import QUEUE, TABLE, ddb, k, lo, sqs

@pytest.fixture(autouse=True)
def aws():
    with mock_aws():
        ddb.create_table(
            TableName=TABLE, BillingMode="PAY_PER_REQUEST",
            KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"},
                       {"AttributeName": "sk", "KeyType": "RANGE"}],
            AttributeDefinitions=[{"AttributeName": n, "AttributeType": "S"}
                                  for n in ("pk", "sk")])
        ddb.put_item(TableName=TABLE, Item={
            **k("STOCK#laddu"), "bacha": {"N": "5"}})
        sqs.create_queue(QueueName=QUEUE)
        yield

def post(kitne=2, key="k1", user="riya"):
    e = http("POST", "/orders", {"cheez": "laddu", "kitne": kitne},
             claims={"sub": user})
    e["headers"]["idempotency-key"] = key
    r = api.handler(e, Context())
    return r["statusCode"], json.loads(r["body"])

def get(oid, user="riya"):
    r = api.handler(http("GET", "/orders/x", claims={"sub": user},
                         params={"id": oid}, route="GET /orders/{id}"),
                    Context())
    return r["statusCode"], json.loads(r["body"])

def queue():
    u = sqs.get_queue_url(QueueName=QUEUE)["QueueUrl"]
    r = sqs.receive_message(QueueUrl=u, MaxNumberOfMessages=10)
    return [json.loads(m["Body"]) for m in r.get("Messages", [])]

def bacha():
    return int(lo("STOCK#laddu")["bacha"]["N"])

def test_poora_safar():
    status, d = post()
    assert status == 202
    assert worker.handler(sqs_event(*queue()), None) == {
        "batchItemFailures": []}
    assert get(d["id"]) == (200, {"halat": "taiyaar"}) and bacha() == 3

def test_post_do_baar():
    assert post() == post()
    assert len(queue()) == 1
    assert post(kitne=9)[0] == 422

def test_message_do_baar():
    post()
    m = queue()[0]
    worker.handler(sqs_event(m, m), None)
    worker.handler(sqs_event(m), None)
    assert bacha() == 3

def test_stock_khatam():
    _, a = post(4, "k1")
    _, b = post(4, "k2")
    worker.handler(sqs_event({"order": a["id"]}, {"order": b["id"]}), None)
    assert get(b["id"])[1]["halat"] == "nahi_bacha" and bacha() == 1

def test_doosra_user():
    assert get(post()[1]["id"], "aman")[0] == 404

def test_queue_band_phir_chalu():
    sqs.delete_queue(QueueUrl=sqs.get_queue_url(
        QueueName=QUEUE)["QueueUrl"])
    status, d = post()
    assert status == 202                     # order phir bhi pakka
    sqs.create_queue(QueueName=QUEUE)
    assert api.bhejo() == 1 and queue() == [{"order": d["id"]}]

def test_ek_kharab():
    r = worker.handler(sqs_event({"ulta": 1}), None)
    assert r == {"batchItemFailures": [{"itemIdentifier": "m1"}]}
```

- Queue band thi, tab bhi 202. Order aur `BAAKI` nishaan ek saath likhe gaye. Baad mein `bhejo` ne pahuncha diya.
- `bhejo` message bhej kar delete se pehle mare to message do baar jayega. Koi baat nahi, worker idempotent hai.
- `kyun[0]` order wala hissa, `kyun[1]` stock wala. Order pehle hi nipat chuka ho to kuch mat karo. Stock ne roka to `nahi_bacha`, exception nahi, isliye retry nahi.
- `BAAKI` sab orders ka ek hi PK hai. Bahut bheed mein garam khaana banega (Chapter 11). Tab `BAAKI#0` se `BAAKI#9` tak baanto, ya extra challenge wala stream.
- Extra challenge: stream lagaya to `BAAKI` item, `bhejo`, aur samay wala Lambda, teeno hat jaate hain. Database ka badlaav hi message hai.
