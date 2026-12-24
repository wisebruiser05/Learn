### Q18.1
- (a) **Lambda**. 200 baar ke liye 24 ghante dabba kyun chalana.
- (b) **ECS Fargate**. Hamesha bheed, connection pool, cold start nahi.
- (c) **EKS**. Log aur auzaar pehle se Kubernetes ke hain. Akela tum ho to nahi.

### Q18.2
- (a) Task role. (b) Execution role. (c) Execution role: ECS dabba shuru karne se **pehle** kholta hai. (d) Task role.

Yaad rakhne ka tareeka: kaam tumhare code ki line se ho raha hai to task role.

### Q18.3
```python
JODI = {"256": {512, 1024, 2048}, "512": set(range(1024, 4097, 1024))}

def naye_niyam(t):
    bura = []
    cpu, mem = t.get("cpu"), int(t.get("memory", 0))
    if cpu in JODI and mem not in JODI[cpu]:
        bura.append(f"cpu {cpu} ke saath memory {mem} nahi chalti")
    for c in t["containerDefinitions"]:
        if not c.get("readonlyRootFilesystem"):
            bura.append(f"{c['name']}: disk likhne layak khuli hai")
    return bura

app = {"name": "app", "readonlyRootFilesystem": True}
print(naye_niyam({"cpu": "256", "memory": "512",
                  "containerDefinitions": [app]}))
print(naye_niyam({"cpu": "256", "memory": "4096",
                  "containerDefinitions": [{"name": "app"}]}))
```

Badi sizes ki poori jodi docs mein hai, use list mein jodo. Disk band karne par `/tmp` ke liye alag volume do.

### Q18.4
Kam se kam 2, zyada se zyada 3. Isliye ek-ek karke: 1 naya, 1 purana band, 1 naya, 1 purana band.

```python
def rolling(chahiye, neeche, upar):
    purane, naye, log = chahiye, 0, [(chahiye, 0)]
    while naye < chahiye:
        naye += min(upar - purane - naye, chahiye - naye)
        log.append((purane, naye))
        purane = max(0, min(purane, neeche - naye))
        log.append((purane, naye))
    return log

print(rolling(2, 2, 3))
```

`(purane, naye)`: kul kabhi 2 se kam nahi, 3 se zyada nahi.

### Q18.5
- Naya dabba ready hone se pehle traffic mila: health check `/ready` par nahi, sirf port par.
- Purana dabba SIGTERM par turant mar gaya, adhoori request kat gayi. `stopTimeout` aur ALB ka deregistration delay milao.
- App ka keep-alive ALB ke idle timeout se chhota: ALB ne purane connection par request bheji, app band kar chuki thi.

### Q19.1
1. Plan padho: `forces replacement` kis line par likha hai? Aksar naam, engine ya subnet group badla.
2. Apply **mat** karo. Kya wahi badlaav bina replacement ho sakta hai? (Naam ka badlaav wapas lo, ya `ignore_changes`.)
3. Sach mein zaroori ho to: snapshot, naya database alag se, data le jao, app ka pata badlo, purana baad mein. `prevent_destroy` aur `deletion_protection` pehle se laga do, taaki agli baar plan hi ruk jaye.

### Q19.2
```python
PAKKE = {"aws_db_instance", "aws_rds_cluster", "aws_dynamodb_table",
         "aws_s3_bucket"}

def khatre(plan):
    for r in plan["resource_changes"]:
        kya = r["change"]["actions"]
        if "delete" in kya:
            badla = "badal kar naya" if "create" in kya else "mitega"
            yield r["address"], badla, r["type"] in PAKKE

plan = {"resource_changes": [
    {"address": "aws_db_instance.main", "type": "aws_db_instance",
     "change": {"actions": ["delete", "create"]}},
    {"address": "aws_iam_role.x", "type": "aws_iam_role",
     "change": {"actions": ["delete"]}},
    {"address": "aws_s3_bucket.y", "type": "aws_s3_bucket",
     "change": {"actions": ["update"]}}]}
sab = list(khatre(plan))
for a, k, data in sab:
    print(a, "|", k, "|", "DATA!" if data else "")
print("exit", int(any(d for *_, d in sab)))
```

Asli mein: `terraform show -json p > plan.json`. `sys.exit(1)` se pipeline ruk jaati hai.

