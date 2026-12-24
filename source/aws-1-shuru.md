## Is book ko kaise padhein

Yeh book tumhari app ko duniya tak pahunchana sikhati hai. Pehle **Python book** padh lo. **FastAPI** aur **Databases** book padhi ho to aur aasaan lagega. Git, Docker, CI/CD, Kubernetes aur Terraform ki neev **DevOps book** mein hai. Yahan jab uski zaroorat padegi, chapter ka number likha milega.

**Har chapter ka tareeka wahi hai:** kahani, matlab, code, line by line, galti, practice. Har sawaal ke neeche hint hai. Pehle khud socho, phir hint, solution sabse aakhir mein.

**Sabse zaroori baat: yahan ka AWS nakli hai.** Is book ka har output ek **nakli AWS** se aaya hai jo isi computer par chalta hai. Uska naam **moto** hai. Woh asli AWS ki tarah jawab deta hai, isliye wahi commands aur wahi code seekhte ho, bina account, bina card, bina bill.

**Asli account mein paisa lagta hai.** Ek server band karna bhool gaye to bill chalta rehta hai. Isliye niyam:

- Pehle poori book nakli AWS par karo. Asli account zaroori nahi hai.
- Asli account kholna ho to pehle **Chapter 2** poora karo: MFA, budget, alarm.
- Jo banaya, use usi din mitao. Har part mein "Safai" ka hissa hai.
- Is book mein daam sirf **example number** hain, samajhne ke liye. Asli daam badalte rehte hain aur region par nirbhar hain. Hamesha service ke pricing page par dekho.

**Nakli AWS kya theek karta hai, kya nahi:**

| Cheez | Nakli AWS mein |
|---|---|
| S3, DynamoDB, SQS, SNS, Secrets | kaafi asli jaisa, output par bharosa kar sakte ho |
| IAM ki ijaazat | band rehti hai, hum use khud chalu karte hain. Adhoori hai |
| EC2, VPC, Load Balancer, ECS | sirf kagaz par bante hain. Koi asli server ya network nahi |
| CloudFront, Route 53, Cognito ki screen | setting yaad rakhta hai, website nahi kholta |
| Lambda | code chalane ko Docker chahiye. Hum handler ko seedha Python se chalate hain |
| Bedrock ke jawab | asli model nahi hai. Wahan hum saaf likhenge |

Jo cheez yahan chal nahi sakti, uska code dikhega par output nahi. Wahan likha hoga ki chalaya nahi gaya.

**Install karo:**

```sh norun
python -m venv venv
source venv/bin/activate
pip install boto3 "moto[all,server]" pytest requests
# Part 3 se aage: PostgreSQL, Redis, token aur trace ke liye
pip install "psycopg[binary,pool]" redis "pyjwt[crypto]" opentelemetry-sdk
```

`aws` command (AWS CLI version 2) alag se aati hai. Apne computer ka tareeka `docs.aws.amazon.com/cli` par dekho.

**Nakli AWS chalu karne wali file.** Apne folder mein yeh do files rakho. Har chapter inhe use karta hai:

```python lib=nakli.py
"""Nakli AWS (moto) isi computer par. Isse sabse pehle import karo."""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

YAHAN = Path(__file__).resolve().parent
PATA = YAHAN / ".nakli-pata"              # chalte server ka pata

def zinda():
    try:
        port = int(PATA.read_text().rsplit(":", 1)[1])
        socket.create_connection(("127.0.0.1", port), 1).close()
        return True
    except (OSError, IndexError, ValueError):
        return False

def server():                             # alag process mein chalta hai
    for sakhti in ("MOTO_IAM_LOAD_MANAGED_POLICIES",
                   "MOTO_EC2_ENABLE_INSTANCE_TYPE_VALIDATION"):
        os.environ[sakhti] = "true"       # thoda aur asli jaisa
    from moto.moto_api._internal import mock_random
    from moto.server import ThreadedMotoServer
    s = ThreadedMotoServer("127.0.0.1", port=0, verbose=False)
    s.start()
    mock_random.seed(42)                  # har baar wahi id bane
    PATA.write_text(f"http://localhost:{s.get_host_and_port()[1]}")
    while PATA.exists():                  # file hati to server band
        time.sleep(0.5)
    os._exit(0)

def chalu():
    if not zinda():
        PATA.unlink(missing_ok=True)
        subprocess.Popen(
            [sys.executable, str(YAHAN / "nakli.py"), "server"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True)
        while not zinda():
            time.sleep(0.1)
    for naam in [n for n in os.environ if n.startswith("AWS_")]:
        del os.environ[naam]              # asli chaabi yahan na chale
    env = {"AWS_ENDPOINT_URL": PATA.read_text(),
           "AWS_ACCESS_KEY_ID": "nakli",
           "AWS_SECRET_ACCESS_KEY": "nakli",
           "AWS_DEFAULT_REGION": "ap-south-1",
           "AWS_CONFIG_FILE": str(YAHAN / "nakli-config"),
           "AWS_SHARED_CREDENTIALS_FILE": str(YAHAN / "nakli-chaabi"),
           "AWS_EC2_METADATA_DISABLED": "true", "AWS_PAGER": ""}
    # sirf jis computer par yeh book bani, wahan ke auzaar
    ghar = Path(sys.prefix).parent
    if (ghar / "aws-cli").is_dir():
        rc = YAHAN / ".tfrc"
        rc.write_text(f'plugin_cache_dir = "{ghar}/tfcache"\n'
                      'provider_installation {\n  filesystem_mirror {\n'
                      f'    path = "{ghar}/tfmirror"\n  }}\n}}\n')
        env["TF_CLI_CONFIG_FILE"] = str(rc)
        env["PATH"] = ":".join([f"{sys.prefix}/bin", f"{ghar}/aws-cli",
                                os.environ["PATH"]])
    os.environ.update(env)
    return env

def pehredaar(on=True):
    """IAM ki jaanch chalu ya band karo (sirf nakli AWS mein)."""
    n = b"0" if on else b"1000000000"
    urlopen(Request(os.environ["AWS_ENDPOINT_URL"]
                    + "/moto-api/reset-auth", data=n, method="POST",
                    headers={"Content-Type": "text/plain"})).close()

if sys.argv[1:] == ["server"]:
    server()
elif sys.argv[1:] == ["band"]:
    PATA.unlink(missing_ok=True)
else:
    ENV = chalu()
    if sys.argv[1:] == ["env"]:
        for k, v in ENV.items():
            print(f"export {k}='{v}'")
```

