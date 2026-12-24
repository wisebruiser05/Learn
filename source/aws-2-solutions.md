### Q5.1
```python
import re

def kholo(t):
    aage, size = t.split(".")
    m = re.fullmatch(r"([a-z]+?)(\d+)([a-z-]*)", aage)
    return {"parivar": m[1], "peedhi": int(m[2]),
            "extra": m[3], "size": size}

for t in ("c7gn.2xlarge", "t4g.small", "m5.large"):
    print(t, kholo(t))
```
`g` = Graviton (ARM), `n` = tez network. Kuch khaas naam (jaise `u-6tb1`) is dhaanche mein nahi aate.
### Q5.2
- (a) Savings Plans. 2 saal ka saboot hai ki chalta rahega. Thoda kam commit karo, baaki on-demand.
- (b) Spot. Ruk gaya to dobara kar lenge. Queue se kaam uthao taaki adhoora kaam wapas line mein jaye.
- (c) On-demand. Abhi pata nahi. 1-2 mahine naapo, phir commit.
- (d) Spot. Test dobara chal sakta hai.

### Q5.3
```python
import nakli
import boto3

ec2 = boto3.client("ec2")

def practice_wale():
    pages = ec2.get_paginator("describe_instances").paginate(Filters=[
        {"Name": "tag:project", "Values": ["practice"]},
        {"Name": "instance-state-name",
         "Values": ["pending", "running", "stopping", "stopped"]}])
    return [i["InstanceId"] for p in pages
            for r in p["Reservations"] for i in r["Instances"]]

def safai(pakka=False):
    ids = practice_wale()
    print(len(ids), "milenge.", "Mita diye" if pakka and ids
          else "Sirf dikhaya")
    if pakka and ids:
        ec2.terminate_instances(InstanceIds=ids)

ami = ec2.describe_images(Owners=["amazon"])["Images"][0]["ImageId"]
for project, n in (("practice", 2), ("dukaan", 1)):
    ec2.run_instances(
        ImageId=ami, InstanceType="t3.micro", MinCount=n, MaxCount=n,
        TagSpecifications=[{"ResourceType": "instance", "Tags": [
            {"Key": "project", "Value": project}]}])
safai()
safai(pakka=True)
safai()
```
### Q5.4
1. `sudo cat /var/log/cloud-init-output.log`: script kahan ruki, aakhri line kya hai.
2. `systemctl status dukaan`: service bani, chal rahi hai?
3. `journalctl -u dukaan -n 50`: app ki apni error.
4. `ss -ltnp`: kaunse port par kaun sun raha hai. `127.0.0.1` par sun raha hai to bahar se nahi dikhega.
5. `curl localhost:8000/health`: andar se chalta hai to galti SG ya load balancer mein hai.
6. Role ki ijaazat: `aws sts get-caller-identity`, phir woh command jo app chalati hai.

Theek karke script badlo, naya server banao. Haath ka ilaaj agli baar gayab hoga.
### Q5.5
```python
on_demand = 100 * 10
spot = 100 * 1.20 * 3
print(on_demand, spot, f"bachat {1 - spot / on_demand:.0%}")
```
### Q6.1
```python
from ipaddress import ip_network

tukde = list(ip_network("10.0.0.0/16").subnets(new_prefix=20))
print(len(tukde), tukde[0], tukde[1], tukde[-1])
print("kaam ke pate:", tukde[0].num_addresses - 5)
```
### Q6.2
1. App subnet ki route table: `0.0.0.0/0` NAT ki taraf hai?
2. NAT khud **public** subnet mein hai, uske paas Elastic IP hai, aur us subnet ka raasta IGW ko hai?
3. SG ka **outbound** 443 khula hai? (Default mein sab khula hota hai, par kisi ne band kiya ho.)
4. NACL: bahar 443, aur andar jawab ke liye 1024-65535.