### Q19.3
```python
def farq(purana, naya):
    out = []
    for k in sorted(set(purana) | set(naya), key=str):
        a, b = purana.get(k), naya.get(k)
        if a != b:
            out.append(f"{k}: {a} -> {b}")
    return out

l1, l2 = ["a", "b", "c"], ["a", "c"]
print("count   :", farq(dict(enumerate(l1)), dict(enumerate(l2))))
print("for_each:", farq({x: x for x in l1}, {x: x for x in l2}))
```

`count` mein `[1]` ab `c` hai aur `[2]` gayab: do cheezein hili, jinme `c` toot kar phir bani. `for_each` mein sirf `b` gaya.

### Q19.4
```hcl norun
import {
  to = aws_s3_bucket.purana
  id = "riya-purana-bucket"
}

resource "aws_s3_bucket" "purana" {
  bucket = "riya-purana-bucket"
}
```

`terraform plan` chalao. "1 to import, 0 to change" aane tak HCL ko asli jaisa banao, phir apply. `plan -generate-config-out=naya.tf` pehla khaaka khud likh deta hai. Apply ke baad `import` block hata sakte ho.

### Q19.5
- (a) SAM (ya CDK). Chhota, serverless par bana.
- (b) Terraform. Teeno ke provider hain.
- (c) CDK TypeScript mein. Bhasha pehle se aati hai.

### Q20.1
1. Job mein `permissions: id-token: write` hai?
2. AWS account mein OIDC provider bana hai, `aud` `sts.amazonaws.com` hai?
3. Trust ka `sub` job ke asli `sub` se **akshar-akshar** milta hai? Environment lagaya to branch wala `sub` nahi aata. Nayi repo mein `@id` bhi hota hai.
4. Role ka ARN aur account sahi hai?

CloudTrail mein `AssumeRoleWithWebIdentity` ki fail entry dekho, wahan aaya hua `sub` dikhta hai.

### Q20.2
`sub`: `repo:dukaan@123/chai@456:pull_request`. `dheela` bolega: "koi bhi branch ya PR". Yahan theek **tab** hai jab role sirf padh sakta hai, aur woh bhi secret nahi: `ReadOnlyAccess` mat do, usse state ke password aur S3 ki files padhi ja sakti hain. State bucket padhna, `Describe*`, lock file, bas.

Aur jaanch mein aise role ko naam se chhoot do, chup-chaap nahi.

### Q20.3
```yaml file=.github/workflows/rollback.yml
name: rollback
on:
  workflow_dispatch:
    inputs:
      revision:
        description: "chai ka purana revision number"
        required: true
        type: number
permissions: {}
concurrency:
  group: deploy-production
jobs:
  wapas:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    environment: production
    permissions:
      id-token: write
    env:
      REV: ${{ inputs.revision }}
    steps:
    # SHA lagao: 789683517d297d8e6dae7a179e3ab5483a61a739
    - uses: aws-actions/configure-aws-credentials@v6.3.3
      with:
        role-to-assume: arn:aws:iam::123456789012:role/chai-deploy
        aws-region: ap-south-1
    - run: |
        [[ "$REV" =~ ^[0-9]+$ ]] || exit 1
        aws ecs update-service --cluster dukaan --service chai \
          --task-definition "chai:$REV" > /dev/null
        aws ecs wait services-stable --cluster dukaan --services chai
```

```vsh
actionlint .github/workflows/rollback.yml && echo "rollback.yml: theek"
```

Input `env` se aaya, `run` mein seedha `${{ }}` nahi. Warna koi `1; rm -rf` likh kar command chala sakta (DevOps Chapter 15). `concurrency` group deploy wala hi, taaki dono ek saath na chalein.

### Q20.4
Deploy ke **baad** bhi 10-15 minute alarm dekhna: canary ya linear strategy, bake time, aur `chai-errors` alarm jude hon. Alarm laal to khud rollback. ECS ki `deploymentConfiguration` mein `alarms` aur `strategy`, Lambda mein CodeDeploy.

Aur socho yeh error test mein kyun nahi pakda gaya. Ek test jodo.