```sh lib=nakli.sh
# har naye terminal mein:  . ./nakli.sh
eval "$(python nakli.py env)"
```

Is file ko abhi poora samajhna zaroori nahi. Teen baatein yaad rakho:

- Python code mein pehli line `import nakli`. Terminal mein pehli line `. ./nakli.sh` (shuru ka bindu bhi likhna hai).
- Dono nakli chaabi lagate hain aur pata `localhost` ka dete hain. Isliye command galti se bhi asli AWS tak nahi jaati.
- `python nakli.py band` likho to nakli AWS band, aur usme banayi har cheez gayab.

Pehli jaanch:

```vsh
. ./nakli.sh
aws sts get-caller-identity
```

`sts get-caller-identity` poochhta hai "main kaun hoon?". `123456789012` moto ka nakli account number hai. Jis din yahan tumhara asli number dikhe, ruk jao: tum asli AWS par ho.

## Study Plan: tick lagate jao

{{TICKS}}

# Part 1: Shuruaat

## 1. Cloud kya hai: kiraye ka tent house

### Kahani
Dadi ke ghar shaadi hai. 500 log aayenge, ek din ke liye. Kya Dadi 500 kursiyan khareedegi? Nahi. Tent house se kiraye par lega, agle din wapas. Tent house kursi sambhalta hai, toote to badalta hai. Par kursi par kaun baithega aur gehne kahan rakhe hain, yeh ghar walon ka kaam hai. **Cloud** computer ka tent house hai.

### Matlab kya hai
- **Cloud** = kisi aur ke computer, internet se, kiraye par. **AWS** (Amazon Web Services) aisi sabse badi companiyon mein se ek hai.
- **Pay as you go** = jitna chalaya utna bill. Aaj 1 server, kal 100, parso phir 1.
- **Region** = duniya ki ek jagah jahan AWS ke data center hain. Mumbai ka naam `ap-south-1`, Hyderabad ka `ap-south-2`.
- **Availability Zone (AZ)** = region ke andar ek ya zyada alag data center, apni bijli aur network ke saath. Ek region ke AZ ek doosre se kai kilometer door hote hain, par 100 km ke andar. Ek mein aag lage to doosra chalta rahe.
- **Edge location** = chhoti chowki, kai sheheron mein, jo user ke paas files rakhti hai. CloudFront inhi se chalta hai (Chapter 8).
- **Shared responsibility** = zimmedari bati hui hai. AWS **cloud ki** suraksha karta hai (building, taar, machine). Tum **cloud ke andar** ki (data, ijaazat, password, server ke updates).

Teen level ka kiraya:

| | Kya milta hai | Tum kya sambhalo | AWS mein |
|---|---|---|---|
| **IaaS** (Infrastructure) | khaali machine | OS, updates, app, data | EC2 |
| **PaaS** (Platform) | taiyaar chulha | sirf app aur data | RDS, Lambda, Elastic Beanstalk |
| **SaaS** (Software) | bana hua khaana | sirf use karo | Gmail, Slack jaisi app |

Lambda ko log **FaaS** (function as a service) bhi kehte hain. Naam se zyada zaroori sawaal: "raat ko 2 baje toota to kaun jaagega?"

Doosre cloud mein wahi cheezein, alag naam:

| Kaam | AWS | Azure | Google Cloud |
|---|---|---|---|
| Server | EC2 | Virtual Machines | Compute Engine |
| Files | S3 | Blob Storage | Cloud Storage |
| Function | Lambda | Functions | Cloud Run functions |
| SQL database | RDS | Azure SQL, Database for PostgreSQL | Cloud SQL |
| NoSQL | DynamoDB | Cosmos DB | Firestore, Bigtable |
| Container | ECS Fargate | Container Apps | Cloud Run |
| Kubernetes | EKS | AKS | GKE |
| Network | VPC | Virtual Network | VPC |
| Nazar | CloudWatch | Monitor | Cloud Monitoring |

Ek seekh lo to doosra jaldi aa jata hai. Bilkul barabar nahi hain, par sawaal wahi hain.

### Code
Khareedna ya kiraya? Ek dukaan ki website par din mein kam, shaam ko zyada log. Daam **nakli** hain:

```python
import math

# har ghante kitni requests (hazaar mein), raat 12 se
log = [1, 1, 1, 1, 1, 2, 4, 6, 8, 9, 9, 10,
       10, 9, 9, 10, 14, 22, 38, 40, 30, 16, 6, 2]
EK_SERVER = 5          # itni hazaar requests ek ghante mein
KIRAYA = 4             # nakli: rupaye, ek server ek ghanta

zaroorat = [max(1, math.ceil(n / EK_SERVER)) for n in log]
hamesha = max(zaroorat) * 24 * KIRAYA
jitna = sum(zaroorat) * KIRAYA

print("server har ghante:", zaroorat)
print("sabse zyada bheed ke hisaab se:", hamesha, "rupaye")
print("jitni zaroorat utna:", jitna, "rupaye")
print(f"bachat: {1 - jitna / hamesha:.0%}")
```

Region ke AZ dekho. `--query` jawab mein se sirf kaam ki cheez nikaalta hai:

```vsh
. ./nakli.sh
aws ec2 describe-availability-zones --output text \
  --query 'AvailabilityZones[].[ZoneName, ZoneId, State]'
```

