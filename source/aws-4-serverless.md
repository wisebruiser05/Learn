# Part 4: Bina server ke

## 13. Lambda: bulao tab aaye

### Kahani
Ghar mein 24 ghante ka naukar rakhna mehnga hai. Mistri ko bulao: aata hai, nal theek karta hai, kaam ke minute ka paisa leta hai, chala jata hai. Pehli baar aane mein thodi der lagti hai (auzaar nikaalna). Usi din dobara bulao to turant shuru. Par mistri tumhare ghar mein apna saamaan nahi chhodta.

### Matlab kya hai
- **Lambda** = tumhara function, jo kisi ghatna par chalta hai. Server tum nahi dekhte. Paisa request aur chalne ke samay x memory ka.
- **Handler** = woh function jise Lambda bulata hai: `handler(event, context)`.
- **Trigger** = kaun bulata hai: API Gateway, SQS, S3, EventBridge, samay.
- **Environment** = chhoti band machine jismein tumhara code chalta hai. Ek samay ek kaam.
- **Cold start** = naya environment: code lana, Python shuru, imports. **Warm** = pehle se khula environment dobara mila.
- **Memory** = 128 MB se 10,240 MB. CPU bhi memory ke saath badhta hai: 1,769 MB par ek poora vCPU.
- **Timeout** = kitni der ke baad kaat do. Ab zyada se zyada 30 minute (pehle 15 tha, purane blog wahi kehte hain).
- **Layer** = baantne wala packet: library ya common code. Ek function mein 5 tak.
- **Concurrency** = ek saath kitne chal rahe hain.
- **Idempotent** = do baar chalao, asar ek baar.

2026 mein Lambda ke do roop hain: **Event Functions** (yeh chapter, ek ghatna par ek handler) aur **Web Functions** (poora HTTP server, jaisa FastAPI). Lambi kahani ke liye **durable functions** bhi hain (Chapter 16).

### Code
```python file=app.py
import json
import os

print("COLD: saamaan jod raha hoon")        # environment mein ek hi baar
RATE = int(os.environ.get("CHAI_RATE", "10"))
ginti = 0                                    # khatarnaak! neeche dekho

def handler(event, context):
    global ginti
    ginti += 1
    cup = int(event["cup"])
    print(json.dumps({"msg": "bill bana", "cup": cup,
                      "request": context.aws_request_id}))
    return {"rupaye": cup * RATE, "is_environment_mein": ginti}
```

Lambda ka naatak karne ke liye chhota madadgaar. Aage bhi kaam aayega:

```python lib=bulao.py
"""Lambda aur API Gateway ka naatak: sahi shakal ka event banao."""
import json
import uuid

class Context:
    function_name = "practice"
    memory_limit_in_mb = 256

    def __init__(self, ms=10_000):
        self.aws_request_id = str(uuid.UUID(int=1))
        self.ms = ms

    def get_remaining_time_in_millis(self):
        return self.ms

def http(method, path, body=None, claims=None, query=None, params=None,
         route=None):
    """HTTP API ka event, payload format 2.0."""
    r = {"http": {"method": method, "path": path, "sourceIp": "1.2.3.4"},
         "requestId": "req-1", "stage": "$default"}
    if claims:
        r["authorizer"] = {"jwt": {"claims": claims, "scopes": None}}
    e = {"version": "2.0", "routeKey": route or f"{method} {path}",
         "rawPath": path, "headers": {"content-type": "application/json"},
         "requestContext": r, "isBase64Encoded": False}
    if query:
        e["queryStringParameters"] = query
    if params:
        e["pathParameters"] = params
    if body is not None:
        e["body"] = json.dumps(body)
    return e

def sqs(*bodies):
    return {"Records": [
        {"messageId": f"m{n}", "eventSource": "aws:sqs",
         "body": json.dumps(b), "attributes": {
             "ApproximateReceiveCount": "1"}}
        for n, b in enumerate(bodies, 1)]}
```

```python
from bulao import Context
import app

for cup in (2, 5):
    print(app.handler({"cup": cup}, Context()))
```

**Banana.** Zip, role, function, version, alias:

```python
import io
import json
import zipfile
import nakli
import boto3

iam, lam = boto3.client("iam"), boto3.client("lambda")
role = iam.create_role(
    RoleName="chai-fn", AssumeRolePolicyDocument=json.dumps({
        "Version": "2012-10-17", "Statement": [{
            "Effect": "Allow", "Action": "sts:AssumeRole",
            "Principal": {"Service": "lambda.amazonaws.com"}}]})
)["Role"]["Arn"]
iam.attach_role_policy(
    RoleName="chai-fn", PolicyArn="arn:aws:iam::aws:policy/"
    "service-role/AWSLambdaBasicExecutionRole")      # sirf log likhna

dabba = io.BytesIO()
with zipfile.ZipFile(dabba, "w") as z:
    z.write("app.py")
f = lam.create_function(
    FunctionName="chai", Runtime="python3.14", Handler="app.handler",
    Role=role, Code={"ZipFile": dabba.getvalue()}, Architectures=["arm64"],
    MemorySize=256, Timeout=10, Publish=True,
    Environment={"Variables": {"CHAI_RATE": "12"}})
lam.create_alias(FunctionName="chai", Name="live",
                 FunctionVersion=f["Version"])
lam.put_function_concurrency(FunctionName="chai",
                             ReservedConcurrentExecutions=20)
print(f["Runtime"], f["MemorySize"], "MB, timeout", f["Timeout"])
print(lam.get_alias(FunctionName="chai", Name="live")["AliasArn"])
```

Moto ka `invoke` Docker maangta hai, isliye handler hum **seedha** bulate hain. Asli mein:

```sh norun
aws lambda invoke --function-name chai:live \
  --cli-binary-format raw-in-base64-out \
  --payload '{"cup": 3}' jawab.json
```

**Kitne chahiye, kitna kharcha?** Ek environment ek samay ek kaam karta hai:

```python
def ek_saath(per_second, second): return per_second * second

print("ek saath:", ek_saath(100, 0.2), "|", ek_saath(100, 3))

GB_S, REQ = 0.0014, 0.017      # nakli daam: rupaye per GB-second, per 1000

def kharcha(lakh, mb, second):
    n = lakh * 100_000
    return n * mb / 1024 * second * GB_S + n / 1000 * REQ

for mb, s in ((128, 2.0), (512, 0.5), (1769, 0.15), (3538, 0.14)):
    print(f"{mb:>5} MB {s:>5}s  Rs {kharcha(10, mb, s):>6.0f}")
```

**Do baar bulaya gaya to?** Order ka paisa ek hi baar kate:

```python file=pay.py
import json
import time
import nakli
import boto3
from botocore.exceptions import ClientError

ddb = boto3.client("dynamodb")
TABLE = "ek-baar"
bank = []                                 # asli mein payment company

def ek_baar(key, kaam, ab=time.time, umar=3600, rok=60):
    """Pehle daawa likho, phir kaam, phir jawab yaad rakho."""
    try:
        ddb.put_item(
            TableName=TABLE,
            Item={"id": {"S": key}, "rok": {"N": str(int(ab() + rok))},
                  "khatam": {"N": str(int(ab() + umar))}},
            ConditionExpression="attribute_not_exists(id) OR "
            "(attribute_not_exists(jawab) AND rok < :ab)",
            ExpressionAttributeValues={":ab": {"N": str(int(ab()))}})
    except ddb.exceptions.ConditionalCheckFailedException:
        i = ddb.get_item(TableName=TABLE, Key={"id": {"S": key}},
                         ConsistentRead=True)["Item"]
        if "jawab" in i:
            return json.loads(i["jawab"]["S"])
        raise RuntimeError("abhi chal raha hai, baad mein aao")
    jawab = kaam()
    ddb.update_item(
        TableName=TABLE, Key={"id": {"S": key}},
        UpdateExpression="SET jawab = :j",
        ExpressionAttributeValues={":j": {"S": json.dumps(jawab)}})
    return jawab

def handler(event, context):
    def kaam():
        bank.append(event["rupaye"])
        return {"order": event["order"], "kata": event["rupaye"]}
    return ek_baar("pay#" + event["order"], kaam)
```