### Q20.5
```python
def sehat(statuses, had=0.02, kam=20):
    if len(statuses) < kam:
        return False                   # saboot kam = haan nahi
    bura = sum(s >= 500 for s in statuses)
    return bura / len(statuses) <= had

print(sehat([200] * 98 + [500] * 2), sehat([200] * 97 + [500] * 3))
print(sehat([200] * 5), sehat([200] * 50 + [404] * 50))
```

404 hamari galti nahi, isliye nahi gina. Par 404 achanak bahut badhe to naye code ne route toda ho sakta hai, alag se dekho.

### Q21.1
- (a) CloudTrail. (b) Trace (X-Ray). (c) CloudWatch alarm. (d) Config rule (ya IAM Access Analyzer).

### Q21.2
```python
sahi = 5 * 4 * 3
print("bina user id:", sahi, "| user id ke saath:", sahi * 10_000)
```

6 lakh metric. Har custom metric ka mahine ka paisa hai. User id log mein rakho, metric mein nahi.

### Q21.3
```python
def alarm(p, had, n, m):
    return "".join("A" if sum(x > had for x in p[max(0, i - n + 1): i + 1])
                   >= m else "." for i in range(len(p)))

p = [9, 0, 9, 9, 0, 9]
print("3 mein se 2:", alarm(p, 5, 3, 2))
print("3 mein se 3:", alarm(p, 5, 3, 3))
```

Dikkat aa-ja rahi hai (flapping). `3 mein se 3` kabhi nahi bajta kyunki beech mein ek achha minute aata rehta hai. `3 mein se 2` pakad leta hai.

### Q21.4
```python
from collections import defaultdict, deque

def policy_khuli(e):
    s = e["requestParameters"].get("bucketPolicy", {}).get("Statement", [])
    return any(x["Effect"] == "Allow" and x["Principal"] in
               ("*", {"AWS": "*"}) for x in s)

def takraav(events, had=10, khidki=300):
    pichle, bole = defaultdict(deque), set()
    for t, kaun, code in events:            # t second mein, kram se
        if code != "AccessDenied":
            continue
        d = pichle[kaun]
        d.append(t)
        while d[0] <= t - khidki:
            d.popleft()
        if len(d) > had and kaun not in bole:
            bole.add(kaun)
            yield kaun, t

print(policy_khuli({"requestParameters": {"bucketPolicy": {"Statement": [
    {"Effect": "Allow", "Principal": "*"}]}}}))
ev = [(n * 10, "aman", "AccessDenied") for n in range(12)]
ev += [(n * 100, "riya", "AccessDenied") for n in range(12)]
print(list(takraav(sorted(ev))))
```

Aman ne 100 second mein 11 dafa takkar maari: shayad chori ki chaabi se koi darwaze try kar raha hai. Riya ke bhi 12 hain, par 20 minute mein phaile hue.

### Q21.5
```python
import nakli
import boto3

cw = boto3.client("cloudwatch")
cw.put_metric_alarm(
    AlarmName="chai-dlq", Namespace="AWS/SQS",
    MetricName="ApproximateNumberOfMessagesVisible",
    Dimensions=[{"Name": "QueueName", "Value": "chai-dlq"}],
    Statistic="Maximum", Period=60, EvaluationPeriods=1, Threshold=0,
    ComparisonOperator="GreaterThanThreshold",
    TreatMissingData="notBreaching",
    AlarmActions=["arn:aws:sns:ap-south-1:123456789012:jaago"])
a = cw.describe_alarms(AlarmNames=["chai-dlq"])["MetricAlarms"][0]
print(a["Statistic"], a["ComparisonOperator"], a["Threshold"])
```

`Maximum`: yeh ginti "abhi kitne pade hain" hai, jodne (`Sum`) se galat number banega. Missing = theek, kyunki khaali sote hue queue ka metric aana band ho jata hai.

### Q22.1
- (a) Bedrock Knowledge Bases, chhota vector store. Pehle ek hafte mein naap lo ki jawab sahi aate hain ya nahi.
- (b) SageMaker AI (raat ka batch), ya chhota model ho to Lambda/Fargate. LLM ki zaroorat nahi.
- (c) AgentCore Runtime (lambi session, alag microVM), ya ECS. Lambda ki had 30 minute.
- (d) Bedrock batch inference, chhota model.

