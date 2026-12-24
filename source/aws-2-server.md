# Part 2: Server aur Network

## 5. EC2: kiraye ka computer

### Kahani
Aman ko mele ke liye thela chahiye. Kiraye wala poochhta hai: kitna bada? Khaali, ya chulhe ke saath? Chaabi kis tarah ki? Aur aate hi kya-kya laga kar taiyaar karun? Ek aur baat: "Roz ka rate zyada hai. Saal bhar loge to sasta. Aur jo thela khaali pada hai, bahut sasta le lo, par koi poora rate wala aaya to 2 minute mein khaali karna padega."

### Matlab kya hai
- **EC2** (Elastic Compute Cloud) = kiraye ka virtual computer. Ek computer ko **instance** kehte hain.
- **Instance type** = size. `t4g.small`: `t` parivar, `4` peedhi, `g` ARM (Graviton) chip, `small` size.
- **AMI** (Amazon Machine Image) = taiyaar disk ki photo: OS aur pehle se laga saamaan.
- **Key pair** = SSH ki chaabi. Public hissa server par, private tumhare paas.
- **SSM Session Manager** = bina SSH, bina khule port ke server ke andar jaana. IAM se ijaazat, aur kaun aaya iska record.
- **User data** = script jo pehli baar on hone par root bankar chalti hai.
- **Instance profile** = role ko EC2 par pehnane ka dabba.
- **EBS** = server ki disk, network se judi (Chapter 12).
- **IMDS** (metadata service) = server ke andar ka pata `169.254.169.254`, jahan se app ko role ki chaabi milti hai. Hamesha naya roop, **IMDSv2** (token maangta hai).

| Parivar | Kis liye |
|---|---|
| `t` | kam CPU, kabhi-kabhi tez. Seekhna, chhoti site |
| `m` | sab barabar. Normal app |
| `c` | CPU zyada. Ganit, video |
| `r` | memory zyada. Cache, database |
| `g`, `p` | GPU. ML. **Bahut mehnga** |

**Daam ke tareeke:**

| | Vaada | Kab |
|---|---|---|
| **On-demand** | kuch nahi, second ke hisaab se | naya kaam, pata nahi kitna |
| **Savings Plans** | 1 ya 3 saal, har ghante itna kharch | jo hamesha chalega. Docs: 72% tak kam |
| **Reserved Instances** | 1 ya 3 saal, tay type | purana tareeka. Naye kaam mein Savings Plans aasaan |
| **Spot** | kuch nahi, par AWS 2 minute ki khabar dekar wapas le sakta hai | batch, CI, jo dobara chal sake |

### Code
Pehle size chunna. Type ka naam padho aur moto ki list se number dekho:

```vsh
. ./nakli.sh
Q="InstanceType, VCpuInfo.DefaultVCpus, MemoryInfo.SizeInMiB"
aws ec2 describe-instance-types --output text \
  --instance-types t3.micro t4g.small m7g.large c7g.large r7g.large \
  --query "InstanceTypes[].[$Q]"
```

Server banane ki poori script. AMI ki id **kabhi yaad mat rakho**, har region mein alag hoti hai aur badalti hai. SSM se taazi id poochho:

```text file=shuru.sh
#!/bin/bash
set -euxo pipefail
dnf install -y python3.13
useradd --system --create-home dukaan
echo "taiyaar" > /var/log/dukaan-shuru
```

```python file=server.py
import nakli
import boto3

ec2, ssm = boto3.client("ec2"), boto3.client("ssm")
iam = boto3.client("iam")
TAAZI = ("/aws/service/ami-amazon-linux-latest/"
         "al2023-ami-kernel-default-arm64")

def profile(naam):
    """Role jisse server SSM se baat kar sake. Koi access key nahi."""
    iam.create_role(RoleName=naam, AssumeRolePolicyDocument="""{
      "Version": "2012-10-17", "Statement": [{"Effect": "Allow",
        "Principal": {"Service": "ec2.amazonaws.com"},
        "Action": "sts:AssumeRole"}]}""")
    iam.attach_role_policy(RoleName=naam, PolicyArn=(
        "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"))
    iam.create_instance_profile(InstanceProfileName=naam)
    iam.add_role_to_instance_profile(InstanceProfileName=naam,
                                     RoleName=naam)

def banao(size="t4g.small", **aur):
    ami = ssm.get_parameter(Name=TAAZI)["Parameter"]["Value"]
    r = ec2.run_instances(
        ImageId=ami, InstanceType=size, MinCount=1, MaxCount=1,
        IamInstanceProfile={"Name": "dukaan-server"},
        UserData=open("shuru.sh").read(),
        MetadataOptions={"HttpTokens": "required"},      # IMDSv2
        BlockDeviceMappings=[{"DeviceName": "/dev/xvda", "Ebs": {
            "VolumeSize": 10, "VolumeType": "gp3", "Encrypted": True,
            "DeleteOnTermination": True}}],
        TagSpecifications=[{"ResourceType": "instance", "Tags": [
            {"Key": "Name", "Value": "dukaan"},
            {"Key": "project", "Value": "practice"}]}], **aur)
    return r["Instances"][0]["InstanceId"]
```

```python
import base64
from botocore.exceptions import ClientError
from server import banao, ec2, profile

profile("dukaan-server")
i = banao()
ec2.get_waiter("instance_running").wait(InstanceIds=[i])

s = ec2.describe_instances(InstanceIds=[i])["Reservations"][0][
    "Instances"][0]
print(s["State"]["Name"], s["InstanceType"], s["Architecture"])
print("IMDSv2:", s["MetadataOptions"]["HttpTokens"])
print("role:", s["IamInstanceProfile"]["Arn"].split(":")[-1])
u = ec2.describe_instance_attribute(InstanceId=i, Attribute="userData")
print("script:", base64.b64decode(
    u["UserData"]["Value"]).decode().split("\n")[0])

try:
    banao("t4g.smal")
except ClientError as e:
    print("galat size:", e.response["Error"]["Code"])
```

**Band karna aur mitana alag hai.** Yeh farak paise ka hai:

```python
from server import ec2

def halat(f=None):
    for r in ec2.describe_instances(Filters=[
            {"Name": "tag:project", "Values": ["practice"]}
            ])["Reservations"]:
        for i in r["Instances"]:
            yield i["InstanceId"], i["State"]["Name"]

[(i, h)] = halat()
ec2.stop_instances(InstanceIds=[i])        # almari mein rakh diya
print("stop ke baad     :", [h for _, h in halat()])
ec2.terminate_instances(InstanceIds=[i])   # phenk diya
print("terminate ke baad:", [h for _, h in halat()])
```

Server ke andar jaana. Moto ka server asli nahi hai, isliye yeh sirf dikhaya hai:

```sh norun
aws ssm start-session --target i-0abc...
aws ssm start-session --target i-0abc... \
  --document-name AWS-StartPortForwardingSession \
  --parameters portNumber=5432,localPortNumber=5432
```

### Line by line
- `m`, `c`, `r` ke `large` mein CPU barabar 2 hai, memory 8, 4 aur 16 GB. Isliye pehle dekho app kis cheez se bhar rahi hai, phir parivar chuno.
- `g` wale ARM hain. Python, Node, Java zyada-tar bina badle chalte hain, par Docker image ARM ke liye bhi bani honi chahiye.
- `HttpTokens: required` = IMDSv2. Purane tareeke mein app ki ek galti (SSRF) se bahar wala role ki chaabi nikaal leta tha.
- Role mein `AmazonSSMManagedInstanceCore` policy hai. Isse Session Manager chalta hai, aur server par port 22 kholna hi nahi padta. Server ko SSM tak **bahar** 443 par jaane ka raasta chahiye.
- **Stop** = CPU ka bill band, disk ka chalta hai. **Terminate** = sab gaya. Practice ke baad terminate karo.
- Moto ne `shuru.sh` chalayi **nahi**, sirf yaad rakhi. Asli server mein uska log `/var/log/cloud-init-output.log` mein hota hai. User data kaam nahi kiya to sabse pehle wahan dekho.

**`t` parivar ka raaz: CPU credits.** Yeh server tab sasta hai jab CPU aksar khaali rahe. Khaali samay mein credit jama hote hain, kaam ke waqt kharch. T3 aur T4g default mein `unlimited` hote hain: credit khatam hone par bhi tezi bani rehti hai, aur din ka average upar gaya to **alag paisa** lagta hai. Din bhar CPU 60% rehta ho to `m` ya `c` lo.

### Galti mat karna
- Port 22 ko `0.0.0.0/0` (poori duniya) ke liye kholna. Minuton mein bots password aazmane lagte hain. Session Manager lo.
- Haath se server sajana: ssh karke `dnf install`. Server mara to koi nahi jaanta kya laga tha. Sab user data, AMI ya image mein likho. Server **maveshi** hai, paaltu nahi.
- Zaroori file sirf server ki disk par rakhna. Files S3 mein, data database mein.
- Spot par database chalana.
- Bada server pehle din. Chhota lo, CPU aur memory naapo, phir badhao. Memory ka number CloudWatch mein apne aap nahi aata, agent lagana padta hai.

### Yaad rakho
Size kaam dekh kar, andar SSM se, chaabi role se. Stop almari hai, terminate kooda.

### Practice
Q5.1 Type ka naam kholne wala function likho: `c7gn.2xlarge` se parivar `c`, peedhi `7`, extra `gn`, size `2xlarge`.
Q5.2 Kaunsa daam ka tareeka: (a) 24 ghante chalne wali API, 2 saal se, (b) raat ko 3 ghante photo chhoti karna, (c) kal launch hone wali nayi app, (d) CI ke tests.
Q5.3 Script likho jo tag `project=practice` wale saare chalte ya stop hue servers dhoondh kar terminate kare. Pehle sirf dikhaye, `pakka=True` par hi mitaye.
Q5.4 User data mein app shuru nahi hui. Session Manager se andar jaakar kya-kya dekhoge, kram se?
Q5.5 On-demand 10, Spot 3 (nakli rupaye per ghanta). Kaam 100 ghante ka hai. Spot mein kaam 20% dobara karna padta hai. Kitna bacha?

## 6. VPC: apna mohalla

### Kahani
Ek society hai. Bahar bada gate. Aage ki galli mein dukaanein, jahan koi bhi aa sakta hai. Peeche ki galli mein ghar, jahan bahar wale seedhe nahi aa sakte. Ghar wale bahar jaa sakte hain, par ek chowkidar ke raaste, jo har jaane wale ka **paisa** leta hai. Har ghar ka apna taala hai. Aur galli par ek board: "phal wale mana hain".

### Matlab kya hai
- **VPC** (Virtual Private Cloud) = AWS mein tumhara apna band mohalla. Ek region mein.
- **CIDR** = patton ka daayra. `10.0.0.0/16` = 65,536 pate. `/24` = 256.
- **Subnet** = galli. Ek subnet **ek AZ** mein hota hai.
- **Route table** = galli ka naksha: "is pate ke liye is taraf jao".
- **Internet Gateway (IGW)** = bada gate.
- **Public subnet** = jiske naksha mein `0.0.0.0/0` (baaki sab) IGW ki taraf hai. **Private subnet** = jiska nahi hai.
- **NAT Gateway** = private walon ko bahar jaane deta hai, bahar walon ko andar nahi aane deta.
- **Security Group (SG)** = har server ka taala. Sirf haan ke niyam. **Stateful**: andar aane diya to jawab apne aap ja sakta hai.
- **NACL** = poori galli ka board. Haan aur na dono, number ke kram se. **Stateless**: jaane ka niyam alag likhna padta hai.
- **VPC endpoint** = AWS ki service tak andar ka raasta, internet ke bina. **Gateway endpoint** sirf S3 aur DynamoDB ke liye, muft. **Interface endpoint** baaki ke liye, ghante aur GB ka paisa.

```text
VPC 10.0.0.0/16
            AZ a                     AZ b
public   10.0.0.0/24              10.0.1.0/24      -> Internet Gateway
         (load balancer, NAT)     (load balancer)
app      10.0.10.0/24             10.0.11.0/24     -> NAT Gateway
         (servers)                (servers)        -> S3 endpoint
data     10.0.20.0/24             10.0.21.0/24     -> bahar kahin nahi
         (database)               (database)
```

