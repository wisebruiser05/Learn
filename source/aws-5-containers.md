# Part 5: Containers, code se infra, nazar

## 18. ECR, ECS, Fargate: dabba chalao

### Kahani
Tiffin service: dabbe ek jaise, ghar ka khana band. Dabbon ka **godown** hai (ECR). **Manager** ke paas parchi hai: "Riya ka dabba hamesha 2 ghar par hone chahiye, ek gira to naya bhejo" (ECS). Aur gaadi kiski? Apni rakho to petrol, service, driver tumhara (EC2). Ya kiraye ki: jitna chala utna paisa (Fargate).

### Matlab kya hai
Docker DevOps book ke Chapter 19-23 mein hai. Yahan AWS par chalana.

- **ECR** = AWS ka private image godown.
- **ECS** (Elastic Container Service) = container ka manager. **Cluster** = samuh ka naam.
- **Fargate** = container ke liye bina-server wali machine. EC2 dekhna nahi.
- **Task definition** = dabbe ki parchi: kaunsi image, kitna CPU/memory, port, log, secret. Har badlaav naya **revision**.
- **Task** = parchi se chala hua ek dabba. **Service** = "itne task hamesha chalte rahein", load balancer ke saath.
- Do **role**, log inhe mila dete hain. **Execution role** = ECS ke liye: image lana, log likhna, secret kholna. **Task role** = tumhare code ke liye: S3, DynamoDB.
- **Rolling deploy** = purane band karne se pehle naye chalao, thode-thode.
- **EKS** = AWS ka Kubernetes.

**App Runner?** Purane tutorials mein milega. Docs: 30 April 2026 se **naye customers ke liye band**. AWS uski jagah **ECS Express Mode** batata hai: image do, do role do, aur Fargate service, load balancer, HTTPS, autoscaling khud ban jaate hain.

| | Lambda | ECS Fargate | EKS |
|---|---|---|---|
| Kab | kabhi-kabhi, chhota kaam | hamesha chalti app | pehle se Kubernetes, ya bahut teams |
| Kharcha khaali baithe | nahi | haan | haan, aur cluster ka alag |
| Seekhna | kam | beech | bahut |

Seedha niyam: ek-do team aur Kubernetes ka koi khaas kaaran nahi to **ECS**. Kubernetes DevOps Chapter 29-31.

### Code
```dockerfile norun
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
USER 1000
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

ECR godown: tag badla na ja sake, aur purani images khud mitein:

```python
import json
import nakli
import boto3
from botocore.exceptions import ClientError

ecr = boto3.client("ecr")
r = ecr.create_repository(
    repositoryName="chai", imageTagMutability="IMMUTABLE",
    imageScanningConfiguration={"scanOnPush": True})["repository"]
print(r["repositoryUri"])
ecr.put_lifecycle_policy(repositoryName="chai", lifecyclePolicyText=
    json.dumps({"rules": [{
        "rulePriority": 1, "description": "20 rakho",
        "selection": {"tagStatus": "any", "countNumber": 20,
                      "countType": "imageCountMoreThan"},
        "action": {"type": "expire"}}]}))

def push(tag, layer):               # docker push ka naatak
    d = lambda c: {"digest": "sha256:" + c * 64, "size": 1,
                   "mediaType": "x"}
    ecr.put_image(repositoryName="chai", imageTag=tag, imageManifest=
        json.dumps({"schemaVersion": 2, "config": d("a"),
                    "layers": [d(layer)], "mediaType": "application/"
                    "vnd.docker.distribution.manifest.v2+json"}))

push("git-7f3a", "b")
try:
    push("git-7f3a", "c")           # wahi tag, alag image
except ClientError as e:
    print("mana:", e.response["Error"]["Code"])
```

Asli push, Docker ke saath:

```sh norun
U=123456789012.dkr.ecr.ap-south-1.amazonaws.com
aws ecr get-login-password | docker login -u AWS --password-stdin $U
docker build --platform linux/arm64 -t $U/chai:git-7f3a .
docker push $U/chai:git-7f3a
```

Task definition:

```json file=task.json
{
  "family": "chai",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "runtimePlatform": {"cpuArchitecture": "ARM64",
                      "operatingSystemFamily": "LINUX"},
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::123456789012:role/chai-ecs",
  "taskRoleArn": "arn:aws:iam::123456789012:role/chai-app",
  "containerDefinitions": [{
    "name": "app",
    "image": "123456789012.dkr.ecr.ap-south-1.amazonaws.com/chai:git-7f3a",
    "essential": true,
    "portMappings": [{"containerPort": 8000}],
    "readonlyRootFilesystem": true,
    "stopTimeout": 60,
    "environment": [{"name": "LOG_LEVEL", "value": "info"}],
    "secrets": [{"name": "DB_PASSWORD", "valueFrom":
      "arn:aws:secretsmanager:ap-south-1:123456789012:secret:chai/db"}],
    "healthCheck": {
      "command": ["CMD", "python", "-c",
        "import urllib.request as u;u.urlopen('http://localhost:8000/live')"],
      "interval": 15, "retries": 3, "startPeriod": 20},
    "logConfiguration": {
      "logDriver": "awslogs",
      "options": {"awslogs-group": "/ecs/chai",
                  "awslogs-region": "ap-south-1",
                  "awslogs-stream-prefix": "app"}}
  }]
}
```

Bhejne se pehle parchi ki jaanch:

```python file=parchi.py
import re

def jaancho(t):
    bura = []
    if not t.get("taskRoleArn"):
        bura.append("task role nahi: code AWS ko nahi bula payega")
    if t.get("taskRoleArn") == t.get("executionRoleArn"):
        bura.append("dono role ek hi hain")
    for c in t["containerDefinitions"]:
        tag = c["image"].rpartition("/")[2].partition(":")[2]
        if tag in ("", "latest"):
            bura.append("image ka pakka tag do")
        for e in c.get("environment", []):
            if re.search("PASS|SECRET|TOKEN|KEY", e["name"], re.I):
                bura.append(f"{e['name']} environment mein khula hai")
        if "logConfiguration" not in c:
            bura.append("log kahin nahi jayenge")
    return bura
```

```python
import copy
import json
from parchi import jaancho

t = json.load(open("task.json"))
print("hamari:", jaancho(t))
k = copy.deepcopy(t)
k["taskRoleArn"] = k["executionRoleArn"]
c = k["containerDefinitions"][0]
c["image"] = c["image"].split(":")[0]
c["environment"].append({"name": "DB_PASSWORD", "value": "chai123"})
print(*jaancho(k), sep="\n")
```

Service: 2 task hamesha, tooti image par khud wapas:

```python
import json
import nakli
import boto3

ecs, ec2 = boto3.client("ecs"), boto3.client("ec2")
ecs.create_cluster(clusterName="dukaan")
ecs.register_task_definition(**json.load(open("task.json")))
subnets = [s["SubnetId"] for s in ec2.describe_subnets()["Subnets"]][:2]
s = ecs.create_service(
    cluster="dukaan", serviceName="chai", taskDefinition="chai:1",
    desiredCount=2, launchType="FARGATE",
    deploymentConfiguration={
        "minimumHealthyPercent": 100, "maximumPercent": 200,
        "deploymentCircuitBreaker": {"enable": True, "rollback": True}},
    networkConfiguration={"awsvpcConfiguration": {
        "subnets": subnets, "assignPublicIp": "DISABLED"}})["service"]
print(s["status"], "chahiye:", s["desiredCount"], "|",
      s["taskDefinition"].split("/")[-1])

aas = boto3.client("application-autoscaling")
jagah = dict(ServiceNamespace="ecs", ResourceId="service/dukaan/chai",
             ScalableDimension="ecs:service:DesiredCount")