```python
from bulao import Context
from pay import TABLE, bank, ddb, handler

ddb.create_table(
    TableName=TABLE, BillingMode="PAY_PER_REQUEST",
    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}])
e = {"order": "o1", "rupaye": 250}
for _ in range(3):
    print(handler(e, Context()))
print("bank se kitni baar kata:", len(bank))
```

### Line by line
- `COLD` ek hi baar chhapa, do bulane par bhi. Isliye boto3 client, database connection, model: sab **handler ke bahar** banao.
- `ginti` 2 ho gayi: environment ki memory agli request ko mil sakti hai. User ka data global mein rakha to **doosre user** ko dikh sakta hai.
- `/tmp` bhi isi tarah bacha rahta hai, par bharosa mat karo. Environment kabhi bhi mit sakta hai.
- Role ko sirf log likhne ki ijaazat. Table chahiye to usi table ki.
- **Version** pakki photo hai, **alias** (`live`) naam ki parchi. Rollback = parchi purane version par.
- `ReservedConcurrentExecutions=20`: 20 se zyada ek saath nahi. Database bhi bachta hai, bill bhi.
- 100 request per second, 0.2 second ka kaam: 20 environment. Wahi 3 second ka: 300. Kaam dheema hua to ginti badhi, aur account ki had aa sakti hai.
- Memory wali table: 128 MB sasta nahi nikla. 512 MB par kaam 4 guna tez, daam wahi. 1769 ke baad ek dhaage wala kaam aur tez nahi hota, sirf mehnga. **AWS Lambda Power Tuning** yeh naap kar deta hai.
- `ek_baar`: teen baar bulaya, bank se ek baar kata, jawab teeno baar same.
- `rok`: agar function beech mein mar gaya to 60 second baad koi aur utha sakta hai. Par paisa kat kar mara ho to? Isliye payment company ko bhi **wahi key** do. Poori raksha dono taraf se hoti hai. Asli kaam mein Powertools ki idempotency utility dekho.

**Kaun kaise bulata hai, aur fail hone par kya hota hai:**

| Tareeka | Misaal | Fail hua to |
|---|---|---|
| Synchronous | API Gateway | galti caller ko, retry uska kaam |
| Asynchronous | S3, SNS, EventBridge | Lambda khud 2 baar aur, phir **on-failure destination** ya DLQ |
| Poll | SQS, streams | queue mein wapas |

**Cold start kam karna:** package chhota, bhaari import sirf jahan chahiye, memory thodi zyada. **SnapStart** taiyaar halat ki photo se shuru karta hai (Python 3.12 se upar, Java, .NET). **Provisioned concurrency** kuch environment hamesha garam rakhta hai, uska paisa bhi hamesha.

Lambda **kab nahi**: hamesha bhaari chalta kaam (container sasta), 30 minute se lamba, bahut kam latency jahan cold start na chale.

### Galti mat karna
- Lambda jo usi S3 prefix ya queue mein likhe jisse chala tha. Chakkar. AWS kuch chakkar 16 baar ke baad rok deta hai, bharosa mat karo.
- Function ko VPC mein bina wajah daalna. Internet ke liye NAT chahiye, NAT ka bill lagta hai.
- Timeout ko bahar wale call se chhota rakhna. HTTP timeout 5 second, function 10.
- `event` poora log karna. Usme password aur phone number hote hain.
- Purana runtime chhod dena. Python 3.10 ab support se bahar hai.

### Yaad rakho
Bhaari saamaan handler ke bahar, user ka data kabhi nahi. Do baar bulaya jaoge, isliye kaam idempotent ho.

### Practice
Q13.1 300 request per second, har ek 400 ms. Kitne environment? Database 100 connection jhelta hai. Kya karoge?
Q13.2 Handler likho jo `context` se bacha samay dekhe aur 2 second bachne par ruk jaye, aur batata ho kahan tak pahuncha.
Q13.3 Yeh global kyun galat hai: `user = None` jise handler set karta hai? Do request bula kar leak dikhao, phir theek karo.
Q13.4 `ek_baar` mein kaam exception de to agli koshish 60 second rukti hai. Badlo ki fail hone par daawa turant hate.
Q13.5 Kaunsa kaam Lambda par, kaunsa nahi: (a) photo chhoti karna, (b) 24 ghante ka chat server, (c) raat ka 10 minute ka report, (d) 5 ghante ki video encoding.

## 14. API Gateway: darwaze ka chowkidar

### Kahani
Badi society ke gate par chowkidar: naam poochta hai, pass dekhta hai, sahi building ka raasta batata hai, aur ek saath 50 log aa jayein to kehta hai "ruko". Ghar ke andar wale sirf apna kaam karte hain. API Gateway wahi gate hai.

### Matlab kya hai
- **API Gateway** = tumhare API ka gate. Aage HTTPS, peeche Lambda ya koi aur service.
- **HTTP API** = naya, sasta, seedha. Zyada-tar ke liye yahi. **REST API** = purana, zyada features: API key, har client ki had, request jaanch, cache, WAF, private API. **WebSocket API** = do taraf baat.
- **Route** = `GET /menu/{id}` kis Lambda ko jaye. **Stage** = kaunsa roop (`$default`, `prod`).
- **Lambda proxy** = poori request ek event ban kar Lambda ko, Lambda ka jawab seedha client ko. HTTP API ka event **format 2.0** hai.
- **Authorizer** = pass jaanchne wala. **JWT authorizer** Cognito ya kisi OIDC ke token khud jaanchta hai.
- **Throttling** = per second kitni request. Zyada par 429.
- **CORS** = browser ka niyam: kaunsi website is API ko bula sakti hai (FastAPI book mein padha tha).

| | HTTP API | REST API |
|---|---|---|
| Daam | kam | zyada |
| JWT jaanch | andar se | Cognito ya Lambda authorizer |
| API key, usage plan | nahi | haan |
| WAF seedha | nahi | haan |
| Timeout | 30 second tak | 29 second default |

Request zyada se zyada 10 MB. Isse badi file: presigned URL (Chapter 9).

### Code
Ek Lambda, chhota sa router. Har route alag Lambda bhi ho sakta hai:

```python file=api.py
import base64
import json

MENU = {"1": {"naam": "chai", "rupaye": 10},
        "2": {"naam": "samosa", "rupaye": 15}}
orders = {}                                 # asli mein DynamoDB

class Galti(Exception):
    def __init__(self, status, msg):
        self.status, self.msg = status, msg

def jawab(status, data):
    return {"statusCode": status,
            "headers": {"content-type": "application/json"},
            "body": json.dumps(data)}

def body(event):
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw)
    try:
        d = json.loads(raw)
    except ValueError:
        raise Galti(400, "JSON sahi nahi")
    if not isinstance(d, dict):
        raise Galti(400, "object chahiye")
    return d

def user(event):
    # Token gateway jaanch chuka hai. Body se user KABHI mat lo
    a = event["requestContext"].get("authorizer", {})
    try:
        return a["jwt"]["claims"]["sub"]
    except KeyError:
        raise Galti(401, "login karo")

def menu(event):
    m = MENU.get(event["pathParameters"]["id"])
    if not m:
        raise Galti(404, "nahi mila")
    return jawab(200, m)

def naya_order(event):
    u, d = user(event), body(event)
    kitne = d.get("kitne")
    if d.get("id") not in MENU or type(kitne) is not int \
            or not 1 <= kitne <= 20:
        raise Galti(422, "id ya kitne galat")
    orders.setdefault(u, []).append(d)
    return jawab(201, {"order": len(orders[u]), "user": u})

ROUTES = {"GET /menu/{id}": menu, "POST /orders": naya_order}

def handler(event, context):
    try:
        return ROUTES[event["routeKey"]](event)
    except Galti as g:
        return jawab(g.status, {"galti": g.msg})
    except Exception as e:
        print(json.dumps({"level": "error", "kya": repr(e),
                          "request": context.aws_request_id}))
        return jawab(500, {"galti": "hamari taraf se dikkat",
                           "request": context.aws_request_id})
```