### Code
Poora mohalla banane wali script:

```python file=mohalla.py
import nakli
import boto3

ec2 = boto3.client("ec2")
SAB = "0.0.0.0/0"

def naam(x):
    return [{"Key": "Name", "Value": x}]

def galli(vpc, cidr, az, n):
    s = ec2.create_subnet(VpcId=vpc, CidrBlock=cidr,
                          AvailabilityZone=f"ap-south-1{az}")
    s = s["Subnet"]["SubnetId"]
    ec2.create_tags(Resources=[s], Tags=naam(n))
    return s

def naksha(vpc, subnets, n, **raasta):
    t = ec2.create_route_table(VpcId=vpc)["RouteTable"]["RouteTableId"]
    ec2.create_tags(Resources=[t], Tags=naam(n))
    if raasta:
        ec2.create_route(RouteTableId=t, DestinationCidrBlock=SAB,
                         **raasta)
    for s in subnets:
        ec2.associate_route_table(RouteTableId=t, SubnetId=s)
    return t

def taala(vpc, n, port, kaun):
    """kaun: CIDR, ya doosre security group ki id"""
    g = ec2.create_security_group(GroupName=n, Description=n, VpcId=vpc)
    g = g["GroupId"]
    p = {"IpProtocol": "tcp", "FromPort": port, "ToPort": port}
    if kaun.startswith("sg-"):
        p["UserIdGroupPairs"] = [{"GroupId": kaun}]
    else:
        p["IpRanges"] = [{"CidrIp": kaun}]
    ec2.authorize_security_group_ingress(GroupId=g, IpPermissions=[p])
    return g

def banao():
    vpc = ec2.create_vpc(CidrBlock="10.0.0.0/16")["Vpc"]["VpcId"]
    ec2.create_tags(Resources=[vpc], Tags=naam("dukaan"))
    gate = ec2.create_internet_gateway()["InternetGateway"][
        "InternetGatewayId"]
    ec2.attach_internet_gateway(InternetGatewayId=gate, VpcId=vpc)
    s = {f"{kism}-{az}": galli(vpc, f"10.0.{n + i}.0/24", az,
                               f"{kism}-{az}")
         for kism, n in (("public", 0), ("app", 10), ("data", 20))
         for i, az in enumerate("ab")}
    ip = ec2.allocate_address(Domain="vpc")["AllocationId"]
    nat = ec2.create_nat_gateway(SubnetId=s["public-a"], AllocationId=ip)
    nat = nat["NatGateway"]["NatGatewayId"]
    naksha(vpc, [s["public-a"], s["public-b"]], "public", GatewayId=gate)
    app = naksha(vpc, [s["app-a"], s["app-b"]], "app", NatGatewayId=nat)
    naksha(vpc, [s["data-a"], s["data-b"]], "data")
    ec2.create_vpc_endpoint(
        VpcId=vpc, VpcEndpointType="Gateway", RouteTableIds=[app],
        ServiceName="com.amazonaws.ap-south-1.s3")
    lb = taala(vpc, "lb", 443, SAB)
    srv = taala(vpc, "app", 8000, lb)
    db = taala(vpc, "db", 5432, srv)
    return {"vpc": vpc, "subnets": s, "lb": lb, "app": srv, "db": db}
```

```python
from ipaddress import ip_network
from mohalla import banao

m = banao()
print(len(m["subnets"]), "galliyan bani")
print("har /24 mein kaam ke pate:",
      ip_network("10.0.0.0/24").num_addresses - 5)
```

Moto packet nahi bhejta, par **naksha sahi deta hai**. Isliye naksha padh kar khud jaanchte hain ki kaun kahan jaa sakta hai. AWS mein aisa auzaar **Reachability Analyzer** hai:

```python file=jaanch.py
import nakli
import boto3
from ipaddress import ip_address, ip_network

ec2 = boto3.client("ec2")

def raasta(subnet, ip):
    """Us pate ke liye sabse khaas (lambe prefix wala) route."""
    t = ec2.describe_route_tables(Filters=[
        {"Name": "association.subnet-id", "Values": [subnet]}])
    mile = [(ip_network(r["DestinationCidrBlock"]).prefixlen, r)
            for r in t["RouteTables"][0]["Routes"]
            if "DestinationCidrBlock" in r
            and ip_address(ip) in ip_network(r["DestinationCidrBlock"])]
    if not mile:
        return "koi raasta nahi"
    r = max(mile, key=lambda x: x[0])[1]
    return (r.get("GatewayId") or r.get("NatGatewayId")).split("-")[0]

def khulta_hai(sg, port, ip=None, from_sg=None):
    g = ec2.describe_security_groups(GroupIds=[sg])["SecurityGroups"][0]
    for p in g["IpPermissions"]:
        if not p["FromPort"] <= port <= p["ToPort"]:
            continue
        if ip and any(ip_address(ip) in ip_network(r["CidrIp"])
                      for r in p["IpRanges"]):
            return True
        if from_sg in [x["GroupId"] for x in p["UserIdGroupPairs"]]:
            return True
    return False
```

```python
from jaanch import ec2, khulta_hai, raasta

r = ec2.describe_subnets(Filters=[
    {"Name": "tag:Name", "Values": ["*-a"]}])["Subnets"]
for s in sorted(r, key=lambda s: s["CidrBlock"]):
    print(s["Tags"][0]["Value"], s["CidrBlock"],
          "| internet:", raasta(s["SubnetId"], "8.8.8.8"),
          "| db tak:", raasta(s["SubnetId"], "10.0.20.5"))

sg = {g["GroupName"]: g["GroupId"] for g in
      ec2.describe_security_groups()["SecurityGroups"]}
print("duniya -> lb:443  ", khulta_hai(sg["lb"], 443, ip="1.2.3.4"))
print("duniya -> app:8000", khulta_hai(sg["app"], 8000, ip="1.2.3.4"))
print("lb -> app:8000    ", khulta_hai(sg["app"], 8000, from_sg=sg["lb"]))
print("lb -> db:5432     ", khulta_hai(sg["db"], 5432, from_sg=sg["lb"]))
print("app -> db:5432    ", khulta_hai(sg["db"], 5432, from_sg=sg["app"]))
```