aas.register_scalable_target(**jagah, MinCapacity=2, MaxCapacity=10)
aas.put_scaling_policy(
    **jagah, PolicyName="cpu", PolicyType="TargetTrackingScaling",
    TargetTrackingScalingPolicyConfiguration={
        "TargetValue": 60.0, "PredefinedMetricSpecification": {
            "PredefinedMetricType": "ECSServiceAverageCPUUtilization"}})
print(aas.describe_scaling_policies(ServiceNamespace="ecs")
      ["ScalingPolicies"][0]["PolicyName"], "par 2 se 10")
```

Moto yahan sach mein container nahi chalata. **Rolling deploy** ke andar kya hota hai, uska chhota model:

```python
import math

def rolling(chahiye, kam, zyada, theek=True):
    """Har kadam: (purane, naye). kam/zyada = percent."""
    neeche = math.ceil(chahiye * kam / 100)
    upar = math.floor(chahiye * zyada / 100)
    purane, naye, log, fail = chahiye, 0, [(chahiye, 0)], 0
    while naye < chahiye:
        shuru = min(upar - purane - naye, chahiye - naye)
        if shuru <= 0:                       # jagah nahi: purana band
            purane -= min(purane, purane + naye - neeche)
        elif not theek:
            fail += 1
            if fail == 3:
                return log + [(purane, naye), "wapas"]
        else:
            naye += shuru
            log.append((purane, naye))       # naye taiyaar, ab purane band
            purane = max(0, min(purane, neeche - naye))
        if log[-1] != (purane, naye) or fail or shuru <= 0:
            log.append((purane, naye))
        if len(log) > 20:
            return log + ["atak gaya"]
    return log

print("100/200:", rolling(4, 100, 200))
print(" 50/100:", rolling(4, 50, 100))
print("tooti  :", rolling(4, 100, 200, theek=False))
print("100/100:", rolling(4, 100, 100)[-1])
```

### Line by line
- `IMMUTABLE`: `git-7f3a` hamesha wahi image. `latest` hota to kal kaunsa code chala, koi nahi bata sakta.
- Password `secrets` se aata hai. `environment` mein likha to console dekhne wala har koi padh lega.
- `stopTimeout: 60`: deploy par SIGTERM aata hai, app adhoori request poori kare (FastAPI book Chapter 23).
- `100/200`: 4 purane chalte rahe, 4 naye aaye, phir purane gaye. Kuch der double kharcha.
- `50/100`: pehle 2 band, phir naye. Sasta, par beech mein aadhi taakat.
- `tooti`: naye uthe hi nahi. **Circuit breaker** ne thodi koshish ke baad purane revision par wapas kiya. Purane 4 chalte rahe, user ko kuch pata nahi.
- `100/100`: na jagah hai naya chalane ki, na purana band kar sakte. Atak gaya. Asli mein bhi yahi hota hai.
- ECS mein `strategy` se **blue/green**, **linear**, **canary** bhi khud ke andar hain (soch: DevOps Chapter 17).

**Do taraf ki galti:**

| Dikha | Kaaran aksar |
|---|---|
| `CannotPullContainerError` | execution role, tag galat, ya private subnet se ECR ka raasta nahi (NAT ya endpoint) |
| Task baar-baar shuru-band | ALB health check fail, port galat, `/ready` dheema |
| Code mein `AccessDenied` | **task role** mein ijaazat nahi |
| `exec format error` | image x86 ki, Fargate ARM64 par |

**Safai:** service ko `desired-count 0`, phir service, phir **load balancer aur NAT** (yeh khaali bhi paisa khaate hain), phir ECR ki images.

### Galti mat karna
- Migration har task ke start par chalana. 10 task, 10 migration. Deploy se pehle ek alag `run-task`.
- Fargate task ko public subnet mein public IP ke saath, kyunki NAT mehnga laga. Kabhi theek ho sakta hai, par security group band rakho aur soch kar karo.
- Memory ki had bina naape. Paar hui to container maara jata hai (OOM), exit code 137.
- Ek container mein app, worker, cron sab. Alag task, alag scale.

### Yaad rakho
Parchi (task definition), dabba (task), manager (service). Execution role ECS ka, task role tumhare code ka. Tag kabhi `latest` nahi.

### Practice
Q18.1 Lambda, ECS Fargate ya EKS: (a) din mein 200 webhook, (b) FastAPI jo 24 ghante 500 rps, (c) company jiske 40 teams Kubernetes jaante hain.
Q18.2 Kis role mein: (a) S3 se menu padhna, (b) ECR se image, (c) `secrets` ka password kholna, (d) DynamoDB mein order likhna.
Q18.3 `jaancho` mein do niyam jodo: `readonlyRootFilesystem` sach ho, aur `cpu`/`memory` jodi Fargate mein chalti ho (256 par 512, 1024, 2048; 512 par 1024 se 4096).
Q18.4 `rolling(2, 100, 150)` ke kadam pehle kagaz par, phir chala kar likho.
Q18.5 Deploy ke baad 1 minute tak 502 aate hain, phir theek. Teen kaaran socho.

## 19. Terraform se AWS: naksha se ghar

### Kahani
Mistri ko bol-bol kar ghar banwaoge to doosra ghar kabhi waisa nahi banega. Naksha hai to 10 ghar same, aur 3 saal baad bhi pata hai deewar mein paani ka pipe kahan hai. Par naksha tabhi kaam ka jab **koi bina bataye deewar na tode**.

### Matlab kya hai
Terraform ki neev (resource, variable, plan, apply, state) DevOps book Chapter 32 mein hai. Yahan AWS wali baatein.

- **Provider** = Terraform ka AWS wala tarjuman. Version pakka likho.
- **State** = Terraform ki yaaddasht: kaunsa naksha kis asli cheez se juda hai. Isme secret bhi ho sakte hain.
- **State S3 mein** = team ek hi yaaddasht dekhe. **Lock** = ek samay ek hi apply. Ab S3 khud lock karta hai (`use_lockfile`). Purana DynamoDB wala tareeka hataya ja raha hai.
- **Module** = baar-baar kaam aane wala naksha ka tukda.
- **Drift** = kisi ne console se badal diya, naksha aur sach alag.

| Auzaar | Bhasha | Kab |
|---|---|---|
| **Terraform** (ya OpenTofu) | HCL | kai cloud, sabse aam |
| **CloudFormation** | YAML/JSON | sirf AWS, state AWS sambhalta hai |
| **CDK** | Python, TypeScript | code pasand, peeche CloudFormation |
| **SAM** | chhota YAML | sirf serverless, peeche CloudFormation |

Ek chuno aur team mein wahi chalao. Isi book ka final project Terraform se hai.

### Code
```hcl file=main.tf
terraform {
  required_version = ">= 1.11"
  required_providers {
    aws     = { source = "hashicorp/aws", version = "~> 6.0" }
    archive = { source = "hashicorp/archive", version = "~> 2.7" }
  }
  backend "s3" {
    bucket       = "riya-tf-state"
    key          = "chai/practice.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = "ap-south-1"
  default_tags {
    tags = { project = "practice", banaya = "terraform" }
  }
}

module "net" {
  source = "./modules/net"
  cidr   = "10.20.0.0/16"
}

module "chai" {
  source = "./modules/fn"
  naam   = "chai"
}

resource "aws_s3_bucket" "files" {
  bucket = "riya-chai-files"
}

resource "aws_s3_bucket_public_access_block" "files" {
  bucket                  = aws_s3_bucket.files.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

output "subnets" { value = sort(keys(module.net.private)) }
output "fn" { value = module.chai.naam }
```

Module `net`: do AZ mein private subnet, S3 ke liye muft darwaza:

```hcl file=modules/net/main.tf
variable "cidr" {
  type = string
  validation {
    condition     = can(cidrsubnet(var.cidr, 8, 0))
    error_message = "Sahi CIDR do, jaise 10.20.0.0/16."
  }
}

locals {
  az = { "ap-south-1a" = 0, "ap-south-1b" = 1 }
}

resource "aws_vpc" "v" {
  cidr_block           = var.cidr
  enable_dns_hostnames = true
}

resource "aws_subnet" "private" {
  for_each          = local.az
  vpc_id            = aws_vpc.v.id
  availability_zone = each.key
  cidr_block        = cidrsubnet(var.cidr, 8, each.value)
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.v.id
}

resource "aws_route_table_association" "private" {
  for_each       = aws_subnet.private
  subnet_id      = each.value.id
  route_table_id = aws_route_table.private.id
}

resource "aws_vpc_endpoint" "s3" {
  vpc_id          = aws_vpc.v.id
  service_name    = "com.amazonaws.ap-south-1.s3"
  route_table_ids = [aws_route_table.private.id]
}

output "private" {
  value = { for az, s in aws_subnet.private : az => s.id }
}
```

Module `fn`: ek Lambda aur uska poora parivaar:

```hcl file=modules/fn/main.tf
variable "naam" { type = string }

data "archive_file" "zip" {
  type        = "zip"
  source_dir  = "${path.root}/src"
  output_path = "${path.root}/build/${var.naam}.zip"
}

data "aws_iam_policy_document" "lambda" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "fn" {
  name               = "${var.naam}-fn"
  assume_role_policy = data.aws_iam_policy_document.lambda.json
}

resource "aws_cloudwatch_log_group" "fn" {
  name              = "/aws/lambda/${var.naam}"
  retention_in_days = 14
}

resource "aws_iam_role_policy" "log" {
  role = aws_iam_role.fn.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
      Resource = "${aws_cloudwatch_log_group.fn.arn}:*"
    }]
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
  depends_on       = [aws_cloudwatch_log_group.fn]
}