DNS bhi dekho: `nslookup pypi.org`. Naam hi nahi khula to baaki sab bekaar.
### Q6.3
```python
import nakli
import boto3

ec2 = boto3.client("ec2")

def khule(theek=(80, 443)):
    for p in ec2.get_paginator("describe_security_groups").paginate():
        for g in p["SecurityGroups"]:
            for n in g["IpPermissions"]:
                duniya = (any(r["CidrIp"] == "0.0.0.0/0"
                              for r in n["IpRanges"])
                          or any(r["CidrIpv6"] == "::/0"
                                 for r in n.get("Ipv6Ranges", [])))
                se, tak = n.get("FromPort"), n.get("ToPort")
                if duniya and not (se == tak and se in theek):
                    yield g["GroupName"], ("sab port" if se in (None, -1)
                                           else f"{se}-{tak}")

for naam, port in (("web", 443), ("purana", 22), ("db", 5432)):
    g = ec2.create_security_group(GroupName=naam, Description=naam)
    ec2.authorize_security_group_ingress(
        GroupId=g["GroupId"], IpProtocol="tcp", CidrIp="0.0.0.0/0",
        FromPort=port, ToPort=port)
print(list(khule()))
```
IPv6 ka `::/0` log bhool jaate hain. Woh bhi poori duniya hai.
### Q6.4
Lambda ko VPC ke private subnets se jodo aur use apna SG do. Database ke SG mein us SG ko 5432 par haan. S3 ke liye **gateway endpoint**, route table par. NAT tabhi chahiye jab Lambda ko bahar ki internet API bulani ho. Doosri AWS services (Secrets Manager jaisi) chahiye to unka interface endpoint.
### Q6.5
Nahi likh sakte. SG mein sirf haan ke niyam hote hain. Raaste:

- NACL mein us IP par `Deny`, chhote number ke saath.
- HTTP ho to WAF mein IP set wala Block niyam. Yeh behtar hai, kyunki NACL ke niyam gine-chune hote hain aur hamla karne wala IP badal leta hai.

### Q7.1
```python
import math

def chahiye(abhi, cpu, target=50, kam=2, zyada=10):
    return max(kam, min(zyada, math.ceil(abhi * cpu / target)))

print(chahiye(3, 80), chahiye(3, 20))
```
Upar jaana turant, neeche aana AWS mein dheere hota hai.
### Q7.2
- Grace period chhota hai: app 2 minute mein khulti hai, jaanch pehle shuru ho gayi.
- Health check ka raasta ya port galat. App 8000 par hai, jaanch 80 par.
- App ke SG mein load balancer ka SG nahi hai, isliye jaanch pahunchti hi nahi.
- User data mein galti: app chalu hi nahi hui.