```python
from bulao import Context, http
from api import handler

def dekho(e):
    r = handler(e, Context())
    print(r["statusCode"], r["body"])

riya = {"sub": "riya"}
dekho(http("GET", "/menu/1", route="GET /menu/{id}", params={"id": "1"}))
dekho(http("GET", "/menu/9", route="GET /menu/{id}", params={"id": "9"}))
dekho(http("POST", "/orders", {"id": "1", "kitne": 2}, claims=riya))
dekho(http("POST", "/orders", {"id": "1", "kitne": 2}))
dekho(http("POST", "/orders", {"id": "1", "kitne": True}, claims=riya))
```

Gate banana: API, authorizer, integration, routes, stage:

```python
import nakli
import boto3

gw = boto3.client("apigatewayv2")
api = gw.create_api(
    Name="chai", ProtocolType="HTTP", CorsConfiguration={
        "AllowOrigins": ["https://chai.example.com"],
        "AllowMethods": ["GET", "POST"],
        "AllowHeaders": ["authorization", "content-type"],
        "MaxAge": 600})["ApiId"]
pool = "https://cognito-idp.ap-south-1.amazonaws.com/ap-south-1_abc"
auth = gw.create_authorizer(
    ApiId=api, Name="cognito", AuthorizerType="JWT",
    IdentitySource=["$request.header.Authorization"],
    JwtConfiguration={"Issuer": pool, "Audience": ["web-app-id"]}
)["AuthorizerId"]
peeche = gw.create_integration(
    ApiId=api, IntegrationType="AWS_PROXY", PayloadFormatVersion="2.0",
    TimeoutInMillis=10_000, IntegrationUri="arn:aws:lambda:"
    "ap-south-1:123456789012:function:chai:live")["IntegrationId"]
target = f"integrations/{peeche}"
gw.create_route(ApiId=api, RouteKey="GET /menu/{id}", Target=target)
gw.create_route(ApiId=api, RouteKey="POST /orders", Target=target,
                AuthorizationType="JWT", AuthorizerId=auth)
gw.create_stage(
    ApiId=api, StageName="$default", AutoDeploy=True,
    DefaultRouteSettings={"ThrottlingRateLimit": 50,
                          "ThrottlingBurstLimit": 100})

for r in sorted(gw.get_routes(ApiId=api)["Items"],
                key=lambda r: r["RouteKey"]):
    print(f"{r['RouteKey']:<16}", r.get("AuthorizationType", "NONE"))
```

Is khule API ko dhoondhne wala chhota jaasoos, CI mein chalao:

```python
import nakli
import boto3

KHULE_OK = {"GET /menu/{id}"}
gw = boto3.client("apigatewayv2")
for a in gw.get_apis()["Items"]:
    khule = {r["RouteKey"] for r in gw.get_routes(ApiId=a["ApiId"])["Items"]
             if r.get("AuthorizationType", "NONE") == "NONE"}
    print(a["Name"], "bina pass:", sorted(khule),
          "| galat:", sorted(khule - KHULE_OK))
```

**Throttling kaise kaam karti hai:** balti mein token. Rate se bharti hai, burst uski gehraai:

```python
class Balti:
    def __init__(self, rate, burst):
        self.rate, self.burst, self.tok, self.pichla = rate, burst, burst, 0

    def aane_do(self, t):
        self.tok = min(self.burst,
                       self.tok + (t - self.pichla) * self.rate)
        self.pichla = t
        if self.tok < 1:
            return False
        self.tok -= 1
        return True

b = Balti(rate=2, burst=5)
print("ek saath 8 :", [int(b.aane_do(0)) for _ in range(8)])
print("1 sec baad 4:", [int(b.aane_do(1)) for _ in range(4)])
```

### Line by line
- `routeKey` API Gateway khud bharta hai: kis route se mila. Path khud mat kaato.
- User `claims["sub"]` se. Body mein `"user": "aman"` likh kar koi Aman nahi ban sakta.
- `type(kitne) is not int`: `True` bhi Python mein int hai, isliye `isinstance` se nikal jata. Asli app mein Pydantic lagao.
- 500 mein andar ki baat nahi, sirf request id. Wahi id log mein hai.
- Lambda phata aur kuch na lautaya to gateway khud **500 Internal Server Error** deta hai. Lambda 30 second se zyada le to client ko galti milti hai, **par Lambda chalta rahta hai**. Lamba kaam: queue mein dalo, turant 202 do.
- Bina token wali request asli mein Lambda tak aati hi nahi, gateway hi 401 deta hai. Code ki jaanch doosra taala hai, agar kabhi koi route bina authorizer ke bana de.
- Permission alag se: API Gateway ko `lambda:InvokeFunction` ki ijaazat (`aws lambda add-permission`) chahiye. Bhoolne par 500 aata hai aur Lambda ke log khaali.
- Balti: pehle 5 paas, 3 ko 429. Ek second mein 2 token bhare, to 2 paas.
- Moto routes banata hai, par bulane par asli gate ki tarah roktaa nahi. Token aur throttling asli stage par jaancho.

Throttling sab ka milakar hai: HTTP API mein ek badmaash user baaki sabki had kha sakta hai. Har user ki had chahiye to REST API ka **usage plan** (API key ke saath), WAF ka rate rule, ya apne code mein Redis ki ginti.

Aur raaste: **Function URL** (Lambda ka seedha pata, muft, bina gate ki suvidha), **ALB** (Chapter 7), **AppSync** (GraphQL).

### Galti mat karna
- API key ko login samajhna. Woh sirf ginti aur had ke liye hai.
- `AllowOrigins: ["*"]` saath mein credentials. Browser mana karega, aur theek karega.
- CORS ko suraksha samajhna. `curl` CORS nahi maanta.
- Lambda se 6 MB se bada jawab bhejne ki koshish.
- REST API ka event (1.0) aur HTTP API ka (2.0) mila dena. `httpMethod` ek mein hai, doosre mein nahi.

### Yaad rakho
Gate par pass, had aur raasta. Andar user hamesha token se. Lamba kaam 202 aur queue.

### Practice
Q14.1 HTTP API ya REST API: (a) mobile app + Cognito, (b) partner companies ko key aur mahine ki had, (c) sirf VPC ke andar ka API.
Q14.2 `GET /orders` route jodo jo sirf usi user ke orders de. Aman, Riya ke na dekh sake: chala kar dikhao.
Q14.3 Router mein `Idempotency-Key` header lo aur `POST /orders` ko do baar bhejne par ek hi order bane. (Memory wala theek hai.)
Q14.4 `event` 1.0 aur 2.0 dono se method aur path nikaalne wala function likho.
Q14.5 Client ko 503 aata hai par Lambda ke log mein "safal, 41 second". Kya hua, kaise theek karoge?

## 15. SQS, SNS, EventBridge: chitthi ka system