NACL ka dimaag alag hai: number ke kram se, pehla match hi faisla:

```python
def nacl(niyam, port):
    for number, kya, se, tak in sorted(niyam):
        if se <= port <= tak:
            return f"{kya} (niyam {number})"
    return "MANA (aakhri *)"

andar = [(100, "HAAN", 443, 443), (90, "MANA", 22, 22),
         (200, "HAAN", 1, 1000)]
print("andar 443:", nacl(andar, 443))
print("andar 22 :", nacl(andar, 22))
print("andar 5432:", nacl(andar, 5432))

bahar = [(100, "HAAN", 443, 443)]
# server ka jawab client ke bade number wale port par jaata hai
print("jawab 51000 par:", nacl(bahar, 51000))
bahar.append((110, "HAAN", 1024, 65535))
print("ab jawab       :", nacl(bahar, 51000))
```

### Line by line
- `/24` mein 256 pate, par AWS 5 rakh leta hai: 251 bache. Kubernetes aur Lambda bahut pate khaate hain, isliye subnet kanjoosi se mat banao. VPC ka pehla range baad mein badal nahi sakte, sirf naya jod sakte ho.
- `public-a` ka raasta `igw`, `app-a` ka `nat`, `data-a` ka koi nahi. Public ya private hona **naam se nahi, route table se** tay hota hai.
- Teeno `db tak` ka raasta `local` hai. Yaani raasta khula hai, rokna **security group** ka kaam hai.
- SG mein IP ki jagah doosre SG ka naam diya. App ke server 2 se 20 ho jayein, niyam wahi rahega.
- Load balancer seedha database tak nahi ja sakta. Har parat sirf agli parat se baat karti hai.
- NACL mein niyam 200 port 22 ko haan kehta tha, par 90 pehle aa gaya.
- Aakhri do line NACL ki sabse aam galti hai: andar aane diya, par **jawab** bade port par jaata hai aur woh band tha. Log NACL ko default (sab khula) chhod kar SG se kaam chalate hain. Kisi ek kharab IP ko poori tarah rokna ho tab NACL.

**NAT ka jaal.** NAT Gateway par har ghante **aur** har GB ka paisa hai, chahe data kahin bhi ja raha ho. AWS ke pricing page ka apna example (Ohio region) 0.045 dollar per ghanta aur 0.045 dollar per GB hai. Isko example ki tarah lo, apne region ka page dekho:

```python
GHANTA, GB = 0.045, 0.045         # pricing page ka Ohio example
def mahina(nat, gb): return nat * 730 * GHANTA + gb * GB

print(f"khaali pada 1 NAT       : {mahina(1, 0):7.2f} dollar")
print(f"3 AZ, 3 NAT, khaali     : {mahina(3, 0):7.2f}")
print(f"1 NAT, S3 se 5000 GB    : {mahina(1, 5000):7.2f}")
print(f"wahi, S3 gateway endpoint: {mahina(1, 0):6.2f}")
```

Bachne ke tareeke:

- S3 aur DynamoDB ka **gateway endpoint** hamesha lagao. Muft hai.
- Dev mein ek NAT, production mein har AZ mein. Ab ek **regional NAT Gateway** bhi hota hai jo zaroorat ke AZ mein khud failta hai.
- Bahut saare AWS services se baat ho to interface endpoint ka hisaab lagao.
- Kaam ho gaya to NAT mitao, aur uska Elastic IP bhi chhodo. Har public IPv4 ka ghante ka paisa hai, juda ho ya khaali.

### Galti mat karna
- Database ko public subnet mein, `0.0.0.0/0` ke saath, "bas aaj ke liye". Yahi "aaj" news banta hai. Laptop se jodna ho to SSM port forwarding (Chapter 5).
- **Default VPC** mein production. Wahan sab subnets public hain.
- Do VPC ko ek hi CIDR dena. Baad mein unhe jodna (peering) nahi ho payega.
- "Connect nahi ho raha" par sab khol dena. Kram se dekho: DNS sahi? Route hai? SG andar? NACL dono taraf? Server us port par sun raha hai? **Timeout** aksar SG ya route hota hai, **connection refused** matlab pahunch gaye par wahan koi sun nahi raha.

### Yaad rakho
Raasta route table se, ijaazat SG se. Public mein sirf load balancer. Khaali NAT bhi paisa khaata hai.

### Practice
Q6.1 `10.0.0.0/16` ko `ipaddress` se `/20` ke tukdon mein baanto. Kitne bane, aur har ek mein kaam ke kitne pate?
Q6.2 App ka server internet se package download nahi kar pa raha, timeout aata hai. Private subnet mein hai. 4 cheezein likho jo dekhoge.
Q6.3 `jaanch.py` jaisa function likho jo har security group mein `0.0.0.0/0` se khule port dhoondhe, 80 aur 443 ko chhod kar.
Q6.4 Lambda ko database (private) aur S3 dono chahiye. NAT ke bina kaise?
Q6.5 SG mein "is IP ko mana karo" kaise likhoge? Agar nahi likh sakte to kya karoge?

## 7. Load Balancer aur Auto Scaling: apne aap badhne wala dhaba

### Kahani
Dhabe par ek banda darwaze par khada hai. Aane wale ko khaali table par bhejta hai. Har 30 second mein har waiter se poochhta hai "theek ho?". Jo jawab na de, uske paas kisi ko nahi bhejta. Manager bheed dekh kar naye waiter bulata hai, raat ko wapas bhejta hai. Darwaze wala = **load balancer**. Manager = **auto scaling**.