### Q22.2
```python
import nakli
import boto3
from botocore.stub import Stubber

br = boto3.client("bedrock-runtime")

def poocho(sawaal, had=100, baar=2):
    for n in range(baar):
        r = br.converse(
            modelId="m", inferenceConfig={"maxTokens": had},
            messages=[{"role": "user", "content": [{"text": sawaal}]}])
        text = r["output"]["message"]["content"][0]["text"]
        if r["stopReason"] != "max_tokens":
            return text, "poora"
        had *= 2
    return text, "KATA HUA"

def jawab(text, stop):
    return {"output": {"message": {"role": "assistant", "content": [
        {"text": text}]}}, "stopReason": stop, "metrics": {"latencyMs": 1},
        "usage": {"inputTokens": 1, "outputTokens": 1, "totalTokens": 2}}

def maanga(had):
    return {"modelId": "m", "inferenceConfig": {"maxTokens": had},
            "messages": [{"role": "user", "content": [{"text": "q"}]}]}

with Stubber(br) as s:
    s.add_response("converse", jawab("aadha", "max_tokens"), maanga(100))
    s.add_response("converse", jawab("poora jawab", "end_turn"), maanga(200))
    print(poocho("q"))
    s.assert_no_pending_responses()
```

Stubber ko **umeed** bhi di (`maanga(200)`): double had na bheji hoti to test tootta. Aakhri baar bhi kata ho to chup mat raho, batao.

### Q22.3
```python
DAAM = {"bada": (400, 2000), "chhota": (25, 100)}     # nakli daam

def rs(m, andar=3000, bahar=400):
    return (andar * DAAM[m][0] + bahar * DAAM[m][1]) / 1_000_000

n = 30 * 10_000
print(f"sab bade par : Rs {n * rs('bada'):>8,.0f}")
print(f"pehle chhota : Rs {n * (rs('chhota') + 0.2 * rs('bada')):>8,.0f}")
```

Chhota **har** sawaal par chala, bada sirf 20% par. Par chhota kitni baar galat hokar bhi yakeen se bolta hai? Pehle 100 sawaalon par naapo (AI Agents book, evals).

### Q22.4
Order number ka roop kuch PII jaisa (phone, card) dikhta hoga. Guardrail andaaze se chalta hai.

- Us PII type ko `BLOCK` ki jagah `ANONYMIZE` ya band karo, agar yahan zaroorat nahi.
- Order id ko aisa roop do jo phone jaisa na lage: `ORD-7F3A`.
- Aise 50 sahi aur 50 galat namoone rakho, har badlaav par chalao. Guardrail ke bhi test hote hain.

### Q22.5
1. Cost Explorer: kaunsa model, kaunsa usage type, kis din se?
2. Request badhi ya har request ke token? (Invocations, InputTokenCount metrics.)
3. Token badhe: lambi history, bade tool jawab, cache toot gaya?
4. Request badhi: agent ka chakkar, retry, ya koi bot? User ke hisaab se log dekho.
5. Model ka jawab nahi, uske saath ka: Knowledge Base ka vector store, guardrail, logging. Aur kisi ne model id badla?

Phir AI cost budget aur har user ki had.

### R5.1
Code **task role** se chalta hai, execution role se nahi. Execution role sirf image, log aur secret ke liye.

### R5.2
Naya chalane ke liye jagah nahi (100% se zyada mana), purana band karne ki ijaazat nahi (100% se kam mana). Ek ko dheela karo.

### R5.3
State lock (`use_lockfile`, S3 mein `.tflock` file). Atak jaye to pehle pata karo woh apply sach mein mara ya chal raha hai, phir `terraform force-unlock ID`.

### R5.4
Kisi bhi branch aur PR ka workflow woh role le sakta hai. Jiske paas branch banane ka haq hai woh review ke bina production mein deploy kar dega. `environment:production` par baandho.

### R5.5
Metric aana hi band ho gaya aur `TreatMissingData=notBreaching` tha. Alag alarm: request ki ginti 0, `HealthyHostCount` < 1, aur bahar se Synthetics jaanch.

### R5.6
Log mein DEBUG ya poori body jaane lagi (ingestion), ya custom metric mein id jaisa dimension aa gaya. Retention hamesha wali bhi dheere-dheere badhti hai.