output "naam" { value = aws_lambda_function.fn.function_name }
```

```python file=src/app.py
def handler(event, context):
    return {"ok": True}
```

State wala bucket sabse pehle, haath se (murgi pehle ya anda):

```vsh
. ./nakli.sh
aws s3 mb s3://riya-tf-state
aws s3api put-bucket-versioning --bucket riya-tf-state \
  --versioning-configuration Status=Enabled
terraform init -input=false > /dev/null && echo "init: ho gaya"
terraform fmt -check -recursive && terraform validate -no-color
terraform apply -auto-approve -no-color | grep "^Apply"
terraform apply -auto-approve -no-color | grep "^Apply"
terraform output -json subnets
aws s3 ls s3://riya-tf-state --recursive | awk '{print $4}'
```

Apply do baar kyun? Moto naye bucket ke tag bhool jata hai, doosri baar lag jaate hain. Asli AWS par doosri baar `0 changed` aana chahiye.

Asli kaam mein `-auto-approve` nahi. `plan -out=p` padho, kisi ko dikhao, phir `apply p`.

**Drift.** Kisi ne raat ko console se log ki umar badal di:

```vsh
. ./nakli.sh
aws logs put-retention-policy --log-group-name /aws/lambda/chai \
  --retention-in-days 3653
terraform plan -no-color -detailed-exitcode > plan.txt || echo "exit: $?"
grep -E "will be|retention|^Plan" plan.txt
```

**Lock.** Aman ka apply chal raha hai (uska lock hum khud rakh dete hain):

```vsh
. ./nakli.sh
echo '{"ID":"aman-1","Operation":"OperationTypeApply","Who":"aman@pc"}' > l
aws s3 cp l s3://riya-tf-state/chai/practice.tfstate.tflock --quiet
terraform plan -no-color 2>&1 | grep -E "Error: |^. +(ID|Who): |^ +(ID|Who): "
aws s3 rm s3://riya-tf-state/chai/practice.tfstate.tflock --quiet
```

**Safai**, ek line mein. Isi liye Terraform:

```vsh
. ./nakli.sh
terraform plan -destroy -no-color | grep "^Plan"
terraform destroy -auto-approve -no-color | grep "^Destroy"
aws lambda list-functions --query 'length(Functions)'
```

Wahi Lambda, **SAM** mein. Chhota template, jaanch `cfn-lint` se:

```yaml file=sam.yaml
AWSTemplateFormatVersion: "2010-09-09"
Transform: AWS::Serverless-2016-10-31
Resources:
  Chai:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.14
      Architectures: [arm64]
      Handler: app.handler
      CodeUri: src/
      Timeout: 10
      Events:
        Menu:
          Type: HttpApi
          Properties:
            Path: /menu
            Method: get
  Orders:
    Type: AWS::DynamoDB::Table
    DeletionPolicy: Retain
    UpdateReplacePolicy: Retain
    Properties:
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - {AttributeName: id, AttributeType: S}
      KeySchema:
        - {AttributeName: id, KeyType: HASH}
```

```vsh
cfn-lint sam.yaml && echo "sam.yaml: theek"
sed 's/AttributeType: S/AttributeType: X/' sam.yaml > bura.yaml
cfn-lint --format parseable bura.yaml | cut -d: -f6-
```

**CDK** mein wahi, Python se (is computer par CDK nahi hai, isliye sirf dikhaya):

```python norun
from aws_cdk import App, Duration, Stack, aws_lambda as lam

class Chai(Stack):
    def __init__(self, scope, id):
        super().__init__(scope, id)
        lam.Function(self, "Fn", runtime=lam.Runtime.PYTHON_3_14,
                     handler="app.handler", timeout=Duration.seconds(10),
                     code=lam.Code.from_asset("src"))

app = App()
Chai(app, "chai")
app.synth()
```

### Line by line
- `default_tags`: har cheez par tag khud. Kharcha dekhna aur safai dono aasaan (Chapter 24).
- `~> 6.0`: 6 ke andar naya chalega, 7 nahi. `.terraform.lock.hcl` Git mein rakho.
- `for_each = local.az`, `count` nahi. `count` mein beech ka AZ hataya to baaki ka number khisak jata hai aur Terraform unhe **mita kar** phir banata hai.
- `source_code_hash` nahi likha to code badalne par bhi Lambda nahi badlega.
- Log group khud banaya, umar 14 din. Nahi banate to Lambda khud banata hai, **hamesha ke liye**.
- Drift: exit code 2 = "farq hai". Plan bola 3653 se 14 karunga. Roz raat CI mein yeh plan chalao, 2 aaye to batao.
- Lock laga tha to plan ruka. `force-unlock` sirf tab jab pakka ho ki doosra apply mar chuka hai.
- State bucket mein versioning: state bigdi to pichla version wapas.
- `destroy` se pehle `plan -destroy` padho. Production mein database par `prevent_destroy` aur AWS ki `deletion_protection` dono.
- `DeletionPolicy: Retain`: CloudFormation stack mitaya to bhi table bachegi.

**dev, prod alag kaise?** Alag state file, aur ho sake to alag AWS account. Ek hi state mein dono rakhe to dev ki galti prod tak jaati hai.

### Galti mat karna
- State file Git mein. Usme password khule ho sakte hain.
- Plan mein `must be replaced` ko bina padhe haan bolna. Database par iska matlab **data gaya**.
- Ek badi state mein poori company. Network, data, app alag state mein.
- Console se "bas ek baar" badalna.
- Internet ka module bina padhe, bina version ke.

### Yaad rakho
Naksha Git mein, state S3 mein lock ke saath, plan insaan padhe. Console sirf dekhne ke liye.

### Practice
Q19.1 `terraform plan` bola: `aws_db_instance.main must be replaced`. Kya karoge? Teen kadam.
Q19.2 Python likho jo `terraform show -json` jaise plan mein se mitne ya badal kar banne wali cheezein nikaale, aur database ho to exit 1.
Q19.3 `for_each` aur `count`: list `[a, b, c]` se `b` hataya. Dono mein kya-kya mitega? Python se dikhao.
Q19.4 Haath se bana bucket ab Terraform mein lana hai, bina mitaye. Kaise? (HCL likho.)
Q19.5 Terraform, CDK, SAM: teen team ke liye chuno: (a) 5 Lambda wala startup, (b) AWS + Cloudflare + GitHub, (c) TypeScript team, sirf AWS.

## 20. CI/CD: GitHub se AWS

### Kahani
Pehle driver ko ghar ki asli chaabi de di jaati thi. Chaabi kho gayi to taala badlo. Ab gate par driver apna ID dikhata hai, guard dekhta hai "haan, tumhari company, aaj ki trip" aur **1 ghante ka pass** deta hai. Shaam ko pass kaagaz ka tukda hai.

### Matlab kya hai
CI, CD aur pipeline ki suraksha DevOps Chapter 13-17 mein hai. Yahan AWS se jodna.

- **OIDC role** = GitHub har job ko ek signed pehchaan deta hai. AWS use dekh kar thodi der ka role deta hai. GitHub mein **koi AWS key nahi**.
- **Trust policy** = kaunsi repo, kaunsa environment yeh role le sakta hai. Asli taala yahi hai.
- **`sub`** = pehchaan ka naam. `repo:dukaan/chai:environment:production`. **Naya:** 15 July 2026 ke baad bani repo mein id bhi: `repo:dukaan@123/chai@456:...`. Naam badal kar koi purani repo ban kar na aa sake.
- **Rollback** = wapas pichli **bani hui** cheez par. Dobara build nahi.

### Code
Provider aur role, ek baar banane hain:

```python file=role.py
import json
import nakli
import boto3