AWS mein har cheez ka ek poora pata hota hai, **ARN** (Amazon Resource Name). Policy aur logs mein yahi dikhega:

```python
def arn_kholo(arn):
    _, partition, service, region, account, cheez = arn.split(":", 5)
    return service, region or "(global)", account or "-", cheez

for a in ["arn:aws:s3:::riya-photos/chhutti/1.jpg",
          "arn:aws:iam::123456789012:role/dukaan-app",
          "arn:aws:lambda:ap-south-1:123456789012:function:bill"]:
    print(*arn_kholo(a), sep=" | ")
```

### Line by line
- Raat ko 1 server, shaam ko 8. Khareedte to 8 hamesha rakhne padte. Kiraye par 192 ki jagah sirf 62 server-ghante lage.
- Yeh hisaab tabhi sach hai jab tum server **sach mein ghatao**. Chapter 7 mein yeh apne aap hota hai. 24 ghante barabar chalne wala kaam ho to kiraya hamesha sasta nahi hota.
- `ap-south-1a` naam hai, `aps1-az1` asli id. Do alag account mein `1a` alag building ho sakti hai, par id sabke liye same hai.
- S3 aur IAM ke ARN mein region khaali hai. IAM poore account ka hota hai. S3 bucket ka region hota hai par ARN mein likha nahi jata.

**Region kaise chuno?** Kram se poochho:

1. Kanoon ya grahak bolta hai ki data isi desh mein rahe?
2. User kahan hain? Paas wala region tez jawab dega.
3. Jo service chahiye, us region mein hai? Nayi service har jagah turant nahi aati.
4. Daam. Har region ka alag hota hai.

### Galti mat karna
- "Cloud par hai to safe hai" sochna. Building safe hai. Khula chhoda hua database tumhari galti hai, aur zyada-tar leak aise hi hote hain.
- Sab kuch ek AZ mein rakhna. Kam se kam do AZ, production ke liye yeh pehla niyam hai.
- Console mein galat region khula hona. Server banaya Mumbai mein, dhoondh rahe ho Virginia mein. "Mera server gayab" ka sabse aam kaaran. Aur bill dono jagah ka aata hai.

### Yaad rakho
Cloud = kiraya. Building unki, taala tumhara. Region shehar hai, AZ alag building.

### Practice
Q1.1 Kaun zimmedar, AWS ya tum: (a) data center ka taala, (b) EC2 ke andar Linux update, (c) RDS ke andar database software ka patch, (d) S3 bucket ko public karna, (e) kharab hard disk badalna.
Q1.2 IaaS, PaaS ya SaaS: Google Docs, EC2, RDS, Gmail, Lambda.
Q1.3 Code mein `log` ko 24 ghante barabar 40 kar do. Bachat kitni? Isse kya seekha?
Q1.4 Ek function likho jo do ARN le aur bataye ki dono same region mein hain ya nahi. Khaali region ko bhi sambhalo.
Q1.5 Hospital ki app hai, mareez Jaipur mein hain. Region chunne ke 3 kaaran kram se likho.

## 2. Account ko surakshit kholo: pehle taala, phir dukaan

### Kahani
Riya ne nayi dukaan ki chaabi li. Ek chaabi aisi hai jo sab kholti hai: galla, godown, kaagaz. Papa bole: "Yeh chaabi bank ke locker mein. Roz ke liye alag chaabi." Phir bijli ka meter dekha aur likh diya: "500 se upar jaye to mujhe phone karna". Maal baad mein aaya. AWS account mein bhi pehla din taale aur meter ka hai.

### Matlab kya hai
- **Root user** = jis email se account khola. Uske paas sab ki ijaazat hai, use roka nahi ja sakta. Roz ke kaam mein **kabhi nahi**.
- **MFA** (multi-factor authentication) = password ke alawa doosri cheez: **passkey**, security key, ya phone app ka 6 ank ka number. Passkey aur security key phishing se behtar bachate hain. AWS ab har root user se MFA maangta hai, pehli login koshish ke 14 din ke andar.
- **IAM Identity Center** = logon ke login ka ek darwaza. Yahan se aane wale ko thodi der ki chaabi milti hai, jo khud khatam ho jaati hai. Team ke logon ke liye AWS yahi kehta hai.
- **AWS Budgets** = "is mahine 5 dollar se upar jaye to email karo". Sirf khabar deta hai, kharcha nahi rokta. (Khaas "action" wale budget kuch rok sakte hain.)
- **Billing alarm** = CloudWatch ka alarm jo ab tak ke bill (`EstimatedCharges`) ko dekhta hai. Iska data sirf `us-east-1` region mein hota hai.
- **Tag** = cheez par chipki parchi: `project=dukaan`, `malik=riya`. Bina parchi bill mein pata nahi chalta kiska kharcha hai.

**Free tier (December 2026 mein docs kya kehte hain):**

| | Free plan | Paid plan |
|---|---|---|
| Shuru ka credit | 100 dollar, kaam karke 100 aur tak | wahi |
| Kab tak | 6 mahine ya credit khatam, jo pehle ho | chalta rehta hai |
| Bill | nahi aata | credit ke baad aata hai |
| Khatam hone par | account band. 90 din mein upgrade na kiya to data mit jata hai | band nahi hota |

Purane blog "12 mahine free" bolte hain. Woh purana niyam tha. Aaj ka niyam `aws.amazon.com/free` par dekho, kyunki yeh phir badal sakta hai.

### Code
Yeh kaam asli account mein **console** (website) se hote hain. Kram yaad rakho:

```text
PEHLA DIN
 1. Root email ka password lamba, anokha. Root par MFA (do alag device).
 2. Root ki access key? Banani hi nahi. Bani ho to mitao.
 3. Account ka phone aur doosra (alternate) contact email sahi karo.
 4. Budget: chhota number, email ke saath. Actual aur forecast dono.
 5. Billing alerts chalu karo, phir us-east-1 mein alarm.
 6. IAM Identity Center mein apna roz ka user, MFA ke saath.
 7. Root se logout. Agli baar sirf un kaamon ke liye jo sirf root kare.
```