### R5.7
```python
def farq(a, b, rasta=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(a.keys() | b.keys()):
            yield from farq(a.get(k), b.get(k), f"{rasta}.{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for n, (x, y) in enumerate(zip(a, b)):
            yield from farq(x, y, f"{rasta}[{n}]")
    elif a != b:
        yield f"{rasta[1:]}: {a} -> {b}"

p = {"cpu": "256", "c": [{"image": "chai:git-1", "port": 8000}]}
n = {"cpu": "512", "c": [{"image": "chai:git-2", "port": 8000}]}
print(*farq(p, n), sep="\n")
```

### R5.8
OpenSearch Serverless ka vector store, SageMaker ka real-time endpoint ya khula notebook, Bedrock ka provisioned throughput. NAT Gateway bhi, agar Lambda VPC mein hai.

### P5
```hcl file=main.tf
terraform {
  required_version = ">= 1.11"
  required_providers {
    aws     = { source = "hashicorp/aws", version = "~> 6.0" }
    archive = { source = "hashicorp/archive", version = "~> 2.7" }
  }
  backend "s3" {
    bucket       = "chai-tf-state"
    key          = "prod/chai.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = "ap-south-1"
  default_tags {
    tags = { project = "chai", banaya = "terraform" }
  }
}

module "api" {
  source = "./modules/api"
  naam   = "chai-prod"
}
```

```hcl file=modules/api/main.tf
variable "naam" { type = string }

data "archive_file" "zip" {
  type        = "zip"
  source_dir  = "${path.root}/src"
  output_path = "${path.root}/build/${var.naam}.zip"
}

resource "aws_dynamodb_table" "t" {
  name         = var.naam
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "pk"
  range_key    = "sk"
  attribute {
    name = "pk"
    type = "S"
  }
  attribute {
    name = "sk"
    type = "S"
  }
  point_in_time_recovery { enabled = true }
}

resource "aws_cloudwatch_log_group" "fn" {
  name              = "/aws/lambda/${var.naam}"
  retention_in_days = 30
}

resource "aws_iam_role" "fn" {
  name = var.naam
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "fn" {
  role = aws_iam_role.fn.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "${aws_cloudwatch_log_group.fn.arn}:*"
      },
      {
        Effect   = "Allow"
        Action   = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:Query"]
        Resource = aws_dynamodb_table.t.arn
      }
    ]
  })
}

resource "aws_lambda_function" "fn" {
  function_name    = var.naam
  role             = aws_iam_role.fn.arn
  runtime          = "python3.14"
  handler          = "app.handler"
  architectures    = ["arm64"]
  timeout          = 10
  filename         = data.archive_file.zip.output_path
  source_code_hash = data.archive_file.zip.output_base64sha256
  environment { variables = { TABLE = aws_dynamodb_table.t.name } }
  depends_on = [aws_cloudwatch_log_group.fn]
}

resource "aws_cloudwatch_metric_alarm" "err" {
  alarm_name          = "${var.naam}-errors"
  namespace           = "AWS/Lambda"
  metric_name         = "Errors"
  dimensions          = { FunctionName = var.naam }
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 5
  datapoints_to_alarm = 3
  threshold           = 2
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
}
```

```python file=src/app.py
def handler(event, context):
    return {"chai": "garam"}
```

Policeman plan ka JSON padhta hai:

```python file=policeman.py
import json
import sys

DATA = {"aws_dynamodb_table", "aws_s3_bucket", "aws_db_instance"}

def taara(policy):
    st = json.loads(policy)["Statement"]
    for s in [st] if isinstance(st, dict) else st:
        r = s.get("Resource", [])
        if s["Effect"] == "Allow" and "*" in ([r] if r == "*" else r):
            return True

def jaancho(plan):
    ch = plan["resource_changes"]
    naye = [(c, c["change"]["after"]) for c in ch
            if set(c["change"]["actions"]) & {"create", "update"}]
    band = sum(c["type"] == "aws_s3_bucket_public_access_block"
               for c, _ in naye)
    baltiyan = [c for c, _ in naye if c["type"] == "aws_s3_bucket"]
    if len(baltiyan) > band:
        yield "bucket par public block nahi"
    for c, a in naye:
        if c["type"] == "aws_cloudwatch_log_group" and \
                not a.get("retention_in_days"):
            yield f"{c['address']}: retention nahi"
        if a.get("policy") and taara(a["policy"]):
            yield f"{c['address']}: akela * resource"
        if "tags_all" in a and "project" not in (a["tags_all"] or {}):
            yield f"{c['address']}: project tag nahi"
    for c in ch:
        if "delete" in c["change"]["actions"] and c["type"] in DATA:
            yield f"{c['address']}: data mitega!"

if __name__ == "__main__":
    bura = list(jaancho(json.load(open(sys.argv[1]))))
    print(*bura, sep="\n") if bura else print("policeman: 0 galat")
    sys.exit(bool(bura))
```