GH = "token.actions.githubusercontent.com"
ACC = "arn:aws:iam::123456789012"

def trust(sub):
    return {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow", "Action": "sts:AssumeRoleWithWebIdentity",
        "Principal": {"Federated": f"{ACC}:oidc-provider/{GH}"},
        "Condition": {"StringEquals": {
            f"{GH}:aud": "sts.amazonaws.com", f"{GH}:sub": sub}}}]}

R = "arn:aws:%s:ap-south-1:123456789012:%s"
kaam = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Allow", "Action": "ecr:GetAuthorizationToken",
     "Resource": "*"},
    {"Effect": "Allow", "Resource": R % ("ecr", "repository/chai"),
     "Action": ["ecr:BatchCheckLayerAvailability", "ecr:PutImage",
                "ecr:InitiateLayerUpload", "ecr:UploadLayerPart",
                "ecr:CompleteLayerUpload", "ecr:BatchGetImage"]},
    {"Effect": "Allow", "Resource": "*",
     "Action": ["ecs:RegisterTaskDefinition",
                "ecs:DescribeTaskDefinition"]},
    {"Effect": "Allow", "Resource": R % ("ecs", "service/dukaan/chai"),
     "Action": ["ecs:UpdateService", "ecs:DescribeServices"]},
    {"Effect": "Allow", "Action": "iam:PassRole",
     "Resource": [f"{ACC}:role/chai-ecs", f"{ACC}:role/chai-app"],
     "Condition": {"StringEquals": {
         "iam:PassedToService": "ecs-tasks.amazonaws.com"}}}]}
```

```python
import json
import nakli
import boto3
from role import GH, kaam, trust

iam = boto3.client("iam")
iam.create_open_id_connect_provider(
    Url=f"https://{GH}", ClientIDList=["sts.amazonaws.com"])
iam.create_role(
    RoleName="chai-deploy", MaxSessionDuration=3600,
    AssumeRolePolicyDocument=json.dumps(
        trust("repo:dukaan@123/chai@456:environment:production")))
iam.put_role_policy(RoleName="chai-deploy", PolicyName="deploy",
                    PolicyDocument=json.dumps(kaam))
t = iam.get_role(RoleName="chai-deploy")["Role"]
print(t["Arn"])
for k, v in t["AssumeRolePolicyDocument"]["Statement"][0][
        "Condition"]["StringEquals"].items():
    print(" ", k.split(":")[-1], "=", v)
```

Trust policy hi sab kuch hai. Isliye use jaancho, dheeli ho to CI laal:

```python file=trust_jaanch.py
def dheela(policy):
    bura = []
    for s in policy["Statement"]:
        c = s.get("Condition", {})
        sub = [(op, v) for op, d in c.items() for k, v in d.items()
               if k.endswith(":sub")]
        aud = [k for d in c.values() for k in d if k.endswith(":aud")]
        if not aud:
            bura.append("aud nahi")
        if not sub:
            bura.append("sub nahi: poora GitHub aa sakta hai")
        for op, v in sub:
            for x in [v] if isinstance(v, str) else v:
                repo, _, baaki = x.removeprefix("repo:").partition(":")
                if "*" in repo:
                    bura.append(f"repo mein taara: {x}")
                elif baaki in ("", "*") or "pull_request" in baaki:
                    bura.append(f"koi bhi branch ya PR: {x}")
    return bura
```

```python
from role import trust
from trust_jaanch import dheela

for sub in ("repo:dukaan@123/chai@456:environment:production",
            "repo:dukaan/*:ref:refs/heads/main",
            "repo:dukaan/chai:*"):
    print(dheela(trust(sub)) or "theek")
p = trust("x")
p["Statement"][0]["Condition"] = {}
print(dheela(p))
```

Pipeline: test, image, deploy:

```yaml file=.github/workflows/deploy.yml
name: deploy
on:
  push:
    branches: [main]
permissions: {}
concurrency:
  group: deploy-production
  cancel-in-progress: false
env:
  IMAGE: 123456789012.dkr.ecr.ap-south-1.amazonaws.com/chai
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
    steps:
    # checkout v7.0.1
    - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      with:
        persist-credentials: false
    # setup-uv v10.4.2
    - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951
    - run: uv run pytest -q
  deploy:
    needs: test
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
        role-to-assume: arn:aws:iam::123456789012:role/chai-deploy
        aws-region: ap-south-1
    - run: >
        aws ecr get-login-password |
        docker login -u AWS --password-stdin "${IMAGE%/*}"
    # buildx v4.4.1
    - uses: docker/setup-buildx-action@f87e5991a6d7451dcb8d9637bfbc97413f497069
    # build-push v7.4.0
    - uses: docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc
      with:
        context: .
        push: true
        platforms: linux/arm64
        tags: ${{ env.IMAGE }}:git-${{ github.sha }}
    - run: ./deploy.sh "$IMAGE:git-$GITHUB_SHA"
```

```vsh
actionlint .github/workflows/deploy.yml && echo "deploy.yml: theek"
sed 's/id-token: write/id-tokn: write/' .github/workflows/deploy.yml > b.yml
actionlint -oneline b.yml | cut -d: -f4- | cut -c1-74
```

Aur `deploy.sh`: parchi mein nayi image, naya revision, ruko, phir **sach mein** dekho:

```bash file=deploy.sh norun
#!/usr/bin/env bash
set -euo pipefail
jq --arg i "$1" '.containerDefinitions[0].image = $i' task.json > t.json
REV=$(aws ecs register-task-definition --cli-input-json file://t.json \
  --query taskDefinition.taskDefinitionArn --output text)
S=(--cluster dukaan)
aws ecs update-service "${S[@]}" --service chai \
  --task-definition "$REV" > /dev/null
aws ecs wait services-stable "${S[@]}" --services chai
AB=$(aws ecs describe-services "${S[@]}" --services chai \
  --query 'services[0].taskDefinition' --output text)
[ "$AB" = "$REV" ] || { echo "wapas ho gaya: $AB"; exit 1; }
```

**Lambda ka deploy aur rollback**, alias se. Pehle 10% logon ko naya, phir sab, ya wapas:

```python file=lamdeploy.py
import io
import json
import zipfile
import nakli
import boto3

lam = boto3.client("lambda")
F, A = "chai", "live"

def zip_banao(code):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("app.py", code)
    return b.getvalue()