### Kahani
Halwai ke counter par parchi ka dibba hai: naya order dibbe mein, karigar apni raftaar se uthata hai (**queue**). Shaadi ka card sab rishtedaaron ko jaata hai (**topic**). Aur mohalle ka notice board: jo jiska kaam ka ho, woh padhe (**bus**). Ek parchi uth jaye aur karigar so jaye, to thodi der mein parchi wapas dibbe mein dikhne lagti hai.

### Matlab kya hai
- **SQS** = queue. Ek message, ek karigar. **SNS** = topic. Ek message, sab sunne walon ko. **EventBridge** = bus. Niyam (**rule**) dekh kar sahi jagah.
- **Visibility timeout** = message uthaya to itni der doosron se chhupa rahega. Kaam ho gaya to `delete`. Nahi kiya to wapas dikhega. Default 30 second, 12 ghante tak.
- **DLQ** (dead-letter queue) = jo message baar-baar fail ho, use alag dibbe mein rakho.
- **Fan-out** = SNS topic se kai SQS queue. Har team ki apni raftaar.
- **Standard queue** = bahut tez, kram pakka nahi, **kam se kam ek baar** (kabhi do baar).
- **FIFO queue** = kram pakka (ek group ke andar), 5 minute mein wahi dedup id dobara nahi. Naam `.fifo` par khatam. Tezi ki had hai.
- Message 1 MiB tak, 14 din tak (default 4). Badi cheez S3 mein rakho, message mein uska pata.

| Sawaal | Lo |
|---|---|
| Ek kaam, baad mein karna hai | SQS |
| Ek khabar, kai sunne wale, bahut tez | SNS + SQS |
| Khabar ke andar dekh kar baantna, AWS ya SaaS ki khabrein | EventBridge |
| Samay par chalana | EventBridge Scheduler |
| Kram wala lagataar data, baar-baar padhna | Kinesis ya Kafka (MSK) |

DevOps book Chapter 28 mein queue ki sochi (outbox, backpressure) hai. Yahan AWS ke dabbe.

### Code
**Uthao, bhool jao, wapas aa gaya, phir DLQ:**

```python file=dibba.py
import json
import nakli
import boto3

sqs = boto3.client("sqs")

def queue(naam, **attr):
    url = sqs.create_queue(QueueName=naam, Attributes=attr)["QueueUrl"]
    arn = sqs.get_queue_attributes(
        QueueUrl=url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]
    return url, arn

def uthao(url, n=10):
    r = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=n,
                            AttributeNames=["All"], WaitTimeSeconds=1)
    return r.get("Messages", [])
```

```python
import json
import time
from dibba import queue, sqs, uthao

dlq, dlq_arn = queue("photo-dlq", MessageRetentionPeriod="1209600")
q, _ = queue("photo", VisibilityTimeout="1", RedrivePolicy=json.dumps(
    {"deadLetterTargetArn": dlq_arn, "maxReceiveCount": "2"}))
sqs.send_message(QueueUrl=q, MessageBody="tooti photo")

for _ in range(3):
    m = uthao(q)
    print("mila:", [(x["Body"], x["Attributes"]["ApproximateReceiveCount"])
                    for x in m], "| turant phir:", len(uthao(q, 1)))
    time.sleep(1.1)                # kaam fail: delete nahi kiya
print("DLQ mein:", [x["Body"] for x in uthao(dlq)])
```

**Lambda se SQS padhna.** Batch mein ek kharab ho to sab dobara na chalein:

```python file=worker.py
import json

ho_gaya = set()                    # asli mein DynamoDB (Chapter 13)
bana = []

def ek(m):
    if m["id"] in ho_gaya:
        return
    if m["rupaye"] < 0:
        raise ValueError("ulta paisa")
    bana.append(m["id"])
    ho_gaya.add(m["id"])

def handler(event, context):
    fail = []
    for r in event["Records"]:
        try:
            ek(json.loads(r["body"]))
        except Exception as e:
            print(json.dumps({"level": "error", "m": r["messageId"],
                              "kya": str(e)}))
            fail.append({"itemIdentifier": r["messageId"]})
    return {"batchItemFailures": fail}
```

```python
from bulao import Context, sqs
from worker import bana, handler

e = sqs({"id": "a", "rupaye": 5}, {"id": "b", "rupaye": -1},
        {"id": "a", "rupaye": 5}, {"id": "c", "rupaye": 9})
print(handler(e, Context()))
print("asli kaam:", bana)
```

**Fan-out:** ek order, teen team. Email team ko sirf bade order:

```python
import json
import boto3
from dibba import queue, uthao

sns = boto3.client("sns")
topic = sns.create_topic(Name="order-bana")["TopicArn"]
teams = {"bill": None, "godown": None,
         "email": {"rupaye": [{"numeric": [">=", 100]}]}}
qs = {}
for naam, chhanni in teams.items():
    qs[naam], arn = queue(naam)
    a = {"RawMessageDelivery": "true"}
    if chhanni:
        a |= {"FilterPolicy": json.dumps(chhanni),
              "FilterPolicyScope": "MessageBody"}
    sns.subscribe(TopicArn=topic, Protocol="sqs", Endpoint=arn,
                  Attributes=a)
for oid, r in (("o1", 50), ("o2", 500)):
    sns.publish(TopicArn=topic,
                Message=json.dumps({"id": oid, "rupaye": r}))
for naam, url in qs.items():
    print(f"{naam:<7}", [json.loads(m["Body"])["id"] for m in uthao(url)])
```

**EventBridge:** khabar ka roop dekh kar:

```python
import json
import boto3
from dibba import queue, uthao

ev = boto3.client("events")
ev.create_event_bus(Name="dukaan")
q, arn = queue("wapsi-team")
ev.put_rule(Name="badi-wapsi", EventBusName="dukaan",
            EventPattern=json.dumps({
                "source": ["dukaan.payment"],
                "detail-type": ["PaisaWapas"],
                "detail": {"rupaye": [{"numeric": [">", 1000]}],
                           "shehar": ["Jaipur", "Kota"]}}))
ev.put_targets(Rule="badi-wapsi", EventBusName="dukaan",
               Targets=[{"Id": "q", "Arn": arn}])

def bhejo(**d):
    return {"EventBusName": "dukaan", "Source": "dukaan.payment",
            "DetailType": "PaisaWapas", "Detail": json.dumps(d)}

r = ev.put_events(Entries=[
    bhejo(id="w1", rupaye=5000, shehar="Jaipur"),
    bhejo(id="w2", rupaye=50, shehar="Jaipur"),
    bhejo(id="w3", rupaye=9000, shehar="Delhi")])
print("fail:", r["FailedEntryCount"])
print("mila:", [json.loads(m["Body"])["detail"]["id"] for m in uthao(q)])
```

**FIFO aur samay:**

```python
import boto3
from dibba import queue, sqs, uthao

q, arn = queue("khata.fifo", FifoQueue="true")
for group, body, dedup in [("riya", "jama 100", "t1"),
                           ("riya", "nikaala 80", "t2"),
                           ("riya", "jama 100", "t1"),     # dobara bheja
                           ("aman", "jama 5", "t3")]:
    sqs.send_message(QueueUrl=q, MessageBody=body, MessageGroupId=group,
                     MessageDeduplicationId=dedup)
print([m["Body"] for m in uthao(q)])

s = boto3.client("scheduler")
s.create_schedule(
    Name="subah-report", ScheduleExpression="cron(0 9 * * ? *)",
    ScheduleExpressionTimezone="Asia/Kolkata",
    FlexibleTimeWindow={"Mode": "FLEXIBLE", "MaximumWindowInMinutes": 15},
    Target={"Arn": "arn:aws:lambda:ap-south-1:123456789012:function:report",
            "RoleArn": "arn:aws:iam::123456789012:role/samay",
            "RetryPolicy": {"MaximumRetryAttempts": 3}})
r = s.get_schedule(Name="subah-report")
print(r["ScheduleExpression"], r["ScheduleExpressionTimezone"], r["State"])
```