Budget CLI se bhi ban sakta hai. Do files, ek command:

```json file=budget.json
{
  "BudgetName": "mahine-ki-had",
  "BudgetLimit": {"Amount": "5", "Unit": "USD"},
  "TimeUnit": "MONTHLY",
  "BudgetType": "COST"
}
```

```json file=khabar.json
[
  {"Notification": {"NotificationType": "ACTUAL",
     "ComparisonOperator": "GREATER_THAN", "Threshold": 80},
   "Subscribers": [{"SubscriptionType": "EMAIL",
     "Address": "riya@example.com"}]},
  {"Notification": {"NotificationType": "FORECASTED",
     "ComparisonOperator": "GREATER_THAN", "Threshold": 100},
   "Subscribers": [{"SubscriptionType": "EMAIL",
     "Address": "riya@example.com"}]}
]
```

```vsh
. ./nakli.sh
aws budgets create-budget --account-id 123456789012 \
  --budget file://budget.json \
  --notifications-with-subscribers file://khabar.json
aws budgets describe-budgets --account-id 123456789012 --output text \
  --query 'Budgets[].[BudgetName, BudgetLimit.Amount, TimeUnit]'
```

Ab billing alarm. Pehle ek SNS topic (khabar ka dabba, Chapter 15), phir alarm. Region par dhyan do:

```vsh
. ./nakli.sh
export AWS_DEFAULT_REGION=us-east-1
aws sns create-topic --name bill-ki-khabar --output text
aws cloudwatch put-metric-alarm --alarm-name bill-5-dollar \
  --namespace AWS/Billing --metric-name EstimatedCharges \
  --dimensions Name=Currency,Value=USD --statistic Maximum \
  --period 21600 --evaluation-periods 1 --threshold 5 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:us-east-1:123456789012:bill-ki-khabar
aws cloudwatch describe-alarms --output text \
  --query 'MetricAlarms[].[AlarmName, Threshold, StateValue]'
```

Tag bhoolne walon ko pakdo. Yeh script har bucket ki parchi dekhti hai:

```python
import nakli
import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3")
MUMBAI = {"LocationConstraint": "ap-south-1"}
for naam in ("riya-bill", "riya-photo", "kiska-hai-yeh"):
    s3.create_bucket(Bucket=naam, CreateBucketConfiguration=MUMBAI)
for naam in ("riya-bill", "riya-photo"):
    s3.put_bucket_tagging(Bucket=naam, Tagging={"TagSet": [
        {"Key": "project", "Value": "dukaan"},
        {"Key": "malik", "Value": "riya"}]})

ZAROORI = {"project", "malik"}
for b in s3.list_buckets()["Buckets"]:
    try:
        tags = s3.get_bucket_tagging(Bucket=b["Name"])["TagSet"]
    except ClientError as e:
        if e.response["Error"]["Code"] != "NoSuchTagSet":
            raise
        tags = []
    kami = ZAROORI - {t["Key"] for t in tags}
    print(b["Name"], "ok" if not kami else f"kami: {sorted(kami)}")
```

### Line by line
- `create-budget` ne kuch print nahi kiya. CLI mein chup rehna aksar "ho gaya" hai. Isliye turant `describe` karke dekha.
- 80% **actual** = sach mein kharch hua. 100% **forecasted** = isi raftaar se mahine ke ant tak itna hoga. Doosra pehle chetata hai.
- Budget ka data din mein teen baar tak hi badalta hai. Raat ko khula chhoda bada server subah tak kaafi bill bana chuka hoga. Budget bachaav nahi, ghanti hai.
- Moto ne turant `OK` bol diya, jabki use koi bill mila hi nahi. Asli CloudWatch mein naya alarm pehle `INSUFFICIENT_DATA` hota hai (abhi number nahi aaya), phir `OK`, aur had paar ho to `ALARM`.
- Asli SNS mein email jodne ke baad email mein aaye link ko **confirm** karna padta hai. Nahi kiya to alarm bajega, khabar nahi aayegi.
- Console mein tag ko **cost allocation tag** banana padta hai, tabhi bill mein us naam se baantega.

**Roz ka login.** Akele seekh rahe ho to nayi CLI mein `aws login` hai: browser khulta hai, aur computer ko thodi der ki chaabi milti hai. Company mein aam taur par Identity Center: `aws configure sso`, phir `aws sso login`. Dono mein lambi umar wali chaabi computer par nahi rehti. Yeh dono asli account maangte hain, isliye yahan nahi chalaye.

```sh norun
aws login --profile seekhna
aws sts get-caller-identity --profile seekhna
```

### Galti mat karna
- "Card nahi katega, free tier hai." Paid plan mein free had ke upar har cheez ka bill banta hai, aur kai services ki free had hai hi nahi.
- Ek hi MFA device. Phone gum hua to account wapas lena lamba kaam hai. Do rakho.
- Root ki access key banana. AWS khud mana karta hai.
- Practice ke baad cheezein chhod dena. **Bill ke chor**: chalta EC2, NAT Gateway, load balancer, RDS, bina juda public IP, purane snapshot.

**Safai ka niyam:** har practice ki cheez par `project=practice` ka tag. Din ke ant mein us tag se dhoondo aur sab mitao. Terraform se banaya ho to `terraform destroy` (Chapter 19). Agle din Billing page dekho.

### Yaad rakho
Root ko taala, roz ka alag login, budget pehle, cheezein baad mein. Budget bill rokta nahi, sirf batata hai.