def ab():
    a = lam.get_alias(FunctionName=F, Name=A)
    w = a.get("RoutingConfig", {}).get("AdditionalVersionWeights", {})
    return a["FunctionVersion"], w

def deploy(code, sehat, hissa=0.1):
    purana, _ = ab()
    naya = lam.update_function_code(
        FunctionName=F, ZipFile=zip_banao(code), Publish=True)["Version"]
    lam.update_alias(FunctionName=F, Name=A, FunctionVersion=purana,
                     RoutingConfig={"AdditionalVersionWeights":
                                    {naya: hissa}})
    print(f"canary: {purana} ke saath {ab()[1]}")
    theek = sehat(naya)                    # alarm dekho, kuch minute
    lam.update_alias(FunctionName=F, Name=A,
                     FunctionVersion=naya if theek else purana,
                     RoutingConfig={"AdditionalVersionWeights": {}})
    print("sab par" if theek else "WAPAS", ab()[0])
```

```python
import json
import boto3
from lamdeploy import A, F, ab, deploy, lam, zip_banao

role = boto3.client("iam").create_role(
    RoleName="fn", AssumeRolePolicyDocument=json.dumps({
        "Version": "2012-10-17", "Statement": [{
            "Effect": "Allow", "Action": "sts:AssumeRole",
            "Principal": {"Service": "lambda.amazonaws.com"}}]})
)["Role"]["Arn"]
lam.create_function(FunctionName=F, Runtime="python3.14", Role=role,
                    Handler="app.handler", Publish=True,
                    Code={"ZipFile": zip_banao("v = 1")})
lam.create_alias(FunctionName=F, Name=A, FunctionVersion="1")
deploy("v = 2", sehat=lambda v: True)
deploy("v = 3  # bug", sehat=lambda v: False)
```

ECS ka rollback: pichla revision, wahi image:

```sh norun
aws ecs update-service --cluster dukaan --service chai \
  --task-definition chai:41
aws ecs wait services-stable --cluster dukaan --services chai
```

### Line by line
- `id-token: write` na ho to OIDC token milta hi nahi. Sabse aam galti, aur `actionlint` galat spelling pakad leta hai.
- `environment: production`: `sub` mein environment aata hai, aur GitHub mein us environment par "kaun haan bolega" laga sakte ho.
- `iam:PassRole` sirf do role ke liye. `*` diya to pipeline koi bhi taakatwar role task ko de sakti hai.
- Trust ki jaanch: `repo:dukaan/chai:*` mein PR ka code bhi role le leta. `Condition` khaali: poori duniya ka GitHub.
- `cancel-in-progress: false`: deploy beech mein mat kaato.
- `services-stable` ka intezaar na ho to pipeline hari, jabki service gir rahi. Par akela woh bhi kaafi nahi: circuit breaker **purane** revision par laut kar bhi service stable ho jaati hai. Isliye aakhri line jaanchti hai ki naya revision hi chal raha hai.
- `configure-aws-credentials` ki line yahan jagah ki wajah se tag par hai. Asli file mein upar wala SHA lagao, baaki sab ki tarah.
- `deploy.sh` moto par poora nahi chalta (ECS sach mein task nahi chalata), isliye output nahi dikhaya. `git` mein ise chalane layak rakho: `chmod +x`.
- Lambda alias: v2 pehle 10%, phir sab. v3 kharab, ek pal mein v2 wapas, bina build. Yahi kaam **CodeDeploy** alarm dekh kar khud kar sakta hai.
- `sehat` yahan naatak hai. Asli mein `live` alias ka error alarm dekho (Chapter 21).
- Moto trust policy ki `sub` shart ko token se nahi milata. Asli AWS par pehle din galat repo se koshish karke dekho ki **mana hota hai**.

**Terraform pipeline mein:** PR par `plan` (sirf padhne wala role), merge ke baad `apply` (likhne wala role, environment ki haan ke saath). Do role, kabhi ek nahi.

AWS ke apne auzaar bhi hain: **CodeBuild**, **CodePipeline**, **CodeDeploy**. Company poori AWS mein ho to milenge. Soch wahi hai.

### Galti mat karna
- `AWS_ACCESS_KEY_ID` GitHub secrets mein. OIDC hai na.
- Deploy role ko `AdministratorAccess`.
- Actions ko `@v6` par chhodna. SHA par pin (DevOps Chapter 15).
- Rollback kabhi chala kar na dekhna. Har mahine ek baar jaan-boojh kar karo.
- Database migration jo purane code ko tod de. Rollback tab kaam nahi aata: expand, phir contract (Databases book).

### Yaad rakho
Key nahi, OIDC. `sub` pakka. Image ek baar bane, tag SHA. Rollback = pichli bani hui cheez.

### Practice
Q20.1 `Not authorized to perform sts:AssumeRoleWithWebIdentity`. Kram se char jagah batao jahan dekhoge.
Q20.2 Sirf padhne wale plan role ka trust likho jo **PR** se chale. `dheela` ismein kya bolega, aur kyun yahan theek hai?
Q20.3 Workflow likho: haath se chalne wala (`workflow_dispatch`) ECS rollback, revision number input ke saath. actionlint se jaancho. (Input ko seedha `run` mein mat chipkao.)
Q20.4 Deploy hara hua, par 5 minute baad error badhe. Pipeline ko kya aur dekhna chahiye tha?
Q20.5 `sehat(naya)` asli jaisa likho: list mein aayi 100 request ke status se, 2% se zyada 5xx ho ya 20 se kam request ho to `False`.

## 21. CloudWatch, X-Ray, CloudTrail: nazar

### Kahani
Colony mein teen cheezein hain. Bijli-paani ke **meter** (CloudWatch metrics). Courier ki **tracking**: kaunse office mein kitni der ruka (X-Ray). Aur gate ka **register**: kaun aaya, kab, kya le gaya (CloudTrail). Meter batata hai kuch galat hai, tracking batati hai kahan, register batata hai **kisne**.

### Matlab kya hai
Observability ki soch (RED, SLO, on-call) DevOps Chapter 33-36 mein hai. Yahan AWS ke auzaar.

- **CloudWatch Logs** = log ka ghar. **Log group** = ek app, **retention** = kitne din. **Logs Insights** = log par sawaal poochne ki bhasha.
- **Metric** = samay ke saath number. **Dimension** = uska label (`route=/orders`). Har alag dimension = alag metric = **alag paisa**.
- **EMF** = log ki ek khaas line jisse metric khud ban jata hai.
- **Alarm** = metric had paar kare to SNS ko batao. **Dashboard** = sab ek page par.
- **X-Ray / trace** = ek request ka poora safar. X-Ray ke purane **SDK** ab maintenance mode mein hain (25 Feb 2026 se). Naya raasta **OpenTelemetry**, dekhne ki jagah wahi AWS.
- **CloudTrail** = har AWS API call: kisne, kab, kahan se. **Audit** isi se.
- **GuardDuty** = in logs mein chor dhoondhne wala. **Config** = "har bucket band hai?" jaisi jaanch aur kab kya badla. **Security Hub** = sab ek jagah.

### Code
Log JSON mein, metric usi line mein (EMF):

```python file=nazar.py
import json
import time

def emf(route, status, ms, request_id, ab=time.time):
    """Ek line: log bhi, metric bhi. request_id dimension NAHI."""
    return json.dumps({
        "_aws": {"Timestamp": int(ab() * 1000), "CloudWatchMetrics": [{
            "Namespace": "Chai", "Dimensions": [["route"]],
            "Metrics": [{"Name": "ms", "Unit": "Milliseconds"},
                        {"Name": "errors", "Unit": "Count"}]}]},
        "route": route, "ms": ms, "errors": int(status >= 500),
        "status": status, "request_id": request_id})
```

```python
import textwrap
from nazar import emf