### Line by line
- Ek second tak message chhupa raha ("turant phir: 0"). Phir wapas. Do baar uthne ke baad teesri baar mila hi nahi: DLQ mein chala gaya.
- `WaitTimeSeconds` = **long polling**. Khaali jawab kam, bill kam. Asli mein 20 tak rakho.
- Visibility timeout kaam se lamba ho. Lambda ke saath docs: function timeout ka **6 guna**, aur `maxReceiveCount` kam se kam 5. Yahan 1 aur 2 sirf jaldi dikhane ke liye.
- `batchItemFailures` mein sirf `m2`. Baaki delete ho jayenge. Iske liye event source mapping mein `ReportBatchItemFailures` chalu hona chahiye, warna yeh jawab **anadekha** ho jata hai aur kharab message chup-chaap mit jata hai.
- `a` do baar aaya, kaam ek baar. Isse **idempotent consumer** kehte hain.
- Fan-out: email ko sirf `o2`. Nayi team aayi to nayi queue jodo, order wala code wahi.
- Asli AWS mein queue ki **policy** SNS ko likhne ki ijaazat de, warna message chup-chaap gum. Moto yeh nahi jaanchta. `RawMessageDelivery` na ho to body ek lifafe ke andar aati hai.
- EventBridge ne `detail` ke andar jhaank kar sirf `w1` bheja. Galat naam ki bus par bheja to bhi **200** aata hai aur event gum ho jata hai.
- `put_events` mein 200 aur `FailedEntryCount: 1` saath ho sakta hai. Hamesha dekho.
- Scheduler ko timezone diya: India ke 9 baje. Purane cron rules sirf UTC samajhte hain.

**DLQ dekhna kaam hai.** DLQ par alarm lagao (Chapter 21). Bug theek karo, phir **redrive** (wapas bhejo). Bina alarm ka DLQ kabristan hai.

**Safai:** queue aur topic khaali baithe lagbhag muft hain, par khud chalne wala `schedule` aur Lambda har minute bill banate hain. Practice ke baad schedule pehle mitao.

### Galti mat karna
- Database mein likho **aur** message bhejo, do alag kadam. Beech mein mara to ek hua, ek nahi. Outbox (DevOps Chapter 28) ya DynamoDB stream.
- FIFO ko "exactly once" ki guarantee samajhna. Consumer kaam karke delete se pehle mara to dobara aayega.
- Ek hi `MessageGroupId` sab ke liye. Sab ek line mein, dheema. User id ko group banao.
- Queue ko database samajhna. Dhoondh nahi sakte, 14 din baad gayab.

### Yaad rakho
Ek kaam: SQS. Sabko khabar: SNS. Dekh kar baantna: EventBridge. Message do baar aayega, aur har queue ko DLQ aur alarm chahiye.

### Practice
Q15.1 Chuno: (a) order ke baad 5 team ko khabar, (b) 1 lakh photo dheere-dheere chhoti karni, (c) S3 mein nayi file aur EC2 band hone ki khabar alag jagah bhejna, (d) bank khaate ke lenden kram se.
Q15.2 Karigar ka kaam 5 minute ka hai, visibility 30 second. Kya hoga? Do ilaaj.
Q15.3 Worker likho jo SQS se padhe, kaam kare, aur **sirf safal** message delete kare. 3 message, beech wala kharab.
Q15.4 DLQ se message wapas asli queue mein bhejne wala function `wapas_bhejo(dlq, q)` likho. Pehle bhejo ya pehle delete?
Q15.5 EventBridge pattern likho: sirf Jaipur ke, `rupaye` 100 se 500, aur `test` naam ka khaana na ho.

## 16. Step Functions: kaam ki parchi

### Kahani
Passport banwana: form, photo, police jaanch, chhapai, dak. Har kadam alag aadmi, kabhi 10 minute, kabhi 10 din. File par likha hota hai "abhi kahan pahunchi". Police wala bimaar? File wahin rukti hai, gum nahi hoti. Step Functions woh file hai.

### Matlab kya hai
- **Step Functions** = kai kadam wale kaam ka manager. Naksha JSON mein (**Amazon States Language**), chalana AWS ka kaam.
- **State** = ek kadam: `Task` (kaam), `Choice` (agar), `Parallel` (saath-saath), `Map` (list par), `Wait` (ruko), `Pass`, `Succeed`, `Fail`.
- **Retry** = kis galti par, kitni baar, kitna ruk kar. **Catch** = haar gaye to kahan jaana.
- **Task token** = "yahin ruko, jab koi yeh token wapas de tab aage". Isse insaan ki manzoori (**wait for human**).
- **Standard** = ek saal tak chal sakta hai, har kadam ka itihaas, paisa har kadam ka. **Express** = 5 minute tak, bahut zyada tadaad, paisa samay ka, kadam do baar bhi chal sakta hai.
- **Compensation (saga)** = aage fail hua to pichle kadam ulte karo: seat chhodo, paisa wapas.
- Lambda ke bina bhi: Step Functions seedha DynamoDB, SQS, SNS aur sau se zyada services bula sakta hai.

### Code
Order ka safar: stock rakho. 5000 se bada ho to malik se poochho. Paisa lo. Kuch bigda to stock wapas.

```json file=safar.json
{
  "StartAt": "StockRakho",
  "States": {
    "StockRakho": {
      "Type": "Task",
      "Resource": "arn:aws:states:::dynamodb:updateItem",
      "Parameters": {
        "TableName": "stock",
        "Key": {"id": {"S": "laddu"}},
        "UpdateExpression": "SET bacha = bacha - :ek",
        "ConditionExpression": "bacha >= :ek",
        "ExpressionAttributeValues": {":ek": {"N": "1"}}
      },
      "ResultPath": null,
      "Catch": [{"ErrorEquals": ["States.ALL"], "Next": "KhatamHai"}],
      "Next": "BadaHai"
    },
    "BadaHai": {
      "Type": "Choice",
      "Choices": [{"Variable": "$.rupaye", "NumericGreaterThan": 5000,
                   "Next": "MalikSePoochho"}],
      "Default": "PaisaLo"
    },
    "MalikSePoochho": {
      "Type": "Task",
      "Resource": "arn:aws:states:::sqs:sendMessage.waitForTaskToken",
      "TimeoutSeconds": 86400,
      "Parameters": {
        "QueueUrl.$": "$.malik_queue",
        "MessageBody": {"token.$": "$$.Task.Token",
                        "order.$": "$.order", "rupaye.$": "$.rupaye"}
      },
      "ResultPath": "$.malik",
      "Catch": [{"ErrorEquals": ["States.ALL"],
                 "ResultPath": "$.galti", "Next": "StockWapas"}],
      "Next": "PaisaLo"
    },
    "PaisaLo": {
      "Type": "Task",
      "Resource": "arn:aws:states:::dynamodb:putItem",
      "Parameters": {
        "TableName.$": "$.khata",
        "Item": {"id": {"S.$": "$.order"}}
      },
      "ResultPath": null,
      "Retry": [{"ErrorEquals": ["States.TaskFailed"],
                 "IntervalSeconds": 1, "MaxAttempts": 1,
                 "BackoffRate": 2}],
      "Catch": [{"ErrorEquals": ["States.ALL"],
                 "ResultPath": "$.galti", "Next": "StockWapas"}],
      "Next": "HoGaya"
    },
    "StockWapas": {
      "Type": "Task",
      "Resource": "arn:aws:states:::dynamodb:updateItem",
      "Parameters": {
        "TableName": "stock",
        "Key": {"id": {"S": "laddu"}},
        "UpdateExpression": "SET bacha = bacha + :ek",
        "ExpressionAttributeValues": {":ek": {"N": "1"}}
      },
      "ResultPath": null,
      "Next": "NahiHua"
    },
    "HoGaya": {"Type": "Succeed"},
    "KhatamHai": {"Type": "Fail", "Error": "StockKhatam"},
    "NahiHua": {"Type": "Fail", "Error": "OrderNahiHua"}
  }
}
```