Pakadne ke liye ASG ki **activity history** padho: har terminate ka kaaran likha hota hai. Jaanch ke liye ASG ka `Terminate` process thodi der rok kar andar dekho.
### Q7.3
```python
theek = {"a": False, "b": False}
print("hamara code:", [n for n, t in theek.items() if t])
print("fail open  :", [n for n, t in theek.items() if t] or list(theek))
```
Hamara code kisi ko nahi bhejta. Load balancer sab bimaar hone par **fail open** karta hai: sabko bhejta hai, kyunki shayad jaanch hi galat ho. Isliye "saare target unhealthy, par site chal rahi hai" dekho to pehle health check ka raasta dekho.
### Q7.4
**Scheduled scaling**: roz 8:45 par min 6, 11 baje wapas 2. Target tracking saath mein rahe. Bheed roz jaisi ho to **predictive scaling** bhi hai, jo pichhle dinon se seekhta hai. Aur AMI pehle se taiyaar rakho, taaki naya server jaldi khule.
### Q7.5
(a) ALB, (b) NLB, (c) ALB, (d) NLB. Tay IP bhi chahiye aur HTTP routing bhi, to NLB ke peeche ALB laga sakte hain.
### Q8.1
Alias. `riya.in` domain ki jad (zone apex) hai aur wahan CNAME nahi lag sakta. Alias seedha ALB ke badalte IP par jawab deta hai, aur AWS cheezon par alias ki query ka paisa nahi hota.
### Q8.2
```python
class Edge:
    def __init__(self):
        self.dabba, self.origin = {}, 0

    def maango(self, url, bhasha):
        bhasha = bhasha if bhasha in ("hi", "en") else "en"
        key = (url, bhasha)
        if key not in self.dabba:
            self.origin += 1
            self.dabba[key] = f"{url} [{bhasha}]"
        return self.dabba[key]

e = Edge()
for b in ("hi", "en", "hi", "fr", "de"):
    print(b, "->", e.maango("/home", b))
print("origin:", e.origin)
```
Pehle bhasha ko do mein se ek banaya (**normalize**), phir key mein rakha. Browser ka poora `Accept-Language` header key mein daaloge to sainkdon alag copies banengi.
### Q8.3
```python
import nakli
import boto3

r = boto3.client("route53")
z = r.create_hosted_zone(Name="riya.example", CallerReference="1")
z = z["HostedZone"]["Id"]
r.change_resource_record_sets(HostedZoneId=z, ChangeBatch={"Changes": [
    {"Action": "UPSERT", "ResourceRecordSet": {
        "Name": "app.riya.example", "Type": "CNAME", "TTL": 60,
        "SetIdentifier": naam, "Weight": w,
        "ResourceRecords": [{"Value": f"{naam}.example"}]}}
    for naam, w in (("purana-alb", 90), ("naya-alb", 10))]})
for x in r.list_resource_record_sets(HostedZoneId=z)[
        "ResourceRecordSets"]:
    if "Weight" in x:
        print(x["SetIdentifier"], x["Weight"])
```
TTL chhota rakha. Naya bigde to weight 0 karke jaldi wapas aa sako.
### Q8.4
User ke browser mein ya CDN mein purana `index.html` hai, jo `app.old.js` maang raha hai. Deploy ne woh file mita di.

- Purani files turant mat mitao. Kuch din rakho (S3 lifecycle se hatao).
- `index.html` par `no-cache`, hash wali files par lamba cache.
- Upload ka kram: pehle nayi JS/CSS, **ant mein** `index.html`.

### Q8.5
- Origin `Cache-Control: no-store` ya `private` bhej raha hai aur policy uska kehna maanti hai.
- Behaviour par `CachingDisabled` laga hai, ya raasta kisi doosre behaviour se match ho raha hai.
- Cache key mein cookie, query ya header hai jo har baar badalta hai.
- Har baar alag edge par ja rahe ho, ya itne kam log aate hain ki TTL khatam ho jata hai.
- `POST` hai. Woh cache nahi hota.

### R2.1
`r` = memory wala parivar, `7` = saatvi peedhi, `g` = Graviton (ARM), `xlarge` = size. Redis memory se bharta hai aur zyada-tar ek CPU par chalta hai, isliye `r` theek hai. Khud chalane se pehle ElastiCache dekho (Chapter 12).
### R2.2
1. Sabse kharab: access key code mein.
2. Kharab: access key environment ya file mein. Lambi umar ki chaabi server par padi hai.
3. Sahi: role, instance profile se. Policy mein sirf us bucket ka `GetObject`. SDK chaabi khud leta aur badalta hai.

### R2.3
Us subnet ki route table mein `0.0.0.0/0` dekho. IGW ki taraf hai to public. Alag table na judi ho to VPC ki **main** route table lagti hai. Naam sirf tag hai, koi bhi kuch bhi likh sakta hai.
### R2.4
- SG server par, NACL poore subnet par.
- SG mein sirf Allow, NACL mein Allow aur Deny.
- SG stateful (jawab apne aap), NACL stateless (jawab ka niyam alag).
- SG sab niyam dekhta hai, NACL number ke kram se pehla match.