### Practice
Q2.1 Budget 5 dollar ka hai. Kal 40 dollar kharch ho gaye. Kya AWS ne server band kiye? Kyun?
Q2.2 `khabar.json` jaisi list Python se banao: 50, 80 aur 100 percent actual par email. Budget banao aur moto se `describe_notifications_for_budget` karke gino.
Q2.3 Tumhari team mein 4 log hain. Sab root ka password baant rahe hain. Teen khatre likho aur sahi tareeka batao.
Q2.4 Tag wali script mein ek `safai` function jodo jo `project=practice` wale khaali buckets mita de.
Q2.5 Free plan aur paid plan: tumne project chalu rakhna hai jo 8 mahine chalega. Kya dhyan rakhoge?

## 3. IAM: kaun kya kar sakta hai

### Kahani
School mein ID card hain. Riya student hai, library ja sakti hai, staff room nahi. Sports day par use ek din ka "volunteer" badge mila: usse maidaan ka store khulta hai, shaam ko badge wapas. Aur ek board laga hai: "Lab mein khaana **mana** hai". Yeh sab par lagta hai, chahe badge koi bhi ho. IAM mein card = user, badge = role, board = Deny.

### Matlab kya hai
- **IAM** (Identity and Access Management) = AWS mein har request par poochhta hai "yeh kaun hai, aur kya use ijaazat hai?"
- **User** = lambi umar ki pehchaan, ek insaan ya program ki. Naye kaam mein kam use karo.
- **Group** = users ka jhund. Policy group ko do, sabko mil gayi.
- **Role** = badge. Iska apna password nahi hota. Koi ise thodi der ke liye pehenta hai: insaan, Lambda, EC2 ya GitHub. Is kaam ko **assume role** kehte hain, aur badle mein **STS** thodi der ki chaabi deta hai.
- **Policy** = JSON mein likhe niyam. **Statement** ke hisse: `Effect` (Allow/Deny), `Action` (kya), `Resource` (kis par), `Condition` (kab).
- **Trust policy** = role par lagi alag policy: "yeh badge kaun pehen sakta hai". **Principal** = woh kaun.
- **Access key** = lambi chaabi (id + secret). Leak hui to jab tak band na karo, chalti rahegi.
- **Least privilege** = sirf utni ijaazat jitni kaam ko chahiye.

**Faisla kaise hota hai (evaluation logic):**

1. Shuru mein sab **mana** hai (implicit deny).
2. Kahin bhi `Deny` mila to **mana**. Koi Allow use nahi hara sakta (explicit deny).
3. `Allow` mila to haan.
4. Kuch nahi mila to mana.

Upar aur bhi deewarein ho sakti hain, jo sirf had lagati hain, khud ijaazat nahi deti: **SCP** aur **RCP** (poori company ke accounts par), **permissions boundary** (ek user ya role par), session policy. Aur cheez par lagi **resource policy** (S3 bucket policy) bhi gini jati hai. Do alag account ke beech **dono** taraf se haan chahiye.

### Code
Pehle dimaag khud banao. Yeh chhota roop hai, Condition ke bina:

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

PHOTO = "arn:aws:s3:::riya-photos"
padhna = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Allow", "Action": "s3:GetObject",
     "Resource": f"{PHOTO}/*"}]}
sab = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Allow", "Action": "s3:*", "Resource": "*"}]}
mitana_mana = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Deny", "Action": "s3:Delete*", "Resource": "*"}]}

tests = [([padhna], "s3:GetObject", f"{PHOTO}/1.jpg"),
         ([padhna], "s3:PutObject", f"{PHOTO}/1.jpg"),
         ([padhna], "s3:ListBucket", PHOTO),
         ([sab, mitana_mana], "s3:PutObject", f"{PHOTO}/1.jpg"),
         ([sab, mitana_mana], "s3:DeleteObject", f"{PHOTO}/1.jpg")]
for policies, action, res in tests:
    print(f"{action:<16}{faisla(policies, action, res)}")
```

Ab asli IAM API. Policy ki files:

```json file=padhna.json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "PhotoPadho", "Effect": "Allow",
     "Action": "s3:GetObject",
     "Resource": "arn:aws:s3:::riya-photos/*"},
    {"Sid": "BadgePehno", "Effect": "Allow",
     "Action": "sts:AssumeRole",
     "Resource": "arn:aws:iam::123456789012:role/photo-likhne-wala"}
  ]
}
```

```json file=likhna.json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "PhotoLikho", "Effect": "Allow",
     "Action": ["s3:GetObject", "s3:PutObject"],
     "Resource": "arn:aws:s3:::riya-photos/*"},
    {"Sid": "PuraneMatChhedo", "Effect": "Deny",
     "Action": "s3:*",
     "Resource": "arn:aws:s3:::riya-photos/purane/*"}
  ]
}
```

```json file=trust.json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow",
     "Principal": {"AWS": "arn:aws:iam::123456789012:user/aman"},
     "Action": "sts:AssumeRole"}
  ]
}
```

```vsh
. ./nakli.sh
aws s3 mb s3://riya-photos
echo "photo" | aws s3 cp - s3://riya-photos/1.txt
aws iam create-group --group-name photo-dekhne-wale > /dev/null
aws iam put-group-policy --group-name photo-dekhne-wale \
  --policy-name padhna --policy-document file://padhna.json
aws iam create-user --user-name aman > /dev/null
aws iam add-user-to-group --group-name photo-dekhne-wale --user-name aman
aws iam create-role --role-name photo-likhne-wala \
  --assume-role-policy-document file://trust.json \
  --query Role.Arn --output text
aws iam put-role-policy --role-name photo-likhne-wala \
  --policy-name likhna --policy-document file://likhna.json
```

Ab `pehredaar()` se IAM ki jaanch chalu karke Aman bankar dekhte hain:

```python
import nakli
import boto3
from botocore.exceptions import ClientError

def bano(chaabi):                         # us pehchaan ka S3 aur STS
    s = boto3.Session(chaabi["AccessKeyId"], chaabi["SecretAccessKey"],
                      chaabi.get("SessionToken"))
    return s.client("s3"), s.client("sts")

def koshish(kaam, f, **kw):
    try:
        f(Bucket="riya-photos", **kw)
        print(f"  {kaam:<22} haan")
    except ClientError as e:
        print(f"  {kaam:<22} {e.response['Error']['Code']}")