### Matlab kya hai
- **ALB** (Application Load Balancer) = HTTP samajhta hai. Raasta (`/api`), host, header dekh kar bhejta hai. HTTPS yahin khatam.
- **NLB** (Network Load Balancer) = TCP/UDP level par. Bahut tez, har AZ mein tay (static) IP. HTTP ka raasta nahi samajhta.
- **Listener** = "443 par suno, phir yeh karo".
- **Target group** = servers ka jhund, port, aur sehat ki jaanch.
- **Health check** = har thodi der mein `/ready` jaisa pata kholna.
- **Launch template** = naya server kaisa bane: AMI, size, user data, SG. Version ke saath.
- **Auto Scaling Group (ASG)** = kam se kam kitne, zyada se zyada kitne, abhi kitne (**desired**).
- **Scaling policy** = kab badhao. **Target tracking** = "CPU 50% ke aas-paas rakho", AC ke thermostat jaisa.

| | ALB | NLB |
|---|---|---|
| Kya dekhta hai | HTTP ka raasta, header | sirf IP aur port |
| Kab | website, API, gRPC, WebSocket | game, MQTT, tay IP chahiye |
| WAF | haan | nahi |

### Code
Pehle samjho ki sehat ki jaanch kya karti hai. Chhota load balancer:

```python
class Target:
    def __init__(self, naam):
        self.naam, self.zinda = naam, True
        self.theek, self.ok, self.bura = True, 0, 0

    def jaancho(self, theek_had=3, bura_had=2):
        if self.zinda:
            self.ok, self.bura = self.ok + 1, 0
        else:
            self.ok, self.bura = 0, self.bura + 1
        if self.bura >= bura_had:
            self.theek = False
        if self.ok >= theek_had:
            self.theek = True

ts = [Target("a"), Target("b")]
for chakkar in range(1, 9):
    ts[1].zinda = chakkar not in (3, 4, 5)       # b beech mein bimaar
    for t in ts:
        t.jaancho()
    print(f"chakkar {chakkar}: b zinda={ts[1].zinda!s:<5} "
          f"traffic -> {[t.naam for t in ts if t.theek]}")
```

Ab AWS mein wahi, launch template aur ASG ke saath:

```python file=dhaba.py
import nakli
import boto3

ec2, elb = boto3.client("ec2"), boto3.client("elbv2")
asg = boto3.client("autoscaling")

def banao():
    vpc = ec2.create_vpc(CidrBlock="10.0.0.0/16")["Vpc"]["VpcId"]
    s = [ec2.create_subnet(
            VpcId=vpc, CidrBlock=f"10.0.{n}.0/24",
            AvailabilityZone=f"ap-south-1{az}")["Subnet"]["SubnetId"]
         for n, az in enumerate("ab")]
    lb = elb.create_load_balancer(
        Name="dukaan", Type="application", Scheme="internet-facing",
        Subnets=s)["LoadBalancers"][0]["LoadBalancerArn"]
    tg = elb.create_target_group(
        Name="app", Protocol="HTTP", Port=8000, VpcId=vpc,
        TargetType="instance", HealthCheckPath="/ready",
        HealthCheckIntervalSeconds=15, HealthyThresholdCount=3,
        UnhealthyThresholdCount=2)["TargetGroups"][0]["TargetGroupArn"]
    elb.modify_target_group_attributes(TargetGroupArn=tg, Attributes=[
        {"Key": "deregistration_delay.timeout_seconds", "Value": "60"}])
    elb.create_listener(
        LoadBalancerArn=lb, Protocol="HTTP", Port=80,
        DefaultActions=[{"Type": "redirect", "RedirectConfig": {
            "Protocol": "HTTPS", "Port": "443",
            "StatusCode": "HTTP_301"}}])
    ami = boto3.client("ssm").get_parameter(
        Name="/aws/service/ami-amazon-linux-latest/"
             "al2023-ami-kernel-default-arm64")["Parameter"]["Value"]
    ec2.create_launch_template(
        LaunchTemplateName="app", LaunchTemplateData={
            "ImageId": ami, "InstanceType": "t4g.small",
            "MetadataOptions": {"HttpTokens": "required"}})
    asg.create_auto_scaling_group(
        AutoScalingGroupName="app", MinSize=2, MaxSize=6,
        DesiredCapacity=2, VPCZoneIdentifier=",".join(s),
        LaunchTemplate={"LaunchTemplateName": "app",
                        "Version": "$Latest"},
        TargetGroupARNs=[tg], HealthCheckType="ELB",
        HealthCheckGracePeriod=90)
    asg.put_scaling_policy(
        AutoScalingGroupName="app", PolicyName="cpu-50",
        PolicyType="TargetTrackingScaling",
        TargetTrackingConfiguration={
            "TargetValue": 50.0, "PredefinedMetricSpecification": {
                "PredefinedMetricType": "ASGAverageCPUUtilization"}})
    return tg

def servers():
    g = asg.describe_auto_scaling_groups()["AutoScalingGroups"][0]
    return [i["InstanceId"] for i in g["Instances"]]
```

```python
from dhaba import asg, banao, ec2, elb, servers

tg = banao()
pehle = servers()
print("shuru mein:", len(pehle))

ec2.terminate_instances(InstanceIds=[pehle[0]])      # ek mar gaya
ab = servers()
print("ab bhi:", len(ab), "| naya aaya:", len(set(ab) - set(pehle)))

asg.set_desired_capacity(AutoScalingGroupName="app", DesiredCapacity=4)
h = elb.describe_target_health(TargetGroupArn=tg)
print("target group mein:", len(h["TargetHealthDescriptions"]))
```

Moto bheed dekh kar khud nahi badhata. Target tracking ka ganit khud chala kar dekho:

```python
import math

def chahiye(abhi, cpu, target=50, kam=2, zyada=6):
    naya = math.ceil(abhi * cpu / target)
    return max(kam, min(zyada, naya))

kaam = [60, 80, 150, 260, 340, 200, 90, 40]    # kul CPU ki zaroorat
n = 2
for minute, k in enumerate(kaam):
    cpu = min(100, k / n)
    agla = chahiye(n, cpu)
    print(f"{minute}: {n} server, CPU {cpu:3.0f}% -> {agla}")
    n = agla
```