### R2.5
Us VPC ki route tables par S3 ka gateway endpoint lagao. Muft hai, aur S3 ka traffic NAT se hat jata hai.
### R2.6
Kuch nahi hoga. EC2 jaanch sirf machine dekhti hai. Load balancer us server ko traffic dena band kar dega, par ASG use badlega nahi. Dheere-dheere saare server aise ho sakte hain. `HealthCheckType` ko `ELB` karo.
### R2.7
CloudFront sirf `us-east-1` ke ACM certificate dekhta hai. Wahan naya maango. DNS ka saboot record aksar wahi rehta hai, to jaldi issue ho jata hai.
### R2.8
- **Timeout**: packet pahuncha hi nahi ya jawab nahi aaya. Route, SG, NACL, galat IP dekho.
- **Connection refused**: machine tak pahunch gaya, par us port par koi sun nahi raha. App chal rahi hai? Sahi port? `127.0.0.1` par to nahi sun rahi?

### P2
**Banao, jaancho, safai, ek hi file mein:**
```python file=mohalla.py
import sys
from ipaddress import ip_network
import boto3

SAB = "0.0.0.0/0"
AZ = "ab"

def ec2():
    return boto3.client("ec2")

def tags(kism, project, naam):
    return [{"ResourceType": kism, "Tags": [
        {"Key": "project", "Value": project},
        {"Key": "Name", "Value": naam}]}]

def mera(project, **aur):
    f = [{"Name": "tag:project", "Values": [project]}]
    return f + [{"Name": k.replace("_", "-"), "Values": [v]}
                for k, v in aur.items()]

def banao(project, cidr="10.0.0.0/16"):
    e = ec2()
    region = e.meta.region_name
    vpc = e.create_vpc(CidrBlock=cidr, TagSpecifications=tags(
        "vpc", project, project))["Vpc"]["VpcId"]
    gate = e.create_internet_gateway(TagSpecifications=tags(
        "internet-gateway", project, "gate"))["InternetGateway"][
        "InternetGatewayId"]
    e.attach_internet_gateway(InternetGatewayId=gate, VpcId=vpc)
    pate = ip_network(cidr).subnets(new_prefix=24)
    galli = {}
    for kism in ("public", "app", "data"):
        for az in AZ:
            galli[kism, az] = e.create_subnet(
                VpcId=vpc, CidrBlock=str(next(pate)),
                AvailabilityZone=region + az, TagSpecifications=tags(
                    "subnet", project, f"{kism}-{az}")
            )["Subnet"]["SubnetId"]
    ip = e.allocate_address(Domain="vpc", TagSpecifications=tags(
        "elastic-ip", project, "nat"))["AllocationId"]
    nat = e.create_nat_gateway(
        SubnetId=galli["public", "a"], AllocationId=ip,
        TagSpecifications=tags("natgateway", project, "nat")
    )["NatGateway"]["NatGatewayId"]
    e.get_waiter("nat_gateway_available").wait(NatGatewayIds=[nat])
    for kism, raasta in (("public", {"GatewayId": gate}),
                         ("app", {"NatGatewayId": nat}), ("data", None)):
        t = e.create_route_table(VpcId=vpc, TagSpecifications=tags(
            "route-table", project, kism))["RouteTable"]["RouteTableId"]
        if raasta:
            e.create_route(RouteTableId=t, DestinationCidrBlock=SAB,
                           **raasta)
        for az in AZ:
            e.associate_route_table(RouteTableId=t,
                                    SubnetId=galli[kism, az])
        if kism != "public":
            e.create_vpc_endpoint(
                VpcId=vpc, RouteTableIds=[t], VpcEndpointType="Gateway",
                ServiceName=f"com.amazonaws.{region}.s3",
                TagSpecifications=tags("vpc-endpoint", project,
                                       f"s3-{kism}"))
    pichhla = None
    for naam, port in (("lb", 443), ("app", 8000), ("db", 5432)):
        g = e.create_security_group(
            GroupName=f"{project}-{naam}", Description=naam, VpcId=vpc,
            TagSpecifications=tags("security-group", project, naam)
        )["GroupId"]
        p = {"IpProtocol": "tcp", "FromPort": port, "ToPort": port}
        p |= ({"UserIdGroupPairs": [{"GroupId": pichhla}]} if pichhla
              else {"IpRanges": [{"CidrIp": SAB}]})
        e.authorize_security_group_ingress(GroupId=g, IpPermissions=[p])
        pichhla = g
    return vpc

def naam_se(x):
    return next(t["Value"] for t in x["Tags"] if t["Key"] == "Name")

def jaancho(project):
    e, baat = ec2(), []
    subnets = {s["SubnetId"]: s for s in e.describe_subnets(
        Filters=mera(project))["Subnets"]}
    nats = {n["NatGatewayId"]: n for n in e.describe_nat_gateways(
        Filters=mera(project, state="available"))["NatGateways"]}
    for t in e.describe_route_tables(Filters=mera(project))[
            "RouteTables"]:
        bahar = [r for r in t["Routes"]
                 if r.get("DestinationCidrBlock") == SAB]
        for a in t["Associations"]:
            s = subnets.get(a.get("SubnetId"))
            if s is None:
                continue
            n = naam_se(s)
            if n.startswith("data") and bahar:
                baat.append(("KHATRA", f"{n}: internet ka raasta hai"))
            nat = nats.get(bahar[0].get("NatGatewayId")) if bahar else 0
            if nat and (subnets[nat["SubnetId"]]["AvailabilityZone"]
                        != s["AvailabilityZone"]):
                baat.append(("KAMI", f"{n} ka NAT doosre AZ mein hai"))
    for g in e.describe_security_groups(Filters=mera(project))[
            "SecurityGroups"]:
        for p in g["IpPermissions"]:
            khula = any(r["CidrIp"] == SAB for r in p["IpRanges"])
            if khula and p.get("FromPort") not in (80, 443):
                baat.append(("KHATRA", f"{naam_se(g)}: "
                             f"{p.get('FromPort')} poori duniya ko khula"))
    if not e.describe_vpc_endpoints(Filters=mera(project))[
            "VpcEndpoints"]:
        baat.append(("KAMI", "S3 endpoint nahi, NAT ka bill badhega"))
    return baat or [("OK", "sab theek")]

def safai(project):
    e, f = ec2(), mera(project)
    nats = [n["NatGatewayId"] for n in e.describe_nat_gateways(
        Filters=f)["NatGateways"] if n["State"] != "deleted"]
    for n in nats:
        e.delete_nat_gateway(NatGatewayId=n)
    if nats:                       # asli mein kuch minute lagte hain
        e.get_waiter("nat_gateway_deleted").wait(NatGatewayIds=nats)
    for a in e.describe_addresses(Filters=f)["Addresses"]:
        e.release_address(AllocationId=a["AllocationId"])
    ends = [v["VpcEndpointId"] for v in e.describe_vpc_endpoints(
        Filters=f)["VpcEndpoints"] if v["State"] != "deleted"]
    if ends:
        e.delete_vpc_endpoints(VpcEndpointIds=ends)
    groups = e.describe_security_groups(Filters=f)["SecurityGroups"]
    for g in groups:               # pehle ek doosre ka haath chhudao
        if g["IpPermissions"]:
            e.revoke_security_group_ingress(
                GroupId=g["GroupId"], IpPermissions=g["IpPermissions"])
    for g in groups:
        e.delete_security_group(GroupId=g["GroupId"])
    for t in e.describe_route_tables(Filters=f)["RouteTables"]:
        for a in t["Associations"]:
            e.disassociate_route_table(
                AssociationId=a["RouteTableAssociationId"])
        e.delete_route_table(RouteTableId=t["RouteTableId"])
    for s in e.describe_subnets(Filters=f)["Subnets"]:
        e.delete_subnet(SubnetId=s["SubnetId"])
    for g in e.describe_internet_gateways(Filters=f)["InternetGateways"]:
        for a in g["Attachments"]:
            e.detach_internet_gateway(
                InternetGatewayId=g["InternetGatewayId"],
                VpcId=a["VpcId"])
        e.delete_internet_gateway(
            InternetGatewayId=g["InternetGatewayId"])
    for v in e.describe_vpcs(Filters=f)["Vpcs"]:
        e.delete_vpc(VpcId=v["VpcId"])

if __name__ == "__main__":
    kaam, project = sys.argv[1], "dukaan"
    if kaam == "banao":
        banao(project)
        print("ban gaya")
    elif kaam == "jaancho":
        for level, text in jaancho(project):
            print(f"{'[' + level + ']':<9}{text}")
    elif kaam == "safai":
        safai(project)
        print("sab mit gaya")
```
```vsh
. ./nakli.sh
python mohalla.py banao
python mohalla.py jaancho
SG=$(aws ec2 describe-security-groups --output text \
  --filters Name=tag:Name,Values=db --query 'SecurityGroups[0].GroupId')
aws ec2 authorize-security-group-ingress --group-id $SG \
  --protocol tcp --port 5432 --cidr 0.0.0.0/0 > /dev/null
python mohalla.py jaancho
python mohalla.py safai
python mohalla.py safai
aws ec2 describe-vpcs --query 'length(Vpcs[?!IsDefault])'
```
**Tests:**
```python pytest
import boto3
import pytest
from moto import mock_aws
import mohalla

@pytest.fixture(autouse=True)
def aws(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "ap-south-1")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "nakli")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "nakli")
    for n in ("AWS_PROFILE", "AWS_ENDPOINT_URL"):
        monkeypatch.delenv(n, raising=False)
    with mock_aws():
        yield boto3.client("ec2")

def levels():
    return [x[0] for x in mohalla.jaancho("t")]

def test_theek_mohalla(aws):
    mohalla.banao("t")
    assert "KHATRA" not in levels()
    assert ("KAMI", "app-b ka NAT doosre AZ mein hai"
            ) in mohalla.jaancho("t")

def test_khula_db_pakda(aws):
    mohalla.banao("t")
    g = aws.describe_security_groups(Filters=[
        {"Name": "tag:Name", "Values": ["db"]}])["SecurityGroups"][0]
    aws.authorize_security_group_ingress(
        GroupId=g["GroupId"], IpProtocol="tcp", FromPort=5432,
        ToPort=5432, CidrIp="0.0.0.0/0")
    assert "KHATRA" in levels()

def test_data_ko_internet_pakda(aws):
    mohalla.banao("t")
    t = aws.describe_route_tables(Filters=[
        {"Name": "tag:Name", "Values": ["data"]}])["RouteTables"][0]
    g = aws.describe_internet_gateways()["InternetGateways"][0]
    aws.create_route(RouteTableId=t["RouteTableId"],
                     DestinationCidrBlock="0.0.0.0/0",
                     GatewayId=g["InternetGatewayId"])
    assert levels().count("KHATRA") == 2        # data-a aur data-b

def test_safai_sirf_apni(aws):
    mohalla.banao("t")
    mohalla.banao("doosra", "10.1.0.0/16")
    mohalla.safai("t")
    mohalla.safai("t")
    bache = aws.describe_vpcs(Filters=[
        {"Name": "tag:project", "Values": ["t", "doosra"]}])["Vpcs"]
    assert [v["CidrBlock"] for v in bache] == ["10.1.0.0/16"]
```
Safai ka kram hi asli seekh hai: NAT, IP, endpoint, SG, route table, subnet, gate, VPC. Ulta karoge to AWS `DependencyViolation` dega. Moto kai jagah itna sakht nahi hai. Roz ke kaam mein yeh kram Terraform khud sambhalta hai (Chapter 19).