key = boto3.client("iam").create_access_key(UserName="aman")["AccessKey"]
nakli.pehredaar()

s3, sts = bano(key)
print(sts.get_caller_identity()["Arn"])
koshish("padho 1.txt", s3.get_object, Key="1.txt")
koshish("likho 2.txt", s3.put_object, Key="2.txt", Body=b"naya")

badge = sts.assume_role(
    RoleArn="arn:aws:iam::123456789012:role/photo-likhne-wala",
    RoleSessionName="aman-kaam", DurationSeconds=900)["Credentials"]
s3, sts = bano(badge)
print(sts.get_caller_identity()["Arn"])
koshish("likho 2.txt", s3.put_object, Key="2.txt", Body=b"naya")
koshish("likho purane/3.txt", s3.put_object, Key="purane/3.txt", Body=b"x")
koshish("mitao 1.txt", s3.delete_object, Key="1.txt")

nakli.pehredaar(False)
```

### Line by line
- Hamare chhote dimaag mein `s3:ListBucket` mana hua. `ListBucket` **bucket** par lagta hai (`riya-photos`), `GetObject` **object** par (`riya-photos/*`). Asli kaam mein yeh sabse aam `AccessDenied` hai: dono Resource alag likhne padte hain.
- `s3:*` ke saath bhi delete mana, kyunki saaf Deny jeetta hai.
- Aman khud nahi likh saka. Badge pehenne ke baad likh saka. ARN mein `assumed-role/photo-likhne-wala/aman-kaam` aaya. Session ka naam isliye achha rakho: logs mein pata chale kaun tha.
- Badge pehenne ke liye **dono** likhe hain: role ki trust policy mein Aman, aur Aman ki policy mein `sts:AssumeRole`. Ek hi account mein trust policy Aman ka naam saaf le to wahi kaafi hota hai, par do account ho to dono zaroori hain.
- `mitao` mana, kyunki role mein `DeleteObject` likha hi nahi.
- Badge ke saath `SessionToken` aaya aur 900 second (15 minute) baad bekaar. Chori hua to bhi nuksaan thodi der ka.
- Moto ki IAM jaanch adhoori hai: jaise SCP, boundary aur zyada-tar Condition woh nahi samajhta. Isliye test hara hone ka matlab "asli mein bhi pakka" nahi. Asli mein **IAM Access Analyzer** aur **policy simulator** use karo.

**Condition** se aur tang karo. Yeh trust policy sirf MFA kiye hue insaan ko badge deti hai (moto ise nahi jaanchta, isliye output nahi):

```json norun
{"Effect": "Allow",
 "Principal": {"AWS": "arn:aws:iam::123456789012:user/aman"},
 "Action": "sts:AssumeRole",
 "Condition": {"Bool": {"aws:MultiFactorAuthPresent": "true"}}}
```

**Kisko kya dein?**

| Kaun | Kya |
|---|---|
| Insaan | Identity Center, ya `aws login`. Thodi der ki chaabi |
| Lambda, EC2, ECS | **role**. SDK chaabi khud dhoondh leta hai |
| GitHub Actions | role, OIDC se (Chapter 20) |
| Doosri company | role, trust policy mein unka account aur `ExternalId` |
| Purana program jo role nahi samajhta | access key, tang policy, baar-baar badlo |

### Galti mat karna
- **Access key code ya Git mein.** Bots GitHub par nayi keys minuton mein dhoondh lete hain aur tumhare paise se machine chalate hain. Leak hui to: pehle key **deactivate**, phir nayi do, phir CloudTrail mein dekho kya hua (Chapter 21). Git se line hatana kaafi nahi, history mein rehti hai (DevOps book Chapter 8).
- Kaam nahi chala to `"Action": "*", "Resource": "*"`. Yeh taala tod kar "ab khul gaya" kehna hai. Error message padho: usme action ka naam likha hota hai.
- `iam:PassRole` khule haath dena. Isse koi apni Lambda ko bada role de kar khud admin ban sakta hai. Hamesha kis role par, yeh likho.
- `"Version": "2012-10-17"` ko aaj ki tareekh se badalna. Yeh policy bhasha ka version hai, tareekh nahi.

### Yaad rakho
Sab mana, jab tak koi haan na kahe. Ek Deny sab haan ko hara deta hai. Insaan aur program dono ko role, lambi chaabi nahi.

### Practice
Q3.1 Policy likho: `dukaan-bill` bucket ki files padh sake aur list dekh sake, aur kuch nahi. `faisla` se 4 case jaancho.
Q3.2 Ek user ke paas `AdministratorAccess` hai, par SCP mein `ec2:*` par Deny hai. EC2 bana payega?
Q3.3 Ek function `khatarnaak(policy)` likho jo `Allow` ke saath `Action` ya `Resource` mein akela `*` pakde.
Q3.4 Lambda ko DynamoDB ki `orders` table mein sirf likhna hai. Trust policy ka Principal kya hoga, aur permission policy ka Action?
Q3.5 `faisla` mein `NotAction` ka saath jodo. `Deny NotAction iam:*` ka matlab apne shabdon mein bhi likho.

## 4. CLI aur boto3: AWS se baat karna

### Kahani
Aman roz mandi jaata hai. Bada order 10 bori ka hota hai, dukaandaar ek baar mein 3 deta hai: "yeh lo, baaki ke liye yeh parchi dikhana". Kabhi dukaan band to Aman 1 minute ruk kar phir jaata hai, phir 2 minute, phir ghar. Aur ghar par pehle khilone wali mandi mein practice karta hai. AWS se code bhi aise hi baat karta hai: pages, intezaar, dobara koshish, aur nakli par test.

### Matlab kya hai
- **AWS CLI** = terminal se AWS. **boto3** = Python se AWS. Dono andar se wahi API bulate hain.
- **Client** = ek service ka phone: `boto3.client("s3")`. AWS ki har API client mein milti hai. (**Resource** purana aasaan roop hai, uski nayi cheezein ab nahi banti.)
- **Profile** = naam wala setting ka joda: kaunsa account, kaunsa region. `~/.aws/config` mein.
- **Region** = kahan. Kram: code mein diya, phir environment, phir profile.
- **Pagination** = lambi list tukdon mein. Agla tukda lene ko token. **Paginator** yeh khud karta hai.
- **Waiter** = "jab tak taiyaar na ho, poochhte raho".
- **ClientError** = AWS ne mana kiya. Andar `Code` aur `Message`.
- **Retry** = apne aap dobara koshish. Sirf unhi galtiyon par jo khud theek ho sakti hain: network, throttling (bahut tez poochha), 5xx.
- **moto** = nakli AWS. Tests ke liye `mock_aws`.

### Code
**Profile aur region.** `configure set` file mein likhta hai. Hamari `nakli.sh` ne file ka pata badal rakha hai, isliye tumhari asli file nahi chhedi gayi:

```vsh
. ./nakli.sh
aws configure set region ap-south-1 --profile dukaan-dev
aws configure set region ap-southeast-1 --profile dukaan-prod
aws configure set output json --profile dukaan-prod
cat nakli-config
unset AWS_DEFAULT_REGION
aws configure get region --profile dukaan-prod
AWS_PROFILE=dukaan-dev aws configure get region
```

**CLI ke do roop.** `aws s3` files ke liye aasaan. `aws s3api` poori API:

```vsh
. ./nakli.sh
aws s3 mb s3://mandi-bori
for n in 1 2 3 4 5 6 7; do echo "bori $n" > "bori-$n.txt"; done
aws s3 cp . s3://mandi-bori/ --recursive --quiet \
  --exclude "*" --include "bori-*.txt"
aws s3api list-objects-v2 --bucket mandi-bori --output text \
  --query 'Contents[?Size > `3`].Key'
aws s3api list-objects-v2 --bucket mandi-bori --max-items 2 \
  --query '[length(Contents), NextToken != null]' --output json
```

**Pagination.** Pehle galat tareeka, phir sahi:

```python
import nakli
import boto3

s3 = boto3.client("s3")

r = s3.list_objects_v2(Bucket="mandi-bori", MaxKeys=3)
print("ek call:", len(r["Contents"]), "aur bacha hai?", r["IsTruncated"])

kul = 0
pages = s3.get_paginator("list_objects_v2").paginate(
    Bucket="mandi-bori", PaginationConfig={"PageSize": 3})
for n, page in enumerate(pages, 1):
    keys = [o["Key"] for o in page.get("Contents", [])]
    kul += len(keys)
    print("page", n, keys)
print("sab:", kul)
```

**Waiter aur errors.**

```python
import nakli
import boto3
from botocore.exceptions import ClientError, WaiterError

s3 = boto3.client("s3")

def padho(key):
    try:
        r = s3.get_object(Bucket="mandi-bori", Key=key)
        return r["Body"].read().decode().strip()
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            return None                   # is galti ka matlab pata hai
        raise                             # baaki upar jaane do

print(padho("bori-1.txt"), "|", padho("aam.txt"))

w = s3.get_waiter("object_exists")
print("default: har", w.config.delay, "s,", w.config.max_attempts, "baar")
try:
    w.wait(Bucket="mandi-bori", Key="aam.txt",
           WaiterConfig={"Delay": 1, "MaxAttempts": 2})
except WaiterError as e:
    print("thak gaya:", str(e).split(".")[0])
```

**Retry.** Moto kabhi thakta nahi, isliye throttling khud banate hain. Yeh server pehli do baar mana karta hai:

```python
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

baar = 0

class Thaka(BaseHTTPRequestHandler):
    def do_POST(self):
        global baar
        baar += 1
        self.rfile.read(int(self.headers["Content-Length"]))
        ok = baar % 5 == 3
        body = (b'{"TableNames": ["orders"]}' if ok else
                b'{"__type": "ThrottlingException", "message": "ruko"}')
        self.send_response(200 if ok else 400)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

srv = HTTPServer(("127.0.0.1", 0), Thaka)
threading.Thread(target=srv.serve_forever, daemon=True).start()

def client(koshish):
    return boto3.client(
        "dynamodb", region_name="ap-south-1",
        endpoint_url=f"http://127.0.0.1:{srv.server_port}",
        aws_access_key_id="nakli", aws_secret_access_key="nakli",
        config=Config(connect_timeout=3, read_timeout=5, retries={
            "mode": "standard", "total_max_attempts": koshish}))

r = client(4).list_tables()
print(r["TableNames"], "| server ko", baar, "baar poochha")
try:
    client(2).list_tables()
except ClientError as e:
    print(e.response["Error"]["Code"], "| ab tak", baar, "baar")
```

**Test.** `mock_aws` usi process mein nakli AWS bana deta hai. Koi server nahi chahiye:

```python file=bill.py
import boto3

def bill_rakho(bucket, number, text):
    s3 = boto3.client("s3")
    key = f"bill/{number:05}.txt"
    s3.put_object(Bucket=bucket, Key=key, Body=text.encode())
    return key
```

```python pytest
import boto3
import pytest
from moto import mock_aws
from bill import bill_rakho

@pytest.fixture
def bucket(monkeypatch):
    for n, v in {"AWS_ACCESS_KEY_ID": "nakli",
                 "AWS_SECRET_ACCESS_KEY": "nakli",
                 "AWS_DEFAULT_REGION": "ap-south-1"}.items():
        monkeypatch.setenv(n, v)
    for n in ("AWS_PROFILE", "AWS_ENDPOINT_URL", "AWS_SESSION_TOKEN"):
        monkeypatch.delenv(n, raising=False)
    with mock_aws():
        boto3.client("s3").create_bucket(
            Bucket="test", CreateBucketConfiguration={
                "LocationConstraint": "ap-south-1"})
        yield "test"

def test_bill(bucket):
    key = bill_rakho(bucket, 7, "chai 20")
    assert key == "bill/00007.txt"
    r = boto3.client("s3").get_object(Bucket=bucket, Key=key)
    assert r["Body"].read() == b"chai 20"

def test_bucket_nahi(bucket):
    s3 = boto3.client("s3")
    with pytest.raises(s3.exceptions.NoSuchBucket):
        bill_rakho("koi-aur", 1, "x")
```

### Line by line
- `AWS_PROFILE=dukaan-dev aws ...` sirf us ek command par lagta hai. Region ki jagah profile se aaya.
- `--query` ki bhasha **JMESPath** hai. `[?Size > ...]` chhaanta hai. Yeh jawab aane ke **baad** tumhare computer par chhaanta hai, server par nahi.
- Ek call ne 3 diye aur `IsTruncated` ne bataya ki aur hai. S3 ek baar mein zyada se zyada 1000 deta hai. Test mein 5 files thi to code sahi laga, production mein 1200 thi to 200 chhoot gayi. Yeh bahut aam bug hai.
- `NoSuchKey` ka matlab pata tha, isliye `None`. `AccessDenied` ya network ki galti upar gayi. Sab errors ko `except: pass` karoge to ek din khaali report bhejoge.
- `total_max_attempts: 4` = pehli koshish + 3 dobara. Teesri baar chal gaya, code ko pata bhi nahi chala. 2 par thak kar error de di.
- `mode: "standard"` mein har baar ruk-ruk kar, thoda ulta-seedha intezaar hota hai (backoff aur jitter), taaki sab ek saath na laut aayein.
- Timeout khud do. boto3 ka default 60 second hai. Tumhari API ka user itna nahi rukega.
- Test ka `monkeypatch` nakli chaabi lagata hai aur asli profile hata deta hai. Kabhi mock lagana bhool gaye to bhi asli account nahi chhuega.
- Client `bill_rakho` ke **andar** bana. File ke upar banate to `mock_aws` se pehle ban sakta tha.

### Galti mat karna
- Har function call mein naya client. Client banana dheema hai. App mein ek baar banao aur baanto (clients threads ke beech chal jaate hain, **resource** nahi).
- `time.sleep(30)` "ban gaya hoga" soch kar. Waiter use karo.
- Retry ko `put` jaise kaam par bina soche. Dobara bheja to do baar na ho jaye: SQS, payment. Idempotency Chapter 13 mein.
- Galat account mein command. Mitane se pehle hamesha `aws sts get-caller-identity`. Production profile ka naam `prod` rakho aur use default kabhi mat banao.

### Yaad rakho
List lambi ho to paginator, der lage to waiter, galti ka `Code` padho, test nakli par. Command se pehle poochho: main kaun hoon?

### Practice
Q4.1 Paginator ke `.search()` se `mandi-bori` ki sirf woh keys nikaalo jo `bori-5.txt` ya uske baad hain.
Q4.2 `padho` ko badlo: `NoSuchBucket` par saaf message ke saath apni `BucketGayab` error uthe.
Q4.3 Kaun retry ke laayak hai: `ThrottlingException`, `AccessDenied`, `NoSuchKey`, `InternalError`, `ValidationException`, connection toot gaya?
Q4.4 Function `sab_mitao(bucket)` likho jo pages mein objects mitaye (ek baar mein 1000 tak) aur phir bucket. Version wala bucket nahi hai.
Q4.5 `mock_aws` se test likho jo jaanche ki tumhara function 1000 se zyada objects bhi poore ginta hai. (Hint: 1005 chhote objects.)

## Revision Test 1

R1.1 Region, AZ aur edge location: ek railway ke example se teeno samjhao.
R1.2 Shared responsibility: EC2 par chalta database aur RDS, dono mein tumhari zimmedari ka farak likho.
R1.3 Naye account ke pehle 5 kaam kram se likho.
R1.4 Do policy hain: ek `s3:*` Allow, doosri `s3:PutObject` Deny. `GetObject`, `PutObject`, `ec2:RunInstances` ka jawab?
R1.5 User aur role mein farak. EC2 par chalti app ko kya doge, aur kyun?
R1.6 Code `list_objects_v2` ek baar bulata hai aur production mein kuch files chhoot jaati hain. Kyun, aur ilaaj?
R1.7 Tumhari access key GitHub par chali gayi. Pehle 10 minute mein kya-kya karoge?

## Project 1: Khata Chowkidar

**Goal:** Ek script jo AWS account ki suraksha ka checkup kare aur report de. Naye account ki pehli jaanch, aur interview mein dikhane layak chhota project.

**Kaise dikhega:**

```text
[KHATRA] root par MFA nahi
[KHATRA] user aman: 2 access key
[KHATRA] policy sab-kuch: Action aur Resource dono *
[KAMI]   koi budget nahi
[KAMI]   bucket kiska-hai: tag nahi (malik, project)
[OK]     ...
5 baatein theek karni hain
```

**Niyam:**

- Script sirf **padhe**. Kuch banaye ya mitaye nahi.
- Har jaanch apna alag function, jo list lautaye. Naya check jodna aasaan ho.
- Lambi list ke liye paginator.
- Tests `mock_aws` par. Asli account ki zaroorat nahi.
- `KHATRA` mile to exit code 1, taaki CI mein lag sake.

**Steps:**

1. `Baat` naam ka chhota dataclass: level aur text.
2. MFA: `get_account_summary` mein `AccountMFAEnabled`.
3. Har user ki access keys gino. Aur har customer managed policy mein `*` dhoondo.
4. Budget aur bucket ke tags.
5. Report chhapo, exit code do.
6. Tests: khaali account, kharab account, theek kiya hua account.

**Extra challenge:** Jo access key 90 din se purani ho use bhi pakdo. Test mein samay ko `moto` ke bina badalne ke liye "aaj" ko function ka argument banao.