### Line by line
- `b` chakkar 3 par bimaar hua, par traffic chakkar 4 tak gaya, kyunki do baar fail hona zaroori tha. Theek hone ke baad bhi 3 baar pass hona pada. Jaldi nikaalna, dheere wapas lena.
- `HealthCheckType="ELB"` bahut zaroori hai. Iske bina ASG sirf dekhta hai ki machine on hai. App andar mari padi ho to bhi "theek" maanta hai.
- `HealthCheckGracePeriod=90`: naye server ko 90 second sambhalne ke. Kam rakha to app shuru hone se pehle hi maar diya jayega, phir naya, phir woh bhi. Yeh anant chakkar log aksar dekhte hain.
- `deregistration_delay` = server hatane se pehle adhoori requests poori karne ka samay. Default 300 second hai. App bhi SIGTERM par aaram se band honi chahiye (FastAPI book Chapter 23).
- Ek server mara, ginti phir bhi 2. ASG ka pehla faayda badhna nahi, **khud theek hona** hai. Isliye 1 server ho tab bhi ASG lagao (min 1, max 1).
- Ganit wale code mein minute 4 par CPU 57% tha aur 7 chahiye the, par `zyada=6` ne roka. Max hi tumhari kharche ki had hai. Max tak pahunche to alarm bajao.
- Ghatna asli AWS mein jaan-boojh kar dheema hota hai, taaki baar-baar upar-neeche na ho.

**Naya version kaise jaaye?** Launch template ka naya version banao, phir **instance refresh**: thode-thode server badalte hain, health check dekhte hue. Deploy ke tareeke (rolling, blue-green, canary) DevOps book Chapter 17 mein.

### Galti mat karna
- Login ka session server ki memory mein rakhna. Agli request doosre server par gayi to user bahar. Session Redis ya DynamoDB mein, ya token mein. App **stateless** rakho.
- Health check mein database chhedna. Database 1 minute atka to saare server "bimaar", ASG sabko maar dega. Halki jaanch rakho.
- Sirf CPU par scale karna jab app intezaar karti hai (database, LLM). CPU 10% rahega aur users atke honge. Tab `ALBRequestCountPerTarget` ya queue ki lambai lo.
- Practice ka ALB chhod dena. Khaali ALB ka bhi ghante ka paisa hai. ASG mitaye bina server terminate karoge to woh naya bana dega. Pehle ASG mitao.

### Yaad rakho
Load balancer bimaar ko chhodta hai, ASG naya lata hai. App stateless, health check halki, max soch kar.

### Practice
Q7.1 Aaj 3 server, CPU 80%, target 50. Target tracking kitne bolega? CPU 20% ho to? (min 2, max 10)
Q7.2 Naye server aate hain aur 2 minute mein terminate ho jate hain, baar-baar. 3 kaaran likho.
Q7.3 `Target` wale code mein dono server bimaar kar do. Traffic list kya hogi? Asli ALB aise mein kya karta hai? Docs mein "fail open" dhoondo.
Q7.4 Roz subah 9 baje school app par achanak bheed aati hai, aur target tracking late ho jata hai. Kya jodoge?
Q7.5 ALB ya NLB: (a) `/api` alag server, `/` alag, (b) partner ko 2 tay IP dene hain, (c) WAF chahiye, (d) UDP wala game.

## 8. Route 53, ACM, CloudFront: naam, taala, aur paas ki dukaan

### Kahani
Riya ki mithai mashhoor ho gayi. Log poochhte hain "Riya Sweets kahan hai?", **phone directory** pata batati hai. Dukaan par sarkari **license** taanga hai: yeh asli Riya Sweets hai. Aur door ke gaon walon ke liye har kasbe mein chhota counter: laddu wahin rakhe hain, khatam hue tabhi badi dukaan se aate hain. Directory = DNS, license = certificate, counter = CDN.

### Matlab kya hai
- **Route 53** = AWS ka DNS. Naam ko pate mein badalta hai.
- **Hosted zone** = ek domain ke saare records ki copy.
- **Record** = `A` (naam se IPv4), `AAAA` (IPv6), `CNAME` (naam se doosra naam), `MX` (mail), `TXT` (saboot), `NS` (kaun jawab dega).
- **Alias** = Route 53 ki khaas cheez: seedha AWS ki cheez (ALB, CloudFront) ka naam. Khaali domain (`riya.in`, bina `www`) par CNAME nahi lag sakta, alias lag sakta hai.
- **TTL** = log kitni der purana jawab yaad rakhein.
- **ACM** (AWS Certificate Manager) = muft HTTPS certificate, jo khud naya hota rehta hai.
- **CloudFront** = AWS ka **CDN**. Files ki copy duniya bhar ke edge par.
- **Distribution** = ek CloudFront ki setting. **Origin** = asli dukaan (S3, ALB). **Cache behaviour** = "is raaste par yeh niyam".
- **OAC** (Origin Access Control) = S3 sirf isi CloudFront ki sunega. Purana roop OAI tha.
- **WAF** = web ka chowkidar: bahut tez poochhne wale, SQL injection, kharab bots ko rokta hai.

Route 53 ki **routing policy**: simple, **weighted** (10% naye par), **latency** (paas wala region), **failover** (pehla mara to doosra), geolocation.

### Code
Domain aur certificate. `.example` naam seekhne ke liye rakha hua hai, kisi ka nahi hota:

```python
import nakli
import boto3

r53 = boto3.client("route53")
acm = boto3.client("acm", region_name="us-east-1")   # CloudFront ke liye
NAAM = "riya-sweets.example"

zone = r53.create_hosted_zone(Name=NAAM, CallerReference="pehli-baar")
zone = zone["HostedZone"]["Id"]
cert = acm.request_certificate(
    DomainName=NAAM, SubjectAlternativeNames=[f"*.{NAAM}"],
    ValidationMethod="DNS")["CertificateArn"]

# ACM kehta hai: domain tumhara hai to yeh record laga kar dikhao
c = acm.describe_certificate(CertificateArn=cert)["Certificate"]
saboot = {(o["ResourceRecord"]["Name"], o["ResourceRecord"]["Value"])
           for o in c["DomainValidationOptions"]}
print(c["Status"], "| lagane wale record:", len(saboot))

r53.change_resource_record_sets(HostedZoneId=zone, ChangeBatch={
    "Changes": [{"Action": "UPSERT", "ResourceRecordSet": {
        "Name": n, "Type": "CNAME", "TTL": 300,
        "ResourceRecords": [{"Value": v}]}} for n, v in saboot]})
for r in r53.list_resource_record_sets(HostedZoneId=zone)[
        "ResourceRecordSets"]:
    print(r["Type"], r["Name"][:12] + "...", r["TTL"])
```