Moto isse **sach mein** chala sakta hai. Bas ek switch dabana hai, aur is baar moto ko program ke **andar** chalana hai (`mock_aws`), alag server mein nahi:

```python file=chalao.py
import logging
import os
import time
from pathlib import Path
import nakli
import boto3
from moto import mock_aws

os.environ.pop("AWS_ENDPOINT_URL")       # server wala nahi, andar wala moto
logging.getLogger("moto").setLevel(logging.CRITICAL + 1)
mock_aws(config={"stepfunctions": {"execute_state_machine": True}}).start()
ddb, sqs = boto3.client("dynamodb"), boto3.client("sqs")
sfn = boto3.client("stepfunctions")

def machine():
    return sfn.create_state_machine(
        name="safar", definition=Path("safar.json").read_text(),
        roleArn="arn:aws:iam::123456789012:role/safar")["stateMachineArn"]

def dekho(arn, tak=("SUCCEEDED", "FAILED"), had=20):
    for _ in range(had * 10):
        r = sfn.describe_execution(executionArn=arn)
        if r["status"] in tak:
            break
        time.sleep(0.1)
    return r

def kadam(arn):
    ev = sfn.get_execution_history(executionArn=arn,
                                   maxResults=200)["events"]
    return [e["stateEnteredEventDetails"]["name"] for e in ev
            if "stateEnteredEventDetails" in e]

def bacha():
    return ddb.get_item(TableName="stock", Key={"id": {"S": "laddu"}}
                        )["Item"]["bacha"]["N"]
```

```python
import json
from chalao import bacha, ddb, dekho, kadam, machine, sfn, sqs

for t in ("stock", "khata"):
    ddb.create_table(
        TableName=t, BillingMode="PAY_PER_REQUEST",
        KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "id",
                               "AttributeType": "S"}])
ddb.put_item(TableName="stock",
             Item={"id": {"S": "laddu"}, "bacha": {"N": "3"}})
q = sqs.create_queue(QueueName="malik")["QueueUrl"]
arn = machine()

def shuru(order, rupaye, khata="khata"):
    return sfn.start_execution(
        stateMachineArn=arn, name=order, input=json.dumps(
            {"order": order, "rupaye": rupaye, "khata": khata,
             "malik_queue": q}))["executionArn"]

def dikhao(e):
    r = dekho(e)
    print(r["status"], r.get("error", ""), "| stock", bacha())
    print("  ", " > ".join(kadam(e)))

dikhao(shuru("o1", 200))
dikhao(shuru("o2", 200, khata="aisi-table-nahi"))

e = shuru("o3", 9000)                       # malik se poochhega
m = json.loads(sqs.receive_message(QueueUrl=q, WaitTimeSeconds=5)
               ["Messages"][0]["Body"])
print("ruka hua:", sfn.describe_execution(executionArn=e)["status"],
      "| malik ko:", m["order"], m["rupaye"])
sfn.send_task_success(taskToken=m["token"], output='{"haan": true}')
dikhao(e)

e = shuru("o4", 9000)
m = json.loads(sqs.receive_message(QueueUrl=q, WaitTimeSeconds=5)
               ["Messages"][0]["Body"])
sfn.send_task_failure(taskToken=m["token"], error="Mana",
                      cause="itna udhaar nahi")
dikhao(e)
```

**Wahi kaam seedhe code mein.** Kab yeh kaafi hai?

```python
def order(stock_lo, malik, paisa_lo, stock_wapas, rupaye):
    stock_lo()
    try:
        if rupaye > 5000 and not malik():     # malik() 1 din le to?
            raise RuntimeError("mana")
        paisa_lo()                             # yahan process mara to?
    except Exception:
        stock_wapas()
        raise

log = []
def bigda(): raise RuntimeError("bank band")
try:
    order(lambda: log.append("stock -1"), lambda: True, bigda,
          lambda: log.append("stock +1"), 200)
except RuntimeError as e:
    print(log, "|", e)
```

### Line by line
- `o1`: teen kadam, `HoGaya`. Stock 3 se 2.
- `o2`: `khata` table nahi thi. `PaisaLo` ne ek baar aur koshish ki (Retry), phir Catch, phir `StockWapas`. Stock 2 hi raha. Yahi saga hai.
- `o3`: halat `RUNNING`, par kuch chal nahi raha, koi server jaag nahi raha. Token aane par aage badha. Ek din, ek mahina, koi fark nahi.
- `o4`: malik ne mana kiya, stock wapas.
- `ResultPath: null` = is kadam ka jawab phenk do, purana input aage bhejo. `"$.malik"` = purane mein jod do. Yeh na likho to input **gum** ho jata hai aur agla kadam `$.rupaye` nahi paata. Sabse aam galti.
- `TimeoutSeconds: 86400`: token kabhi na aaye to saal bhar latka na rahe.
- `.$` wale naam ka matlab: value seedhi nahi, input se nikaalo. Nayi machine mein **JSONata** bhasha bhi hai (`"QueryLanguage": "JSONata"`), jisme hisaab seedha likh sakte ho. Hamara moto use yahan nahi chala saka, isliye purani JSONPath dikhayi. Dono chalti hain.
- Code wala roop chhota hai, par beech mein process mara to stock ghata hua reh gaya, koi nahi jaanta.

**Kaunsa kab?**

| Haalat | Lo |
|---|---|
| 2-3 kadam, kuch second, ek service | seedha code |
| Kai AWS service, naksha dikhana, lamba rukna, insaan | Step Functions Standard |
| Bahut zyada chhote kaam, second mein | Step Functions Express |
| Naksha nahi, code hi pasand, rukna bhi hai | Lambda **durable functions** |
| Kadam ek doosre ko nahi jaante | EventBridge ki khabrein |

Durable function mein tum Python likhte ho aur har `step` ka jawab yaad rakha jata hai. Toota to upar se phir chalta hai, par ho chuke kadam yaad se. Isliye kadam ke **bahar** ka code har baar same hona chahiye: `random` ya samay kadam ke andar.

### Galti mat karna
- Task ko idempotent na banana. Retry hai to do baar chalega. Payment mein order id ko key do.
- Har galti par Retry. "Card galat" ko 5 baar poochhna bekaar. `ErrorEquals` mein sirf thodi der wali galtiyan.
- Badi file state mein bhejna. Kadam ke beech input-output 256 KB tak. S3 ka pata bhejo.
- Standard mein lakhon chhote Lambda ka `Map`. Paisa har kadam ka hai. Express ya Distributed Map dekho.

### Yaad rakho
Halat file mein likhi hai, kisi ki yaad mein nahi. Retry thodi der wali galti par, Catch ulta karne ke liye, token insaan ke liye.

### Practice
Q16.1 Chuno: seedha code, Step Functions ya khabrein: (a) signup par 3 team ko batana, (b) loan: 4 jaanch, manager ki haan, 3 din, (c) request par 2 query.
Q16.2 `Map` wala naksha likho jo `$.items` ki list par ek saath 3 chalaye aur har item `khata` table mein daale. Chala kar dikhao.
Q16.3 Naksha jaanchne wala Python: har `Next` asli state ho, har `Task` mein `Catch` ho. `safar.json` jaise chhote naksha par chalao.
Q16.4 `MalikSePoochho` ka jawab 24 ghante mein na aaye to kya hoga? Naksha mein kahan likha hai?
Q16.5 Hotel + train + cab booking. Cab fail. Saga ke kadam aur ulte kadam kram se likho.