Ab poora safar. `bura.tf` jaan-boojh kar kharab hai:

```hcl file=bura.txt
resource "aws_s3_bucket" "khula" { bucket = "chai-khula-bucket" }
resource "aws_cloudwatch_log_group" "bina" { name = "/chai/bina" }
resource "aws_sqs_queue" "q" { name = "chai-q" }
resource "aws_iam_role_policy" "sab" {
  role = "chai-prod"
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sqs:*", Resource = "*" }]
  })
}
```

```vsh
. ./nakli.sh
aws s3 mb s3://chai-tf-state
terraform init -input=false > /dev/null && terraform validate -no-color
cp bura.txt bura.tf && terraform plan -out=p > /dev/null
terraform show -json p > plan.json; python policeman.py plan.json || true
rm bura.tf && terraform plan -out=p > /dev/null
terraform show -json p > plan.json; python policeman.py plan.json
terraform apply -no-color p | grep "^Apply"
terraform plan -no-color | grep "^No changes"
```

Data mitane ki koshish, phir safai:

```vsh
. ./nakli.sh
terraform plan -destroy -out=d > /dev/null
terraform show -json d > plan.json; python policeman.py plan.json || true
terraform destroy -auto-approve -no-color | grep "^Destroy"
```

Pipeline, do role ke saath:

```yaml file=.github/workflows/infra.yml
name: infra
on:
  pull_request:
  push:
    branches: [main]
permissions: {}
concurrency:
  group: infra-${{ github.ref }}
env:
  ACC: arn:aws:iam::123456789012:role
jobs:
  plan:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      id-token: write
    steps:
    - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      with:
        persist-credentials: false
    # SHA lagao: 789683517d297d8e6dae7a179e3ab5483a61a739
    - uses: aws-actions/configure-aws-credentials@v6.3.3
      with:
        role-to-assume: ${{ env.ACC }}/infra-plan
        aws-region: ap-south-1
    # setup-terraform v4.0.1
    - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e
      with:
        terraform_wrapper: false
    - run: |
        terraform init -input=false
        terraform fmt -check -recursive
        terraform validate
        terraform plan -input=false -out=p
        terraform show -json p > plan.json
        python policeman.py plan.json
  apply:
    if: github.ref == 'refs/heads/main'
    needs: plan
    runs-on: ubuntu-latest
    timeout-minutes: 30
    environment: production
    permissions:
      contents: read
      id-token: write
    steps:
    - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      with:
        persist-credentials: false
    # SHA lagao: 789683517d297d8e6dae7a179e3ab5483a61a739
    - uses: aws-actions/configure-aws-credentials@v6.3.3
      with:
        role-to-assume: ${{ env.ACC }}/infra-apply
        aws-region: ap-south-1
    - uses: hashicorp/setup-terraform@dfe3c3f87815947d99a8997f908cb6525fc44e9e
      with:
        terraform_wrapper: false
    - run: |
        terraform init -input=false
        terraform plan -input=false -out=p
        terraform show -json p > plan.json
        python policeman.py plan.json
        terraform apply -input=false p
```

```vsh
actionlint .github/workflows/infra.yml && echo "infra.yml: theek"
```

- Policeman `after` dekhta hai: "apply ke baad cheez kaisi hogi". Apply se pehle pata chalta hai.
- Plan file (`p`) mein secret ho sakte hain. Ise artifact bana kar sabko mat do. Isliye `apply` job ne naya plan banaya aur policeman phir chala.
- Bucket ki jaanch yahan sirf ginti hai. Asli kaam mein har bucket ka apna block milao, ya taiyaar auzaar lo: **Checkov**, **Trivy**, OPA.
- PR se koi `infra-plan` role lega to woh sirf padh sake. Trust `pull_request` aur `ref:refs/heads/main` par, `infra-apply` ka trust sirf `environment:production` par.