line = emf("/orders", 201, 42, "r-1", ab=lambda: 1_800_000_000)
print(textwrap.fill(line, 74))           # asli mein ek hi line: print(line)
```

Log group, dhoondhna, aur alarm:

```python
import json
import time
import nakli
import boto3

logs, cw = boto3.client("logs"), boto3.client("cloudwatch")
logs.create_log_group(logGroupName="/ecs/chai")
logs.put_retention_policy(logGroupName="/ecs/chai", retentionInDays=30)
logs.create_log_stream(logGroupName="/ecs/chai", logStreamName="t1")
ab = int(time.time() * 1000)
logs.put_log_events(
    logGroupName="/ecs/chai", logStreamName="t1", logEvents=[
        {"timestamp": ab - 100 + n, "message": json.dumps(
            {"level": lv, "route": "/orders", "request_id": f"r{n}"})}
        for n, lv in enumerate(["info", "error", "info"])])
r = logs.filter_log_events(logGroupName="/ecs/chai",
                           filterPattern="error")
print([json.loads(e["message"])["request_id"] for e in r["events"]])

topic = boto3.client("sns").create_topic(Name="jaago")["TopicArn"]
cw.put_metric_alarm(
    AlarmName="chai-errors", AlarmDescription="Runbook: wiki/chai-errors",
    Namespace="Chai", MetricName="errors", Statistic="Sum",
    Dimensions=[{"Name": "route", "Value": "/orders"}],
    Period=60, EvaluationPeriods=5, DatapointsToAlarm=3, Threshold=5,
    ComparisonOperator="GreaterThanThreshold",
    TreatMissingData="notBreaching", AlarmActions=[topic],
    OKActions=[topic])
a = cw.describe_alarms(AlarmNames=["chai-errors"])["MetricAlarms"][0]
print(a["AlarmName"], "|", a["EvaluationPeriods"], "mein se",
      a["DatapointsToAlarm"], "| >", a["Threshold"])
```

`5 mein se 3` ka matlab: pichle 5 minute mein se 3 bure hon. Khud banao:

```python
def alarm(points, had, n, m, khaali="theek"):
    """points: har minute ka number, None = data hi nahi."""
    halat = []
    for i in range(len(points)):
        khidki = points[max(0, i - n + 1): i + 1]
        bura = sum((p is None and khaali == "bura") or
                   (p is not None and p > had) for p in khidki)
        halat.append("A" if bura >= m else ".")
    return "".join(halat)

p = [0, 9, 0, 0, 0, 8, 9, 0, 7, 0, 0, 0]
print("1 mein se 1:", alarm(p, 5, 1, 1))
print("5 mein se 3:", alarm(p, 5, 5, 3))
band = [1, 1, None, None, None]
print("app band, khaali=theek:", alarm(band, 5, 3, 3),
      "| khaali=bura:", alarm(band, 5, 3, 3, "bura"))
```

**Logs Insights** ki bhasha. Moto ise theek se nahi chalata, isliye query sirf dikhayi:

```text norun
fields @timestamp, route, status, ms, request_id
| filter status >= 500
| stats count() as kitne, pct(ms, 95) as p95 by route, bin(5m)
| sort kitne desc
| limit 20
```

**Trace**, OpenTelemetry se. Yahan safar computer par hi pakda, asli mein ADOT collector X-Ray ko bhejta hai:

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter)

dabba = InMemorySpanExporter()
p = TracerProvider()
p.add_span_processor(SimpleSpanProcessor(dabba))
trace.set_tracer_provider(p)
t = trace.get_tracer("chai")

with t.start_as_current_span("POST /orders") as s:
    s.set_attribute("http.route", "/orders")
    with t.start_as_current_span("dynamodb PutItem"):
        pass
    with t.start_as_current_span("sqs SendMessage") as q:
        q.set_attribute("messaging.system", "aws_sqs")

spans = dabba.get_finished_spans()
naam = {x.context.span_id: x.name for x in spans}
for x in sorted(spans, key=lambda x: x.start_time):
    print(f"{x.name:<18} upar: {naam.get(x.parent and x.parent.span_id)}")
print("ek hi trace:", len({x.context.trace_id for x in spans}) == 1)
```

**CloudTrail** ka register. Trail banao, aur events mein khatra dhoondho (events namoone ke hain):

```python
import nakli
import boto3

s3, ct = boto3.client("s3"), boto3.client("cloudtrail")
s3.create_bucket(Bucket="riya-audit", CreateBucketConfiguration={
    "LocationConstraint": "ap-south-1"})
ct.create_trail(Name="sab", S3BucketName="riya-audit",
                IsMultiRegionTrail=True, EnableLogFileValidation=True)
ct.start_logging(Name="sab")
print("likh raha hai:", ct.get_trail_status(Name="sab")["IsLogging"])

def ev(naam, kaun="IAMUser", mfa=None, **param):
    e = {"eventName": naam, "requestParameters": param,
         "userIdentity": {"type": kaun, "userName": "aman"}}
    if mfa:
        e["additionalEventData"] = {"MFAUsed": mfa}
    return e

def khatra(e):
    n, p = e["eventName"], e["requestParameters"]
    if e["userIdentity"]["type"] == "Root":
        return "root chala"
    if n == "ConsoleLogin" and \
            e.get("additionalEventData", {}).get("MFAUsed") == "No":
        return "bina MFA login"
    if n in ("StopLogging", "DeleteTrail", "DeleteDetector"):
        return "nazar band karne ki koshish"
    if n == "AuthorizeSecurityGroupIngress" and "0.0.0.0/0" in str(p) \
            and p.get("port") in (22, 3389, 5432):
        return f"port {p['port']} duniya ke liye khula"
    if n == "CreateAccessKey":
        return "nayi lambi chaabi bani"

for e in (ev("ListBuckets"), ev("CreateUser", kaun="Root"),
          ev("ConsoleLogin", mfa="No"), ev("StopLogging"),
          ev("AuthorizeSecurityGroupIngress", cidr="0.0.0.0/0", port=22),
          ev("AuthorizeSecurityGroupIngress", cidr="0.0.0.0/0", port=443)):
    print(f"{e['eventName']:<30}", khatra(e) or "-")
```

GuardDuty aur Config chalu karna:

```python
import nakli
import boto3

d = boto3.client("guardduty").create_detector(
    Enable=True, FindingPublishingFrequency="FIFTEEN_MINUTES")
print("GuardDuty chalu:", bool(d["DetectorId"]))
cfg = boto3.client("config")
cfg.put_configuration_recorder(ConfigurationRecorder={
    "name": "default", "roleARN": "arn:aws:iam::123456789012:role/cfg",
    "recordingGroup": {"allSupported": False,
                       "resourceTypes": ["AWS::S3::Bucket"]}})
cfg.put_config_rule(ConfigRule={
    "ConfigRuleName": "bucket-band", "Source": {
        "Owner": "AWS",
        "SourceIdentifier": "S3_BUCKET_PUBLIC_READ_PROHIBITED"}})
print([r["ConfigRuleName"]
       for r in cfg.describe_config_rules()["ConfigRules"]])
```

### Line by line
- EMF mein `request_id` log mein hai, `Dimensions` mein nahi. Use dimension banate to har request ek nayi metric, bill lakhon mein.
- 1 mein se 1: teen alag jagah ghanti, ek pal ke jhatke par bhi. 5 mein se 3: sirf tab jab dikkat tiki. Raat ki neend isi mein hai.
- App poori band ho to metric aata hi nahi. `notBreaching` ke saath alarm **chup** rahega. Isliye ek alag alarm: "request 0 ho gayi" ya bahar se jaanch (**Synthetics canary**).
- Alarm ke description mein runbook. 3 baje dimaag nahi chalta.
- Trace mein `PutItem` aur `SendMessage` dono ke upar `POST /orders`, sab ek trace. Queue ke paar le jaane ke liye trace id message ke saath bhejo.
- CloudTrail bina kuch kiye **90 din** ka register deta hai (management events, muft dekhna). Usse zyada, ya `kisne file padhi` (data events, alag paisa) ke liye trail.
- `StopLogging` chor ka pehla kaam hota hai. Audit bucket **alag account** mein rakho.
- Port 443 khula theek, 22 nahi.
- GuardDuty aur Config moto mein sirf chalu hote hain, kuch dhoondhte nahi.