## 17. Cognito aur Secrets Manager: pehchaan aur tijori

### Kahani
Mela mein entry: counter par ID dikhao, haath par band lagta hai. Andar har jhoole wala sirf band dekhta hai, ID nahi maangta. Band shaam tak ka hai. Aur melewale ki apni chaabiyan? Woh jeb mein nahi, office ki tijori mein, aur har mahine badalti hain.

### Matlab kya hai
- **Cognito user pool** = users ki list aur login: signup, email code, password, MFA, passkey, Google login. Password tum kabhi nahi dekhte.
- **App client** = kaunsi app is pool se login kar sakti hai.
- **Tokens:** **ID token** = user kaun hai (app ke liye). **Access token** = kya kar sakta hai (API ke liye). **Refresh token** = naye token lene ka lamba pass.
- **Identity pool** = alag cheez: user ko thodi der ki **AWS** chaabi deta hai. Aksar zaroorat nahi, presigned URL kaafi.
- **Secrets Manager** = tijori: database password, API key. Badalna (**rotation**), kaun padhe IAM se. Paisa har secret ka mahine ka aur padhne ka.
- **Parameter Store** = settings ki almari. `SecureString` taale mein. Standard muft, 4 KB tak. Khud rotation nahi.
- **KMS** = chaabiyon ki factory. Chaabi bahar nahi aati, kaam andar hota hai. **Envelope encryption**: data ko data key se, data key ko KMS se.

| Kya rakhna | Kahan |
|---|---|
| `LOG_LEVEL`, table ka naam | env var ya Parameter Store |
| chhota secret, haath se badalte ho | Parameter Store SecureString |
| database password, khud badle, doosre account ko dena | Secrets Manager |
| AWS ko bulane ki chaabi | **kahin nahi**. Role |

### Code
```python file=log.py
import nakli
import boto3

idp = boto3.client("cognito-idp")

def pool_banao():
    pool = idp.create_user_pool(
        PoolName="mela", UsernameAttributes=["email"],
        AutoVerifiedAttributes=["email"], DeletionProtection="ACTIVE",
        Policies={"PasswordPolicy": {
            "MinimumLength": 12, "RequireNumbers": True}}
    )["UserPool"]["Id"]
    client = idp.create_user_pool_client(
        UserPoolId=pool, ClientName="web", GenerateSecret=False,
        AccessTokenValidity=15, RefreshTokenValidity=7,
        TokenValidityUnits={"AccessToken": "minutes",
                            "RefreshToken": "days"},
        PreventUserExistenceErrors="ENABLED",
        ExplicitAuthFlows=["ALLOW_USER_PASSWORD_AUTH",
                           "ALLOW_REFRESH_TOKEN_AUTH"]
    )["UserPoolClient"]["ClientId"]
    return pool, client

def login(client, email, password):
    return idp.initiate_auth(
        ClientId=client, AuthFlow="USER_PASSWORD_AUTH", AuthParameters={
            "USERNAME": email, "PASSWORD": password}
    )["AuthenticationResult"]
```

```python
import json
import jwt
from botocore.exceptions import ClientError
from log import idp, login, pool_banao

pool, client = pool_banao()
MAIL, PWD = "riya@example.com", "jamun-Tota-Chhat-42"

def koshish(naam, f):
    try:
        f()
        print(f"{naam}: ok")
    except ClientError as e:
        print(f"{naam}: {e.response['Error']['Code']}")

banao = lambda p: idp.sign_up(
    ClientId=client, Username=MAIL, Password=p,
    UserAttributes=[{"Name": "email", "Value": MAIL}])
koshish("chhota password", lambda: banao("abc"))
koshish("signup", lambda: banao(PWD))
koshish("email jaanche bina login", lambda: login(client, MAIL, PWD))
idp.admin_confirm_sign_up(UserPoolId=pool, Username=MAIL)
idp.create_group(UserPoolId=pool, GroupName="malik")
idp.admin_add_user_to_group(UserPoolId=pool, Username=MAIL,
                            GroupName="malik")
t = login(client, MAIL, PWD)
for naam in ("IdToken", "AccessToken"):
    c = jwt.decode(t[naam], options={"verify_signature": False})
    print(naam, c["token_use"], c.get("cognito:groups"),
          sorted(k for k in c if k in ("aud", "client_id", "email")))
json.dump({"pool": pool, "client": client, **t}, open("t.json", "w"))
```

**Token jaanchna.** API Gateway ka JWT authorizer yeh khud karta hai. Container mein ho to khud:

```python file=pass_dekho.py
import jwt
import requests

class Galat(Exception):
    pass

class Jaanch:
    def __init__(self, pool, client, base, region="ap-south-1"):
        # base: asli mein https://cognito-idp.{region}.amazonaws.com
        r = requests.get(f"{base}/{pool}/.well-known/jwks.json", timeout=5)
        self.keys = {k["kid"]: jwt.PyJWK(k) for k in r.json()["keys"]}
        self.iss = f"https://cognito-idp.{region}.amazonaws.com/{pool}"
        self.client = client

    def __call__(self, token):
        try:
            kid = jwt.get_unverified_header(token)["kid"]
            c = jwt.decode(token, self.keys[kid].key,
                           algorithms=["RS256"], issuer=self.iss,
                           options={"require": ["exp", "iss", "sub"],
                                    "verify_aud": False})
        except (jwt.PyJWTError, KeyError) as e:
            raise Galat(type(e).__name__)
        if c.get("token_use") != "access":
            raise Galat("access token chahiye")
        if c.get("client_id") != self.client:
            raise Galat("doosri app ka token")
        return c
```

```python
import json
import os
import nakli
from pass_dekho import Galat, Jaanch

t = json.load(open("t.json"))
dekho = Jaanch(t["pool"], t["client"], os.environ["AWS_ENDPOINT_URL"])
print("groups:", dekho(t["AccessToken"])["cognito:groups"])

a, b, c = t["AccessToken"].split(".")
for naam, tok in (("ID token", t["IdToken"]),
                  ("chhedha hua", f"{a}.{b[:-4]}AAAA.{c}"),
                  ("kachra", "abc")):
    try:
        dekho(tok)
        print(naam, "PAAS HO GAYA!")
    except Galat as e:
        print(naam, "->", e)
```

**Tijori.** Har request par tijori mat kholo, thodi der yaad rakho:

```python file=tijori.py
import json
import time
import nakli
import boto3

sm = boto3.client("secretsmanager")

class Secret:
    def __init__(self, naam, umar=300, ab=time.monotonic):
        self.naam, self.umar, self.ab = naam, umar, ab
        self.value, self.kab, self.khola = None, None, 0

    def lo(self, naya=False):
        if naya or self.kab is None or self.ab() - self.kab > self.umar:
            r = sm.get_secret_value(SecretId=self.naam)
            self.value, self.kab = json.loads(r["SecretString"]), self.ab()
            self.khola += 1
        return self.value

    def __repr__(self):
        return f"Secret({self.naam}, ***)"
```