Ab S3 ki site ke aage CloudFront, OAC ke saath, aur domain ka alias:

```python file=cdn.py
import json
import nakli
import boto3

s3, cf = boto3.client("s3"), boto3.client("cloudfront")
LAMBA = "658327ea-f89d-4fab-a63d-7e88639e58f6"   # CachingOptimized
BAND = "4135ea2d-6df8-44a3-9df3-4b5a84be39ad"    # CachingDisabled

def behaviour(origin, cache):
    return {"TargetOriginId": origin, "CachePolicyId": cache,
            "ViewerProtocolPolicy": "redirect-to-https",
            "Compress": True}

def banao(bucket, api):
    s3.create_bucket(Bucket=bucket, CreateBucketConfiguration={
        "LocationConstraint": "ap-south-1"})
    oac = cf.create_origin_access_control(OriginAccessControlConfig={
        "Name": bucket, "SigningProtocol": "sigv4",
        "SigningBehavior": "always",
        "OriginAccessControlOriginType": "s3"})
    d = cf.create_distribution(DistributionConfig={
        "CallerReference": bucket, "Comment": bucket, "Enabled": True,
        "DefaultRootObject": "index.html",
        "Origins": {"Quantity": 2, "Items": [
            {"Id": "files",
             "DomainName": f"{bucket}.s3.ap-south-1.amazonaws.com",
             "OriginAccessControlId": oac["OriginAccessControl"]["Id"],
             "S3OriginConfig": {"OriginAccessIdentity": ""}},
            {"Id": "api", "DomainName": api, "CustomOriginConfig": {
                "HTTPPort": 80, "HTTPSPort": 443,
                "OriginProtocolPolicy": "https-only"}}]},
        "DefaultCacheBehavior": behaviour("files", LAMBA),
        "CacheBehaviors": {"Quantity": 1, "Items": [
            {"PathPattern": "/api/*", **behaviour("api", BAND)}]},
    })["Distribution"]
    s3.put_bucket_policy(Bucket=bucket, Policy=json.dumps({
        "Version": "2012-10-17", "Statement": [{
            "Effect": "Allow", "Action": "s3:GetObject",
            "Principal": {"Service": "cloudfront.amazonaws.com"},
            "Resource": f"arn:aws:s3:::{bucket}/*",
            "Condition": {"StringEquals": {
                "AWS:SourceArn": d["ARN"]}}}]}))
    return d
```

```python
import json
from cdn import banao, boto3, s3

d = banao("riya-sweets-site", "api.riya-sweets.example")
print(d["Status"], d["DomainName"].split(".", 1)[1])
for b in d["DistributionConfig"]["CacheBehaviors"]["Items"]:
    print(b["PathPattern"], "->", b["TargetOriginId"])
p = json.loads(s3.get_bucket_policy(Bucket="riya-sweets-site")["Policy"])
print("bucket kiski sunega:", p["Statement"][0]["Principal"])

r53 = boto3.client("route53")
zone = r53.list_hosted_zones()["HostedZones"][0]
r53.change_resource_record_sets(
    HostedZoneId=zone["Id"], ChangeBatch={"Changes": [{
        "Action": "UPSERT", "ResourceRecordSet": {
            "Name": zone["Name"], "Type": "A", "AliasTarget": {
                "HostedZoneId": "Z2FDTNDATAQYW2",   # CloudFront ka apna
                "DNSName": d["DomainName"],
                "EvaluateTargetHealth": False}}}]})
print("alias laga:", zone["Name"])
```

CloudFront ka cache moto nahi chalata. Uska dimaag chhota sa khud banao. Dhyan do ki **cache key** mein kya hai:

```python
class Edge:
    def __init__(self, ttl, query=False):
        self.ttl, self.query, self.dabba = ttl, query, {}
        self.origin = 0

    def maango(self, url, ab):
        key = url if self.query else url.split("?")[0]
        if key in self.dabba and ab - self.dabba[key] < self.ttl:
            return "Hit"
        self.origin += 1
        self.dabba[key] = ab
        return "Miss"

    def mitao(self, raasta):               # invalidation
        self.dabba = {k: v for k, v in self.dabba.items()
                      if not k.startswith(raasta)}

e = Edge(ttl=60)
for t, u in [(0, "/a.css"), (10, "/a.css?utm=insta"),
             (30, "/a.css"), (70, "/a.css")]:
    print(t, u, e.maango(u, t))

galat = Edge(ttl=60, query=True)
for n in range(100):
    galat.maango(f"/a.css?utm={n}", 0)
print("query ko key mein rakha: origin par", galat.origin, "baar")
```

WAF ka niyam: 5 minute mein ek IP se 500 se zyada request ho to roko:

```python
import nakli
import boto3

waf = boto3.client("wafv2", region_name="us-east-1")
def nazar(n):
    return {"SampledRequestsEnabled": True,
            "CloudWatchMetricsEnabled": True, "MetricName": n}

waf.create_web_acl(
    Name="dukaan", Scope="CLOUDFRONT", DefaultAction={"Allow": {}},
    VisibilityConfig=nazar("dukaan"), Rules=[
        {"Name": "aam-hamle", "Priority": 1,
         "OverrideAction": {"None": {}},
         "Statement": {"ManagedRuleGroupStatement": {
             "VendorName": "AWS", "Name": "AWSManagedRulesCommonRuleSet"
         }}, "VisibilityConfig": nazar("aam-hamle")},
        {"Name": "bahut-tez", "Priority": 2, "Action": {"Block": {}},
         "Statement": {"RateBasedStatement": {
             "Limit": 500, "AggregateKeyType": "IP",
             "EvaluationWindowSec": 300}},
         "VisibilityConfig": nazar("bahut-tez")}])
print([a["Name"] for a in
       waf.list_web_acls(Scope="CLOUDFRONT")["WebACLs"]])
```