**Pehle din kya lagana hai:** budget alarm (Chapter 2), har log group par retention, API ka 5xx aur p99 alarm, DLQ mein message > 0 alarm, database ki disk aur connection alarm, multi-region trail, GuardDuty.

**Kharcha:** log mein sabse zyada paisa **andar aane** ka hota hai, rakhne ka kam. DEBUG log production mein chalu chhoda to bill dikhega. Log class **Infrequent Access** sasti hai, par banate waqt hi chunni padti hai aur suvidha kam. GuardDuty aur Config bhi istemaal par paisa lete hain. **Safai:** practice ke baad detector, recorder, trail, purane log group mitao.

### Galti mat karna
- Retention set na karna. Default: **hamesha**.
- Average dekh kar khush hona. p95, p99 dekho.
- 80 alarm, sab email par. Koi nahi padhta. Jagane wale 5, baaki dashboard.
- Token, password, phone log mein. CloudWatch Logs ka data protection mask kar sakta hai, par pehle likho hi mat.

### Yaad rakho
Metric: kuch galat hai. Trace: kahan. Log: kya. CloudTrail: kisne. Retention aur dimension par nazar, wahi bill hain.

### Practice
Q21.1 Kaunsa auzaar: (a) kal raat bucket kisne mitaya, (b) checkout dheema kyun, (c) CPU 90% par batao, (d) kya koi bucket public hai.
Q21.2 5 route, 4 status class, 3 region, aur galti se 10,000 user id: metric ki ginti nikaalo, user id ke saath aur bina.
Q21.3 `alarm` se dikhao: "3 mein se 2" aur "3 mein se 3" mein `[9, 0, 9, 9, 0, 9]` par kya farak hai?
Q21.4 `khatra` mein do niyam aur jodo: `PutBucketPolicy` mein `"Principal": "*"`, aur 5 minute mein 10 se zyada `AccessDenied` ek hi user ke.
Q21.5 DLQ par alarm ka poora `put_metric_alarm` likho: ek bhi message aaya to batao. Statistic aur missing data soch kar chuno.

## 22. Bedrock aur AI on AWS: kiraye ka dimaag

### Kahani
Library mein kai vidwaan baithe hain. Tum counter par sawaal dete ho, chunte ho kis vidwaan se poochna hai, jawab ke hisaab se paisa dete ho. Vidwaan ko ghar nahi rakhte. Counter par ek niyam hai: kuch sawaal allowed nahi (guardrail). Aur ek almari tumhari apni kitaabon ki, jahan se vidwaan padh kar batata hai (knowledge base).

### Matlab kya hai
Model, tool, agent, RAG ki samajh AI Agents book mein hai. Yahan sirf AWS ka darwaza.

- **Bedrock** = kai companies ke model ek AWS API se: Anthropic Claude, Amazon Nova, OpenAI, Meta aur aur. IAM se ijaazat, bill AWS mein.
- **Converse API** = sab model ke liye ek jaisa message format. **InvokeModel** = har model ka apna format.
- **Inference profile** = model ka pata jo region bhi batata hai: `global.` (kahin bhi), `us.`, `eu.`, `in.` (usi ilaake mein). Data kahan jata hai, yahan tay hota hai.
- **Knowledge Bases** = taiyaar RAG: S3 se docs, tukde, embedding, dhoondhna.
- **Guardrails** = andar-bahar ki chhanni: gande shabd, mana kiye topic, PII, prompt attack, bina saboot ka jawab.
- **AgentCore** = agent chalane ka samaan, jo bhi framework ho: Runtime (har session alag microVM), Gateway (tools), Memory, Identity, Policy, Observability.
- **Bedrock Agents**, ab naam **Agents Classic**: 30 July 2026 se naye customers ke liye band. Purana tutorial dekho to yaad rakhna. Naya kaam AgentCore ya apna code.
- **SageMaker AI** = apna model train aur host karna (ML book ke kaam ke liye).

### Code
Is computer par asli Bedrock nahi. `Stubber` se naatak: request ki **shakal** boto3 sach mein jaanchta hai, jawab hamara likha hua hai:

```python file=dimaag.py
import nakli
import boto3
from botocore.config import Config

MODEL = "global.anthropic.claude-opus-5"
br = boto3.client("bedrock-runtime", config=Config(
    read_timeout=120, connect_timeout=5,
    retries={"mode": "standard", "max_attempts": 3}))

def poocho(sawaal, system, model=MODEL, had=300, client=br, tools=None):
    kw = {"toolConfig": {"tools": tools}} if tools else {}
    r = client.converse(
        modelId=model, system=[{"text": system}],
        messages=[{"role": "user", "content": [{"text": sawaal}]}],
        inferenceConfig={"maxTokens": had}, **kw)
    m = r["output"]["message"]["content"]
    return {"text": "".join(b.get("text", "") for b in m),
            "tools": [b["toolUse"] for b in m if "toolUse" in b],
            "kyun_ruka": r["stopReason"], "usage": r["usage"]}

def naatak(content, stop="end_turn", andar=50, bahar=20):
    return {"output": {"message": {"role": "assistant",
                                   "content": content}},
            "stopReason": stop, "metrics": {"latencyMs": 1},
            "usage": {"inputTokens": andar, "outputTokens": bahar,
                      "totalTokens": andar + bahar}}
```

```python
from botocore.exceptions import ParamValidationError
from botocore.stub import Stubber
from dimaag import br, naatak, poocho

tool = {"toolSpec": {"name": "order_dekho", "description": "order dekho",
                     "inputSchema": {"json": {
                         "type": "object", "required": ["id"],
                         "properties": {"id": {"type": "string"}}}}}}
with Stubber(br) as s:
    s.add_response("converse", naatak([{"text": "Namaste!"}]))
    r = poocho("hi", "chhota jawab do")
    print(r["text"], r["usage"]["totalTokens"], r["kyun_ruka"])

    s.add_response("converse", naatak(
        [{"toolUse": {"toolUseId": "t1", "name": "order_dekho",
                      "input": {"id": "o9"}}}], stop="tool_use"))
    r = poocho("mera order o9 kahan hai", "madad karo", tools=[tool])
    print(r["kyun_ruka"], r["tools"][0]["name"], r["tools"][0]["input"])

try:
    br.converse(modelId="x", messages=[{"role": "user", "content": "hi"}])
except ParamValidationError as e:
    print("shakal galat:", str(e).splitlines()[1][:72])
```

IAM: sirf yeh model, koi aur nahi. `global.` profile ke liye docs **teen** pate maangte hain, ek bhi chhoota to `AccessDenied`:

```python
import json

def policy(account, region, model):
    a = "arn:aws:bedrock"
    return {"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow",
        "Action": ["bedrock:InvokeModel",
                   "bedrock:InvokeModelWithResponseStream"],
        "Resource": [
            f"{a}:{region}:{account}:inference-profile/global.{model}",
            f"{a}:{region}::foundation-model/{model}",
            f"{a}:::foundation-model/{model}"]}]}

p = policy("123456789012", "ap-south-1", "anthropic.claude-opus-5")
for r in p["Statement"][0]["Resource"]:
    print(r.removeprefix("arn:aws:"))
```

**Kharche ki lagaam.** Model bulane se **pehle** hisaab:

```python
# nakli daam: rupaye per 10 lakh token (andar, bahar)
DAAM = {"bada": (400, 2000), "chhota": (25, 100)}

def rupaye(model, andar, bahar):
    a, b = DAAM[model]
    return (andar * a + bahar * b) / 1_000_000

class Bajat:
    def __init__(self, roz):
        self.roz, self.gaya = roz, {}

    def bulao(self, user, model, andar, had):
        bura = rupaye(model, andar, had)          # sabse bura haal
        if self.gaya.get(user, 0) + bura > self.roz:
            return "aaj ki had poori"
        self.gaya[user] = self.gaya.get(user, 0) + bura
        return f"ok, zyada se zyada Rs {bura:.2f}"

b = Bajat(roz=5)
for _ in range(4):
    print(b.bulao("riya", "bada", andar=4000, had=500))
for m in DAAM:
    mahina = 30 * 10_000 * rupaye(m, 3000, 400)
    print(f"{m:<7} 10 hazaar sawaal roz: Rs {mahina:>8,.0f} mahina")
```

**RAG** ke do raaste. Apna (AI Agents book), ya Knowledge Base. Knowledge Base ki shakal, phir se naatak ke saath:

```python
import nakli
import boto3
from botocore.stub import Stubber

kb = boto3.client("bedrock-agent-runtime")
with Stubber(kb) as s:
    s.add_response("retrieve", {"retrievalResults": [{
        "content": {"text": "30 din mein wapas."}, "score": 0.8,
        "location": {"type": "S3", "s3Location": {
            "uri": "s3://kaagaz/customer/wapsi.md"}}}]})
    r = kb.retrieve(
        knowledgeBaseId="KB12345678",
        retrievalQuery={"text": "wapsi kitne din?"},
        retrievalConfiguration={"vectorSearchConfiguration": {
            "numberOfResults": 4,
            "filter": {"equals": {"key": "group",
                                  "value": "customer"}}}})
for x in r["retrievalResults"]:
    print(x["content"]["text"], "<-", x["location"]["s3Location"]["uri"])
```

### Line by line
- Khaali `"content": "hi"` boto3 ne rok diya: `content` list honi chahiye. Stubber ke saath bhi yeh jaanch asli hai.
- `stopReason` hamesha dekho: `end_turn` poora, `tool_use` tool chalao, `max_tokens` jawab **kata hua**.
- Tool ka naam aur `input` model ka **sujhaav** hai. Ijaazat tumhara code jaanchega, user login se aayega.
- `global.` profile: sawaal duniya ke kisi region mein ja sakta hai. Data India mein hi rakhna hai to docs mein model ke card par `in.` jaisa profile hai ya nahi, dekho.
- `maxTokens` ke bina ek lamba jawab, lamba bill. `Bajat` sabse bure haal ko pehle ghatata hai.
- Model access: naye models ab default chalu, IAM se rokna tumhara kaam. Kuch company ke model par pehli baar ek chhota form.
- Knowledge Base ka `filter` server par lagta hai: customer ko sirf `group=customer` wale tukde. Jawab ke saath **saboot** (`location`) dikhao.

**Cost traps:**

- **Khaali baitha vector store.** Knowledge Base ke peeche OpenSearch Serverless ka har ghante ka kam se kam bill hota hai, sawaal ek bhi na aaye. Chhote kaam ke liye **S3 Vectors** ya apna BM25/pgvector.
- **SageMaker endpoint** 24 ghante machine ka paisa. Notebook band karna bhoolna bhi. Serverless inference ya zero tak scale.
- **Provisioned throughput**: ghante ka paisa, chahe na bulao.
- **Agent ka chakkar**: ek sawaal, 30 model call. Rounds ki had (AI Agents book).
- AWS Budgets mein ab **AI cost budget** bhi hai jo minuton mein bata sakta hai aur nayi Bedrock request rok sakta hai. Bade kaam se pehle lagao.

Bulk kaam (raat ko 1 lakh review): **batch inference** dekho, aksar sasta. Baar-baar wahi lamba system prompt: **prompt caching**.

**Bedrock ya seedha company ka API?** Bedrock: bill, IAM, private network, audit sab AWS mein. Seedha: naye features pehle. Code mein apna `poocho` jaisa ek darwaza rakho, to badalna ek file ka kaam.

### Galti mat karna
- Guardrail ko poori suraksha samajhna. Woh andaaze se pakadta hai. Asli taala: tool ki ijaazat code mein (AI Agents book Chapter 100).
- Knowledge Base mein sab documents, bina group ke filter. Customer ko andar ka kaagaz mil jayega. Filter **server** lagaye, user nahi.
- Model id code mein jagah-jagah. Ek config mein. Model retire hote hain.
- Poora sawaal-jawab log karna. Usme log apna sab likh dete hain. **Model invocation logging** chalu karo to soch kar, chhoti retention ke saath.

### Yaad rakho
Ek darwaza, had pehle, model sirf sujhaav deta hai. Khaali baithe vector store aur endpoint ka bill dekho.

### Practice
Q22.1 Kya loge: (a) 500 PDF par sawaal-jawab, team chhoti, (b) apna churn model har raat, (c) agent jo 2 ghante chale aur 10 tool bulaye, (d) 1 lakh review ka mood raat bhar mein.
Q22.2 `poocho` mein `max_tokens` par ruke to ek baar double had ke saath phir poochho. Stubber se test karo.
Q22.3 Bade model se pehle chhota model: chhota "pata nahi" bole tabhi bada. 80% chhote se nipte to mahine ka kharcha nikaalo (upar ke nakli daam).
Q22.4 Guardrail ne Riya ka asli order number PII samajh kar chhupa diya. Kya karoge?
Q22.5 Mahine ke ant mein Bedrock ka bill 6 guna. Kram se paanch cheezein jo dekhoge.

## Revision Test 5

R5.1 Execution role mein S3 ki ijaazat di, code mein phir bhi `AccessDenied`. Kyun?
R5.2 `minimumHealthyPercent 100, maximumPercent 100` se deploy kyun atakta hai?
R5.3 Do log ek saath `terraform apply`. Kya bachata hai? Woh cheez atak jaye to?
R5.4 `repo:dukaan/chai:*` trust mein kya khatra hai?
R5.5 Alarm chup hai, app band hai. Kaise hua, kaise bachoge?
R5.6 CloudWatch ka bill achanak bada. Do sabse aam kaaran.
R5.7 Task definition ke liye 12 line ka Python: purane aur naye revision mein kya badla, sirf farq dikhao.
R5.8 AI app ke liye raat ko "khaali baitha" bill: teen cheezein jo sawaal na aane par bhi paisa leti hain.

## Project 5: Code se Dukaan

**Goal:** Chai API ka poora infra Terraform se: module, state S3 mein, alarm, aur pipeline jo bina key ke deploy kare. Upar se ek **policeman** jo plan padh kar galat cheez rok de.

**Kaise dikhega:**

```text
terraform validate            -> Success
policeman plan.json           -> 3 galat: khula bucket, bina retention, taara
theek karke                   -> 0 galat
apply                         -> N cheezein
dobara plan                   -> No changes
destroy                       -> sab saaf
actionlint                    -> theek
```

**Niyam:**

- Ek module `api`: Lambda, role, log group, table, 5xx alarm.
- Koi policy mein akela `*` resource nahi.
- Har log group par retention, har bucket par public block, har cheez par `project` tag.
- PR par sirf plan, `main` par apply, alag role.
- Policeman `terraform show -json` padhta hai, text nahi.

**Steps:**

1. `modules/api` likho, ek Lambda ke saath.
2. State bucket banao, `init`, `validate`, `plan -out`.
3. `policeman.py`: resource changes par niyam.
4. Jaan-boojh kar bigaado, laal dekho, theek karo.
5. `apply`, dobara `plan`, `destroy`.
6. `infra.yml` workflow, actionlint.

**Extra challenge:** Policeman ek aur niyam seekhe: plan mein `delete` hai aur cheez table ya bucket hai to mana.