```python
import json
import boto3
from tijori import Secret, sm

sm.create_secret(Name="mela/db", SecretString=json.dumps({"p": "purana"}))
s = Secret("mela/db")
for _ in range(100):
    s.lo()
print("100 request, tijori khuli:", s.khola, "|", s)

sm.put_secret_value(SecretId="mela/db",
                    SecretString=json.dumps({"p": "naya"}))
def database(p):                       # rotation: purana band ho gaya
    if p != "naya":
        raise PermissionError
    return "juda"
try:
    print(database(s.lo()["p"]))
except PermissionError:
    print("mana, tijori phir kholo:", database(s.lo(naya=True)["p"]))
for st in ("AWSCURRENT", "AWSPREVIOUS"):
    r = sm.get_secret_value(SecretId="mela/db", VersionStage=st)
    print(st, r["SecretString"])

ssm = boto3.client("ssm")
ssm.put_parameter(Name="/mela/prod/log", Value="info", Type="String")
ssm.put_parameter(Name="/mela/prod/sms", Value="k-1", Type="SecureString")
r = ssm.get_parameters_by_path(Path="/mela/prod", WithDecryption=True)
print({p["Name"].split("/")[-1]: p["Type"] for p in r["Parameters"]})
```

**KMS aur lifafa:**

```python
import base64
import nakli
import boto3
from botocore.exceptions import ClientError
from cryptography.fernet import Fernet

kms = boto3.client("kms")
key = kms.create_key(Description="mela")["KeyMetadata"]["KeyId"]
kms.enable_key_rotation(KeyId=key)

ctx = {"user": "riya"}
dk = kms.generate_data_key(KeyId=key, KeySpec="AES_256",
                           EncryptionContext=ctx)
lifafa = {"taala": Fernet(base64.urlsafe_b64encode(dk["Plaintext"]))
          .encrypt(b"Aadhaar ki photo..."),
          "band_chaabi": dk["CiphertextBlob"]}
del dk                                   # khuli chaabi bhool jao

def kholo(lifafa, ctx):
    k = kms.decrypt(CiphertextBlob=lifafa["band_chaabi"],
                    EncryptionContext=ctx)["Plaintext"]
    return Fernet(base64.urlsafe_b64encode(k)).decrypt(lifafa["taala"])

print(kholo(lifafa, ctx).decode())
try:
    kholo(lifafa, {"user": "aman"})
except ClientError as e:
    print("galat context:", e.response["Error"]["Code"])
```

### Line by line
- `PreventUserExistenceErrors`: galat email aur galat password ka jawab same. Koi pata na lagaye ki kaun tumhara user hai.
- ID token mein `aud` aur `email`, access token mein `client_id`. API ko **access token** do. Isliye `Jaanch` ne ID token lautaya.
- `algorithms=["RS256"]` hamesha khud likho. Token ke kehne par algorithm mat chuno.
- `b` ka ant badla to signature tuta. Andar likha padh sab sakte hain, badal koi nahi sakta. Isliye token mein secret mat rakho.
- Access token 15 minute. Logout ke baad bhi woh token 15 minute chalega. Refresh token band hota hai, chaalu pass nahi. Isliye pass chhota.
- `USER_PASSWORD_AUTH` yahan seekhne ke liye. Asli website mein **managed login** (Cognito ka page, authorization code + PKCE), ya SRP. Token browser mein `localStorage` mein nahi, `HttpOnly` cookie mein.
- 100 request, tijori ek baar khuli. Nahi to har request dheemi, aur padhne ka bhi paisa.
- Rotation ke baad purana password fail hua, code ne tijori dobara kholi. Yeh ek `except` na ho to raat 2 baje app band.
- `__repr__` mein `***`, taaki log mein galti se na chhape.
- KMS ki seedhi `encrypt` 4 KB tak hi leti hai. Badi cheez: data key se. S3 aur RDS andar yahi karte hain.
- `EncryptionContext` secret nahi, ek shart hai. Riya ka lifafa Aman ke naam se nahi khula. CloudTrail mein bhi dikhta hai.

**Kharcha aur safai:** Secrets Manager har secret ka mahine ka paisa leta hai (docs ke ek udaharan mein 0.40 dollar per secret, asli daam pricing page par), KMS customer key ka bhi. Cognito active users par, teen plan: Lite, Essentials (default), Plus. SMS code alag aur mehnga: passkey ya authenticator app lo. Mitane par secret 7 se 30 din ruk kar jaata hai, KMS key bhi. KMS key gayi to uske taale ka data **hamesha** ke liye gaya.

### Galti mat karna
- Secret ko Lambda ke env var mein rakhna. Console dekhne wala har koi padh lega. Sirf secret ka **naam** env mein.
- `sub` ki jagah email ko user id banana. Email badal sakta hai.
- Group ko UI mein chhupa kar samajhna ki kaam ho gaya. Server par jaancho.
- Secret Git mein chala gaya to sirf file mitana. **Turant badlo** (DevOps Chapter 8).

### Yaad rakho
API access token dekhe: signature, iss, exp, token_use, client. Secret tijori mein, thodi der yaad, fail par dobara. AWS ke liye role.

### Practice
Q17.1 Kahan rakhoge: (a) S3 bucket ka naam, (b) Razorpay ki key, (c) RDS password jo mahine mein badle, (d) Lambda ko DynamoDB ki ijaazat.
Q17.2 `malik_chahiye(claims)` likho jo group na ho to mana kare. Claims mein group ho hi nahi, tab bhi sahi chale.
Q17.3 `Secret` class ko 5 minute aage le jaakar test karo (`ab` ko nakli ghadi do). Tijori kab dobara khulni chahiye?
Q17.4 User ne logout kiya, par chori hua access token chal raha hai. Kyun? Do ilaaj likho.
Q17.5 100 MB file KMS se encrypt karni hai. Kadam likho, aur batao khuli chaabi kab tak memory mein rahti hai.

## Revision Test 4

R4.1 Lambda ka global `cache = {}` kab faida, kab khatra?
R4.2 Function timeout 60 second, queue visibility 30 second. Kya hoga?
R4.3 Client ko 429 aa raha hai. Teen jagah batao jahan had lag sakti hai.
R4.4 SNS se seedha Lambda, ya SNS se SQS se Lambda? Beech ki queue ka faida?
R4.5 Step Functions mein `ResultPath` na likha to kya hota hai?
R4.6 API ko ID token bheja gaya aur chal gaya. Kya galat hai?
R4.7 `ek_baar(key, kaam)` jaisa kuch bina samay dekhe: DynamoDB mein do baar aaya message ek baar ginne wala 10 line ka code likho.
R4.8 Order aaya, email bhejna hai. Email service 1 ghanta band. Bina server ke design banao jisme koi email na khoye.

## Project 4: Mithai Order Line

**Goal:** Poora bina-server wala order system: API se order, queue mein kaam, har galti ka raasta, aur sab kuch computer par test.

**Kaise dikhega:**

```text
POST /orders (Idempotency-Key: k1) -> 202 {"id": "...", "halat": "aaya"}
POST wahi phir                     -> 202 wahi id
worker: 3 aaye, 1 kharab           -> batchItemFailures: [m2]
GET /orders/{id}                   -> {"halat": "taiyaar"}
aman, riya ka order maange         -> 404
```

**Niyam:**

- User token ke `sub` se, kabhi body se.
- API sirf order likhta aur queue mein daalta hai, 202 deta hai.
- Order likhna aur message bhejna: beech mein toota to bhi kho na jaye.
- Worker idempotent: message do baar, stock ek baar ghate.
- Stock khatam ho to halat `nahi_bacha`, retry nahi. Anjaan galti ho to retry, phir DLQ.
- Handler ke client module mein ek baar bane.

**Steps:**

1. Table: `ORDER`, `KEY`, `STOCK` items. PK aur SK likho.
2. `api.py`: `POST /orders` transaction se order + key + "bhejna baaki" item.
3. `bhejo()`: baaki items ko queue mein, phir nishaan hatao (outbox).
4. `worker.py`: batch, ek-ek ki galti alag, transaction se stock.
5. Tests: do baar POST, do baar message, stock khatam, doosra user, queue band ho kar chalu.

**Extra challenge:** Outbox ki jagah DynamoDB stream ka Lambda. Kaunsa code hat gaya?