### Line by line
- Certificate `PENDING_VALIDATION` par hai. Asli AWS mein CNAME lagne ke thodi der baad `ISSUED` hota hai. Khaali domain aur `*.` dono ka saboot record ek hi nikla. Is record ko **kabhi mat mitao**: isi se certificate khud naya hota hai. Abhi ACM ke public certificate 198 din ke hote hain.
- CloudFront ka certificate **us-east-1** mein hi hona chahiye. ALB ka certificate ALB ke apne region mein.
- `/api/*` par cache band, baaki sab par lamba. API ka jawab cache hua to Aman ko Riya ka cart dikh sakta hai.
- Bucket ki policy mein `AWS:SourceArn` hai: sirf **yeh** distribution. Iske bina koi doosra apne CloudFront se tumhari files parosta.
- `Z2FDTNDATAQYW2` CloudFront ki apni zone id hai, sabke liye same.
- Edge wale code mein `?utm=insta` par bhi `Hit` aaya, kyunki query cache key mein nahi thi. Doosre mein har link alag key bana, 100 ke 100 origin par gaye. **Cache key mein sirf wahi rakho jisse jawab badalta hai.**
- `riya-sweets.example` khul nahi sakta. Asli mein domain khareed kar uske `NS` records Route 53 ke bataye naam par karne padte hain.

**Nayi file, purana cache.** Do tareeke:

- File ke naam mein hash: `app.3f9a.js`. Naya code = naya naam. `Cache-Control: max-age=31536000, immutable`. `index.html` par chhota TTL. Yeh sabse achha hai.
- **Invalidation**: "yeh raasta bhool jao". Mahine ke pehle 1000 raaste muft, phir paisa. Galti sudharne ke liye rakho.

CloudFront ke ab **flat-rate plans** bhi hain (Free se shuru): CDN, WAF aur DNS ek mahine ke tay daam mein, upar ka bill nahi. Chhoti site ke liye pehle inhe dekho.

### Galti mat karna
- S3 bucket ko public karke CloudFront lagana. Log seedha S3 se utha lenge. Bucket band rakho, OAC lagao.
- Migration se pehle TTL ghatana bhool jaana. TTL 1 din tha to 1 din tak kuch log purane server par jayenge. Ek din pehle 60 second karo.
- ALB ke aage CloudFront hai par ALB sabke liye khula. Hamla karne wala WAF ko chhod kar seedha ALB par aa jayega. ALB ko private rakho (CloudFront VPC origins) ya sirf CloudFront ke IP allow karo.
- WAF ka naya niyam seedha Block par. Pehle `Count` par chalao, dekho asli users to nahi phans rahe.

### Yaad rakho
Naam Route 53 se, taala ACM se, tezi CloudFront se. API cache mat karo, bucket band rakho, file ka naam badlo.

### Practice
Q8.1 `riya.in` par ALB lagana hai. CNAME ya alias, aur kyun?
Q8.2 `Edge` mein language ka dhyan rakho: `/home` Hindi aur English mein alag hai. Cache key kaise badlegi?
Q8.3 Weighted records banao: 90 purane ALB par, 10 naye par. Moto se padh kar dikhao.
Q8.4 Deploy ke baad kuch users ko safed screen aati hai: `app.old.js` 404. Kya hua, kaise rokoge?
Q8.5 Response header mein `x-cache: Miss from cloudfront` har baar aata hai. 4 kaaran socho.

## Revision Test 2

R2.1 `r7g.xlarge` ko tukdon mein samjhao. Redis jaisi app ke liye theek hai?
R2.2 Server ko S3 padhna hai. Teen tareeke likho, sabse kharab se sabse achhe tak.
R2.3 Subnet public hai ya private, kaise pata karoge? Naam par bharosa kyun nahi?
R2.4 SG aur NACL mein teen farak.
R2.5 Mahine ka bill: NAT 100 dollar. Zyada-tar traffic S3 ka hai. Kya karoge, ek line mein?
R2.6 ASG mein `HealthCheckType` EC2 hai. App atak gayi par machine on hai. Kya hoga?
R2.7 CloudFront ke liye certificate Mumbai mein banaya. Dikh nahi raha. Kyun?
R2.8 Client ko timeout aa raha hai. Doosre client ko "connection refused". Dono mein kahan dekhoge?

## Project 2: Mohalla Naksha

**Goal:** Teen parat wala network ek command mein banane, jaanchne aur **mitane** wala auzaar. Jaanch wala hissa asli company ke VPC par bhi kaam aayega.

**Kaise dikhega:**

```text
$ python mohalla.py banao
6 galliyan, 3 taale, 1 NAT
$ python mohalla.py jaancho
[OK]     data galliyon ka internet raasta nahi
[KHATRA] db: 5432 poori duniya ke liye khula
[KAMI]   app-b ka NAT doosre AZ mein hai
$ python mohalla.py safai
sab mit gaya
```

**Niyam:**

- 2 AZ, 3 parat: public, app, data. CIDR code se niklein, haath se nahi.
- Har cheez par `project` ka tag. Safai sirf usi tag par chale.
- Jaanch AWS se padh kar ho, banane wale code ki variables se nahi.
- Safai sahi kram mein. Do baar chalao to bhi error nahi.
- Tests: ek theek mohalla, ek bigada hua, ek safai ke baad khaali.

**Steps:**

1. `banao(project)`: Chapter 6 ka code, tag ke saath.
2. `jaancho(project)`: data galli ka raasta, SG mein khula port, S3 endpoint hai ya nahi, NAT ka AZ.
3. `safai(project)`: NAT, Elastic IP, endpoint, security groups, subnets, route tables, IGW, VPC. Kram khud socho.
4. Bigaado: db ka port duniya ko kholo. Jaanch pakadni chahiye.
5. `mock_aws` par tests.

**Extra challenge:** Bill ka andaza jodo: NAT, Elastic IP aur interface endpoints ginkar mahine ka example kharcha, rate ek dictionary mein. Rate ke saath likho ki yeh example hai.
