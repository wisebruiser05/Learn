# Part 10: AI ki duniya

## 51. AI, ML, Deep Learning, GenAI: ek ghar ke log

### Kahani
Aman ke ghar mein dada ji, papa, didi aur chhoti Riya rehte hain. Bahar wale sabko "Sharma ji" bulate hain. Naam sabka sahi hai, par log alag hain. AI ke ghar mein bhi yahi hota hai. Log chatbot ko bhi "AI" bolte hain aur mausam batane wale program ko bhi. Is chapter mein hum ghar ke har sadasya se milenge.

### Matlab kya hai
- **AI** (Artificial Intelligence) = machine se woh kaam karana jisme samajh lagti hai. Sabse bada naam, poora ghar.
- **ML** (Machine Learning) = AI ka woh hissa jo niyam khud data se seekhta hai.
- **Deep Learning** = ML ka woh hissa jo bahut paraton wale neural network se seekhta hai (Chapter 53).
- **Generative AI** (GenAI) = jo naya text, photo, awaaz ya code **banata** hai.
- **LLM** = text par kaam karne wala bada generative model (Chapter 5).
- **Foundation model** = ek bada model jo bahut saare data par ek baar seekha, phir kai kaamon ki neev bana. Bade LLM iska sabse jaana-maana example hain. Photo aur awaaz ke bhi hote hain.

```text
AI (poora ghar)
 +-- niyam wale program (chess ke purane program, form ki jaanch)
 +-- ML (data se seekho)
      +-- chhote model (decision tree, linear model)
      +-- Deep learning (neural network)
           +-- pehchanne wale (photo mein billi hai?)
           +-- banane wale = GenAI (LLM, photo banane wale)
```

Do aur jodiyan jo interview mein poochhi jaati hain:

| Jodi | Pehla | Doosra |
|---|---|---|
| **Rule-based** aur **learned** | niyam insaan likhta hai | niyam data se nikalta hai |
| **Discriminative** aur **generative** | farak batata hai: spam ya nahi | poora data kaisa dikhta hai, yeh seekhta hai, isliye naya bana sakta hai |

### Code
Kaam: message **spam** (faltu prachaar) hai ya nahi. Pehle haath ke niyam, phir data se seekha hua model:

```ml
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression

spam = ["free inaam jeeto abhi", "lottery jeeto paisa lo",
        "abhi click karo inaam pao", "paisa double abhi karo"]
theek = ["kal school kitne baje hai", "maa ne khana banaya",
         "abhi match shuru hua", "homework bhej do please"]

def niyam(text):                       # rule-based
    return "free" in text or "lottery" in text

ginti = CountVectorizer()              # har shabd ki ginti
X = ginti.fit_transform(spam + theek)
model = LogisticRegression().fit(X, [1] * 4 + [0] * 4)   # learned

naye = ["free inaam jeeto", "inaam jeeto paisa pao",
        "kya tum kal free ho", "school ka match kal hai"]
for t in naye:
    p = model.predict_proba(ginti.transform([t]))[0, 1]
    print(f"{t:<24} niyam={niyam(t)!s:<6} model={p:.0%} spam")

shabd = ginti.get_feature_names_out()
wazan = sorted(zip(model.coef_[0], shabd))
print("spam ki taraf:", [s for _, s in wazan[-3:]])
```

Yeh model discriminative hai: sirf "spam ya nahi" bolta hai. Ab usi data se ek generative model. Woh har shabd ke baad ka shabd seekhta hai, isliye **naya** message bana sakta hai:

```python
import random
from collections import defaultdict

spam = ["free inaam jeeto abhi", "lottery jeeto paisa lo",
        "abhi click karo inaam pao", "paisa double abhi karo"]
agla = defaultdict(list)
for line in spam:
    s = ["<shuru>", *line.split(), "<ant>"]
    for a, b in zip(s, s[1:]):
        agla[a].append(b)

random.seed(4)
def banao():
    w, out = "<shuru>", []
    while len(out) < 8:
        w = random.choice(agla[w])
        if w == "<ant>":
            break
        out.append(w)
    return " ".join(out)

for _ in range(4):
    line = banao()
    print("naya " if line not in spam else "purana", "|", line)
```

### Line by line
- `niyam` ne "inaam jeeto paisa pao" chhod diya, kyunki usme `free` ya `lottery` nahi tha. Aur "kya tum kal free ho" ko galti se spam bola.
- Model ne dono sahi taraf rakhe: pehle ko 50% se upar, doosre ko neeche. Kisi ne use `inaam` ka niyam nahi bataya. Data se uska **wazan** (weight) nikla.
- `fit` = seekhna. `predict_proba` = kitna yakeen hai, 0 se 1.
- Doosre program ne kuch line aisi banayi jo data mein thi hi nahi. Yahi "generative" hai. LLM bhi yahi karta hai, bas bahut bade paimane par.

Kaam par kaise chunein:

| Haalat | Kya lo |
|---|---|
| niyam saaf hai aur kam badalta hai (GST ka hisaab) | seedha code, koi AI nahi |
| niyam likhna mushkil, table wala data hai | chhota ML model |
| photo, awaaz, bahut data | deep learning |
| text samajhna ya banana, data kam hai | LLM, prompt ke saath |

### Galti mat karna
Har dikkat par LLM mat lagao. Team LLM se date ka format badalwati hai, jo ek line ke code se ho jaata. LLM mehanga, dheema aur kabhi-kabhi galat hota hai. Pehle niyam wala **baseline** banao, yaani sabse saada tareeka jiska number aage ke har model ko harana hai. Baseline hi theek chal raha ho to ruk jao.

### Yaad rakho
AI ke andar ML, ML ke andar deep learning, uske andar aaj ke zyada tar GenAI aur LLM. Sabse saada cheez jo kaam kar de, wahi chuno.

### Practice
Q51.1 In sab ko sahi dabbe mein daalo: calculator, YouTube ki salah, chess ka niyam wala program, photo banane wala app, bijli bill ka andaza lagane wala model.
Q51.2 `niyam` mein do naye niyam jodo taaki chaaron naye message sahi aayein. Phir ek aisa message likho jo tumhara niyam phir bhi galat bataye.
Q51.3 "Discriminative" aur "generative" ka farak cricket ke example se samjhao.
Q51.4 Foundation model ko alag-alag kaam ke liye dobara shuru se kyun nahi sikhate? Do faayde aur ek khatra likho.
Q51.5 `chuno(niyam_saaf, data_kitna, kaam)` likho jo "code", "chhota ML", "deep learning" ya "LLM" lautaye.

## 52. AI ki kahani aur kism

### Kahani
Dadi ne aam ka ped lagaya. Do saal khoob badha. Phir sookha pada aur log bole "yeh ped bekaar hai". Dadi paani deti rahi. Kai saal baad ped aamon se lad gaya. AI ki kahani bhi aisi hi hai: garmi ka josh, lambi sardi, phir fal.

### Matlab kya hai
| Saal | Kya hua |
|---|---|
| 1950 | Alan Turing ne sawaal rakha: machine soch sakti hai? **Turing test**: likh kar baat karo. Insaan aur machine mein farak na pata chale to machine paas. |
| 1956 | Dartmouth ki workshop. "Artificial Intelligence" naam yahin se chala. |
| 1970-80 ke dashak | **Expert systems**: doctor ya engineer ke hazaaron "agar-to" niyam program mein likhe. |
| beech mein do baar | **AI winter**: vaade bade the, nateeje chhote. Paisa aur dilchaspi dono ghate. |
| 1997 | IBM ka Deep Blue shatranj mein Garry Kasparov se jeeta. |
| 2012 | **ImageNet** naam ke photo competition mein AlexNet (deep neural network, GPU par) bade farak se jeeta. Deep learning ka daur shuru. |
| 2017 | "Attention Is All You Need" paper: **Transformer** (Chapter 5, 58). |
| 2022 | **ChatGPT** aam logon ke haath mein aaya. |

2012 mein teen cheezein saath aayi: bahut data, tez GPU, aur behtar tareeke. Neural network ka idea isse bahut purana hai.

AI ki **kism**, taakat ke hisaab se:

- **Narrow AI** = kuch tay kaam karne wala. Aaj ka sab kuch zyada tar log yahin rakhte hain. LLM bahut saare kaam karta hai, isliye uski jagah par behas hoti hai.
- **AGI** (Artificial General Intelligence) = insaan jaisa har tarah ka kaam seekh aur kar lene wala. Iski ek maani hui paribhasha nahi hai. Kab aayega, aayega ya nahi, is par jaankaar log sahmat nahi hain.
- **Superintelligence** = har kaam mein sabse hoshiyar insaan se bhi bahut aage. Yeh abhi ek vichaar hai, cheez nahi.

### Code
Ek chhota expert system. Isme model nahi, sirf niyam hain, aur woh apna kaaran bhi batata hai:

```python
NIYAM = [
    ({"bukhar", "khaansi"}, "flu ka shak"),
    ({"bukhar", "daane"}, "khasra ka shak"),
    ({"flu ka shak", "saans mushkil"}, "turant doctor"),
]

def socho(baatein):
    pata, kaaran = set(baatein), []
    badla = True
    while badla:                       # jab tak naya nateeja mile
        badla = False
        for agar, to in NIYAM:
            if agar <= pata and to not in pata:
                pata.add(to)
                kaaran.append(f"{' + '.join(sorted(agar))} => {to}")
                badla = True
    return kaaran or ["mujhe nahi pata"]

for mareez in (["bukhar", "khaansi", "saans mushkil"],
               ["bukhar", "khansi"],
               ["pet dard"]):
    print(mareez)
    for k in socho(mareez):
        print("   ", k)
```

Aur ek kaam ki cheez: koi kaam AI ko dene se pehle ki jaanch.

```python
def ai_ko_dein(kaam, galti_mehangi, jaanch_aasaan, taaza_facts):
    chahiye = []
    if taaza_facts:
        chahiye.append("search ya RAG")
    if galti_mehangi:
        chahiye.append("insaan ki manzoori")
    if not jaanch_aasaan:
        chahiye.append("jaanch ka tareeka")
    return f"{kaam}: {', '.join(chahiye) or 'seedha shuru karo'}"

print(ai_ko_dein("blog ka draft", False, True, False))
print(ai_ko_dein("aaj ka sone ka bhaav", False, True, True))
print(ai_ko_dein("dawai ki matra", True, False, True))
```

### Line by line
- Pehle mareez mein do niyam ek ke baad ek chale. Pehle ka nateeja doosre ki shart bana. Ise **forward chaining** kehte hain.
- Doosre mein `khaansi` ki jagah `khansi` likha tha, bas ek akshar kam, aur system chup ho gaya. Yahi expert systems ki kamzori thi: duniya ke har roop ka niyam likhna namumkin hai.
- Par ek khoobi dekho: har jawab ka **kaaran** saaf hai. Isliye bank aur sarkari kaam mein niyam wale system aaj bhi chalte hain, aksar model ke saath jod kar.

Aaj ka AI kya kar sakta hai, kya nahi:

| Achha karta hai | Bharosa mat karo |
|---|---|
| lamba text chhota karna, anuvaad, code ka draft | bina source ke facts |
| photo aur awaaz pehchanna | bina tool ke bada ganit |
| milti-julti cheezein dhoondna | zimmedari lena: jawabdeh insaan hi hai |
| bahut saare draft jaldi banana | aisi haalat jo training se bilkul alag ho |

Yeh table badalti rehti hai. Isliye har kaam ko khud test karo, purani soch par mat chalo.

### Galti mat karna
Demo ko product mat samjho. Demo mein 5 sawaal sahi aaye, launch ke baad 5,000 alag sawaal aaye aur kai galat nikle. AI winter bhi isi se aaya tha: demo dekh kar bade vaade. Boss ko hamesha number do: "200 asli sawaalon mein itne sahi".

Doosri galti: "insaan jaisi baat karta hai, to samajhta bhi hoga". Turing test sirf baatcheet naapta hai, sach bolna ya sahi kaam karna nahi.

### Yaad rakho
AI ki kahani = josh, sardi, phir data + GPU + naye tareeke. Vaada kam, naap zyada.

### Practice
Q52.1 AI winter ke do kaaran likho. Aaj ki team unse kya seekh sakti hai?
Q52.2 Expert system mein ek niyam jodo: "turant doctor" aur "raat" ho to "emergency number". Chala kar dekho.
Q52.3 `khansi` wali galti ke liye `difflib` se sabse milta shabd dhoondo, aur system ko chalao.
Q52.4 2012 mein deep learning kyun chala, 1990 mein kyun nahi? Teen cheezein.
Q52.5 Tumhara dost bolta hai "AGI agle saal pakka". Tum do imaandaar line mein kya jawab doge?

## 53. Neural network: chhota dimaag

### Kahani
Riya ko tay karna hai ki kal picnic par jaana hai ya nahi. Teen baatein: mausam achha? dost aa rahe? homework baaki? Har baat ki **ahmiyat** alag hai. Mausam ki zyada, dost ki thodi, homework ulta kheechta hai. Riya man mein sabka jod lagati hai. Jod had se upar gaya to "chalo!". Ek neuron bas yahi karta hai.

### Matlab kya hai
- **Neuron** = input ko apne-apne wazan se guna karo, jodo, phir ek chhota function lagao.
- **Weight** (wazan) = us input ki ahmiyat. Minus bhi ho sakta hai.
- **Bias** = shuruaati jhukaav. Riya ko picnic waise hi pasand hai to bias plus.
- **Activation** = jod ke baad ka function. Iske bina kitni bhi paratein lagao, sab mil kar ek seedhi line hi rehti hain.
- **Layer** (parat) = kai neuron saath. Pehli input layer, beech ki **hidden** layers, aakhri output layer.
- **Forward pass** = input se output tak ek baar hisaab.
- **Parameters** = saare weights aur biases. Yeh training mein seekhe jaate hain. "8B model" = 8 arab parameters.
- **Hyperparameters** = jo **tum** tay karte ho: kitni layers, kitne neuron, learning rate.

| Activation | Kya karta hai | Kahan |
|---|---|---|
| **ReLU** | minus ko 0 karo, baaki waisa hi | beech ki layers |
| **Sigmoid** | kisi bhi number ko 0 se 1 mein | haan/na wala output |
| **Softmax** | kai numbers ko chance banao, jod 1 | kai mein se ek chunna, LLM ka agla token |

### Code
Riya ka neuron, phir teeno activation:

```python
import numpy as np

wazan = np.array([2.0, 1.0, -1.5])      # mausam, dost, homework
bias = -1.0

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def relu(z):
    return np.maximum(0, z)

def softmax(z):
    e = np.exp(z - z.max())             # max ghatao: bada number na phate
    return e / e.sum()

for din, x in [("ravivar", [1, 1, 0]), ("sombar", [0, 1, 1])]:
    z = wazan @ np.array(x) + bias
    print(f"{din}: jod {z:+.1f}, picnic ka chance {sigmoid(z):.0%}")

z = np.array([-2.0, 0.5, 3.0])
print("relu   ", relu(z))
print("sigmoid", sigmoid(z).round(2))
print("softmax", softmax(z).round(2), "jod", softmax(z).sum().round(2))
```

Ek akela neuron sirf seedhi line kheech sakta hai. "Dono mein se theek ek" (**XOR**) usse nahi hota. Beech mein ek layer jodo to ho jaata hai:

```python
import numpy as np

relu = lambda z: np.maximum(0, z)
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])

W1 = np.array([[1, 1], [1, 1]])         # 2 input -> 2 hidden
b1 = np.array([0, -1])
W2 = np.array([1, -2])                  # 2 hidden -> 1 output

hidden = relu(X @ W1 + b1)              # forward pass
out = hidden @ W2
for x, h, o in zip(X, hidden, out):
    print(x, "hidden", h, "->", o)

bina = (X @ W1 + b1) @ W2               # activation hata diya
print("bina activation:", bina)
print("parameters:", W1.size + b1.size + W2.size)
```

Kaam par yeh haath se nahi likhte. PyTorch mein:

```ml
import torch
from torch import nn

torch.manual_seed(0)
net = nn.Sequential(
    nn.Linear(3, 8),       # 3*8 weights + 8 bias
    nn.ReLU(),
    nn.Linear(8, 2),       # 8*2 weights + 2 bias
)
x = torch.tensor([[1.0, 1.0, 0.0], [0.0, 1.0, 1.0]])
logits = net(x)
print("input", tuple(x.shape), "output", tuple(logits.shape))
print("chance:", torch.softmax(logits, dim=-1).detach().numpy().round(2))
for naam, p in net.named_parameters():
    print(f"{naam:<9} {tuple(p.shape)} = {p.numel()}")
print("kul parameters:", sum(p.numel() for p in net.parameters()))
```

### Line by line
- Ravivar ka jod plus aaya, isliye chance 50% se upar. Sombar ka minus, isliye bahut kam.
- XOR mein hidden layer ne pehle do nayi baatein nikali: "kitne haan hain" aur "kya dono haan hain". Phir output ne unhe jod kar jawab diya.
- Activation hatate hi jawab bigad gaya: `[0,0]` par 0 aana chahiye tha, aaya 2. Kaunse bhi weights lo, bina activation yeh kaam ek seedhi line se nahi hoga.
- PyTorch wale network ne abhi kuch seekha nahi hai. Uske chance random weights se aaye hain. Seekhna Chapter 54 mein.
- `shape` padhna seekho: `(2, 3)` = 2 example, har ek mein 3 number. Kaam par sabse zyada error shape ke hi aate hain.
- `nn.Linear(8, 2)` ka weight `(2, 8)` dikhta hai: pehle output, phir input.

### Galti mat karna
Softmax do baar mat lagao. PyTorch ka `CrossEntropyLoss` andar khud softmax jaisa kaam karta hai. Network ke aakhir mein bhi softmax laga diya to code chalega, error nahi aayega, par model dheere aur kharab seekhega. Network se kachche number (**logits**) nikaalo, softmax sirf dikhane ke waqt lagao.

### Yaad rakho
Neuron = guna, jodo, activation. Parameters model seekhta hai, hyperparameters tum chunte ho.

### Practice
Q53.1 `Linear(100, 50)` ke baad `Linear(50, 10)`: kul kitne parameters? Pehle kaagaz par, phir code se.
Q53.2 Riya ko homework ki parwah nahi rahi. Kaunsa number badloge? Naya chance nikalo.
Q53.3 Ek neuron se **AND** banao (dono haan ho tabhi haan). Weights aur bias khud chuno.
Q53.4 Softmax mein `z - z.max()` hata kar `[1000, 1001]` par chalao. Kya hua, aur kyun?
Q53.5 In sab ko parameter ya hyperparameter batao: bias, layers ki ginti, learning rate, weight, batch size.

## 54. Network ko sikhana

### Kahani
Aman aankh band karke pahaad se neeche utar raha hai. Woh pair se mehsoos karta hai ki dhalaan kis taraf hai, aur us taraf ek chhota kadam rakhta hai. Phir dobara. Kadam bahut chhote to shaam ho jayegi. Bahut bade to khaai ke us paar ja girega. Model bhi aise hi seekhta hai: pahaad ki oonchai uski **galti** hai.

### Matlab kya hai
- **Loss** = galti ka number. Kam matlab behtar.
- **Cross-entropy** = "sahi jawab ko tumne kitna chance diya tha?" ka loss: `-log(chance)`. 100% diya to 0. Kam diya to bada.
- **Gradient** = dhalaan. Har weight ko thoda badhane se loss kitna badhega.
- **Gradient descent** = har weight ko dhalaan ki ulti taraf thoda khiskao.
- **Backpropagation** = saare gradients ek hi baar mein nikaalne ka tareeka, output se peeche ki taraf chalte hue.
- **Learning rate** = kadam ka size.
- **Batch** = ek kadam mein dekhe gaye kuch examples. **Epoch** = poora data ek baar dekh liya.
- **Overfitting** = sawaal rat liye, samjhe nahi. Purane par 100%, naye par kharab.
- **Train / validation / test** = padhne wali kitaab / ghar ka mock test / asli board exam.
- **Perplexity** = language model ka loss aasaan roop mein: `e` ki power loss. Matlab "agle token ke liye model kitne barabar options mein uljha hai". Kam achha hai.

### Code
Ek hi weight, haath se gradient descent:

```python
xs, ys = [1, 2, 3], [2, 4, 6]            # sahi weight 2 hai

def sikhao(lr, kadam=5):
    w, safar = 0.0, []
    for _ in range(kadam):
        # loss = average (w*x - y)^2, gradient = average 2*x*(w*x - y)
        g = sum(2 * x * (w * x - y) for x, y in zip(xs, ys)) / 3
        w -= lr * g
        safar.append(round(w, 2))
    return safar

print("lr 0.01:", sikhao(0.01))
print("lr 0.1 :", sikhao(0.1))
print("lr 0.3 :", sikhao(0.3))
```

Ab backpropagation khud likhte hain, aur PyTorch se jaanchte hain ki hamara hisaab sahi hai:

```ml
import torch

x, y = torch.tensor(1.5), torch.tensor(1.0)
a = torch.tensor(0.8, requires_grad=True)
b = torch.tensor(-0.4, requires_grad=True)

# forward: h = tanh(a*x), out = b*h, loss = (out - y)^2
h = torch.tanh(a * x)
out = b * h
loss = (out - y) ** 2

# backward haath se: peeche se aage, har kadam ka farak guna karo
d_out = 2 * (out - y)
d_b = d_out * h
d_h = d_out * b
d_a = d_h * (1 - h ** 2) * x

loss.backward()                        # PyTorch ka backpropagation
print(f"haath se: a {d_a.item():.4f}  b {d_b.item():.4f}")
print(f"PyTorch : a {a.grad.item():.4f}  b {b.grad.item():.4f}")
```

Cross-entropy aur perplexity:

```python
import math

for chance in (0.9, 0.5, 0.01):
    print(f"sahi ko {chance:.0%} diya -> loss {-math.log(chance):.2f}")

# ek vaakya ke har sahi token ko model ne yeh chance diye
diye = [0.5, 0.25, 0.5, 0.25]
loss = sum(-math.log(p) for p in diye) / len(diye)
print(f"loss {loss:.3f}, perplexity {math.exp(loss):.2f}")
```

Ab asli training loop. Data mein jaan-boojh kar 15% label galat hain, aur training data kam hai. Dekho overfitting kaisi dikhti hai:

```ml fig
import torch
from torch import nn
import matplotlib.pyplot as plt

torch.manual_seed(1)
X = torch.randn(600, 20)
y = ((X[:, 0] + X[:, 1]) > 0).long()
galat = torch.rand(600) < 0.15
y[galat] = 1 - y[galat]
Xtr, ytr = X[:100], y[:100]            # train
Xva, yva = X[100:300], y[100:300]      # validation
Xte, yte = X[300:], y[300:]            # test: aakhir tak mat chhuo

net = nn.Sequential(nn.Linear(20, 64), nn.ReLU(), nn.Linear(64, 2))
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.Adam(net.parameters(), lr=0.003)

best, best_epoch, best_w, tr, va = 9e9, 0, None, [], []
for epoch in range(60):
    order = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 20):              # batch = 20
        idx = order[i:i + 20]
        loss = loss_fn(net(Xtr[idx]), ytr[idx])
        opt.zero_grad()                           # purana gradient saaf
        loss.backward()                           # naya gradient
        opt.step()                                # ek kadam
    with torch.no_grad():
        tr.append(loss_fn(net(Xtr), ytr).item())
        va.append(loss_fn(net(Xva), yva).item())
    if va[-1] < best:
        best, best_epoch = va[-1], epoch
        best_w = {k: v.clone() for k, v in net.state_dict().items()}

def report(naam):
    with torch.no_grad():
        for hissa, X_, y_ in [("train", Xtr, ytr), ("test", Xte, yte)]:
            z = net(X_)
            sahi = (z.argmax(1) == y_).float().mean().item()
            print(f"{naam} {hissa:<5} sahi {sahi:.0%}, "
                  f"loss {loss_fn(z, y_).item():.2f}")

report("aakhri epoch")
net.load_state_dict(best_w)
report(f"best epoch {best_epoch}")

plt.figure(figsize=(6, 3.4))
plt.plot(tr, label="train loss")
plt.plot(va, label="validation loss")
plt.axvline(best_epoch, color="gray", ls="--", label="yahan ruko")
plt.xlabel("epoch"); plt.ylabel("loss"); plt.legend()
```

### Line by line
- `lr 0.01` dheere chala, `0.1` jaldi 2 ke paas pahuncha, aur `0.3` par weight har kadam par aur door bhaaga. Loss `nan` aaye ya badhta jaye to sabse pehle learning rate ghatao.
- Backpropagation mein koi jaadu nahi: har chhote kadam ka farak guna karte jao. Haath ka aur PyTorch ka jawab same aaya.
- Perplexity 2.83 ka matlab: model har token par ausatan lagbhag 3 barabar options mein uljha tha.
- Graph mein train loss neeche jaata raha, par validation loss kuch der baad **upar** mudh gaya. Wahin se ratna shuru hua.
- Aakhri epoch par train 100% hai, jabki kareeb 15% label galat the! Matlab model ne galat label bhi rat liye.
- Ab test dekho. "Sahi" ka number dono jagah lagbhag barabar hai (300 example par 2% ka farak qismat bhi ho sakta hai). Par aakhri epoch ka test **loss** kaafi zyada hai. Matlab model ab galat jawab bhi poore yakeen se de raha hai. Jahan tum chance dekh kar faisla karte ho, wahan yeh khatarnaak hai.
- Sabse achhe validation wale weights bacha kar rakhne ko **early stopping** kehte hain.
- Overfitting ke aur ilaaj: zyada data, chhota model, **dropout** (training mein kuch neuron band), **weight decay** (bade weights par jurmana).

### Galti mat karna
Test data dekh kar model mat badlo. Test par 10 baar settings badal kar sabse achha number chuna, to woh ab exam nahi, mock test ban gaya. Launch ke baad asli number neeche aayega. Settings validation se chuno, test ek baar, sabse aakhir mein.

Aur `opt.zero_grad()` mat bhoolo. PyTorch gradient ko jodta jaata hai. Bhoole to purane kadam ka asar naye mein milta rahega, aur koi error bhi nahi aayega.

### Yaad rakho
Loss dekho, dhalaan nikaalo, chhota kadam, dobara. Validation loss mudhe to ruk jao.

### Practice
Q54.1 1,000 examples, batch 50, epochs 4. Kitne kadam (steps) honge?
Q54.2 `sikhao(0.2)` aur `sikhao(0.22)` chalao. Kis had ke baad bigadta hai?
Q54.3 Model har token par 1,000 options mein barabar uljha hai. Uska loss aur perplexity kya hoga?
Q54.4 Upar ki training mein `weight_decay=0.1` ke saath `AdamW` lagao. Aakhri epoch ka test number kaisa raha?
Q54.5 Train loss bhi zyada hai aur validation bhi. Yeh overfitting hai kya? Kya karoge?

## 55. NLP, Vision, Speech: AI ki aankh aur kaan

### Kahani
Mele mein ek chacha khilaune bechte hain. Aankh se dekhte hain kaun sa bachcha ruka, kaan se sunte hain kya maanga, munh se jawab dete hain, aur haath se khilauna dete hain. Purane grahak ko dekh kar bolte hain "aapko lattoo pasand aaya tha, yeh naya dekho". Aankh, kaan, zubaan, haath aur yaad: AI ke bhi yahi alag-alag vibhaag hain.

### Matlab kya hai
**NLP** (Natural Language Processing) = insaan ki bhasha par kaam. Iske aam kaam:

| Kaam | Example |
|---|---|
| **Classification** | email spam hai? |
| **Sentiment** | review khush hai ya naraaz |
| **NER** (Named Entity Recognition) | text mein se naam, jagah, taareekh nikaalna |
| **Summarization** | lambe ko chhota karna. **Extractive** = asli lines chunna, **abstractive** = apne shabdon mein |
| **Translation** | ek bhasha se doosri |

Baaki vibhaag:

- **Computer vision** = photo samajhna: kya hai (classification), kahan hai (detection), kaunse pixel uske hain (segmentation).
- **OCR** (Optical Character Recognition) = photo mein likha hua text padhna.
- **Speech-to-text** (STT) = awaaz se text. **Text-to-speech** (TTS) = text se awaaz.
- **Robotics** = dekho, socho, haath-pair hilao, phir dekho. Agent loop (Chapter 23) jaisa, par asli duniya mein, jahan "undo" nahi hota.
- **Recommendation** = kise kya pasand aayega.

Pehle har kaam ka alag model banta tha. Ab ek LLM NLP ke kai kaam prompt se kar deta hai. Phir bhi chhote model zinda hain: tez, saste, aur roz karodon baar chalne layak.

### Code
**NLP:** naam-pata nikaalna (seedhe pattern se) aur extractive summary:

```python
import re
from collections import Counter

text = ("Riya ne 12 March 2026 ko Pune se cycle mangayi. Cycle ka brake "
        "kharab nikla. Dukaan ne cycle badalne se mana kiya. Mausam "
        "achha tha. Riya ko cycle ke paise wapas chahiye.")

PATTERN = {
    "TAAREEKH": r"\b\d{1,2} (?:March|April|May) \d{4}\b",
    "JAGAH": r"\b(?:Pune|Delhi|Kochi)\b",
    "NAAM": r"\b(?:Riya|Aman|Dadi)\b",
}
for label, p in PATTERN.items():
    print(label, sorted(set(re.findall(p, text))))

vaakya = re.split(r"(?<=\.) ", text)
chhodo = {"ne", "ko", "se", "ka", "ke", "tha", "kiya"}
gin = Counter(w for w in re.findall(r"\w+", text.lower())
              if w not in chhodo)

def ank(v):                                  # zaroori shabd kitne hain
    w = [x for x in re.findall(r"\w+", v.lower()) if x not in chhodo]
    return sum(gin[x] for x in w) / len(w)

top = sorted(vaakya, key=ank, reverse=True)[:2]
print("Summary:", " ".join(v for v in vaakya if v in top))
```

**Vision:** computer ke liye photo bas numbers ka grid hai. Kinara dhoondne wala filter, aur haath ke likhe ank padhne wala chhota OCR:

```ml
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

photo = np.zeros((5, 6))
photo[:, 3:] = 9                          # baayan kaala, daayan safed
filt = np.array([[-1, 1]])                # padosi pixel ka farak
kinara = np.array([[(photo[r, c:c + 2] * filt).sum() for c in range(5)]
                   for r in range(5)])
print("kinara yahan hai:\n", kinara[:2].astype(int))

d = load_digits()                         # 8x8 ki 1797 chhoti photo
print("photo:", d.images.shape)
for row in d.images[0]:
    print("".join("#" if v > 8 else "." for v in row))
Xtr, Xte, ytr, yte = train_test_split(
    d.data / 16, d.target, test_size=0.3, random_state=0)
m = LogisticRegression(max_iter=2000).fit(Xtr, ytr)
print(f"naye ank par sahi: {m.score(Xte, yte):.1%}")
```

**Awaaz:** awaaz hawa ki lehar hai, computer ke liye numbers ki lambi list. Phone ke har button ki do khaas sur (frequency) hoti hain. Pehle number se awaaz banao, phir awaaz se number padho:

```python
import numpy as np

RATE = 8000                                # 1 second mein 8000 number
SUR = {k: (r, c) for r, row in zip((697, 770, 852, 941),
                                   ("123", "456", "789", "*0#"))
       for k, c in zip(row, (1209, 1336, 1477))}

def bolo(number):                          # chhota "text-to-speech"
    t = np.arange(800) / RATE
    return np.concatenate([np.sin(2 * np.pi * SUR[k][0] * t)
                           + np.sin(2 * np.pi * SUR[k][1] * t)
                           for k in number])

def suno(lehar):                           # chhota "speech-to-text"
    out = ""
    for i in range(0, len(lehar), 800):
        taakat = np.abs(np.fft.rfft(lehar[i:i + 800]))
        hz = np.fft.rfftfreq(800, 1 / RATE)
        bal = lambda f: taakat[np.abs(hz - f).argmin()]
        out += max(SUR, key=lambda k: bal(SUR[k][0]) + bal(SUR[k][1]))
    return out

rng = np.random.default_rng(0)
awaaz = bolo("98765")
shor = awaaz + rng.normal(0, 1.5, len(awaaz))
print("numbers:", len(awaaz), "| pehle 3:", awaaz[:3].round(2))
print("saaf awaaz :", suno(awaaz))
print("shor wali  :", suno(shor))
```

**Recommendation:** milte-julte logon ki pasand se salah:

```python
import numpy as np

film = ["Cricket", "Bhoot", "Hasi", "Jaasoos"]
R = np.array([[5, 1, 4, 0],                # 0 = abhi nahi dekhi
              [5, 0, 5, 2],                # har row ek insaan
              [1, 5, 1, 5]])
log = ["Riya", "Aman", "Dadi"]

def salah(i):
    A = R / np.linalg.norm(R, axis=1, keepdims=True)
    paas = A @ A[i]                        # cosine similarity
    paas[i] = 0
    nahi_dekhi = np.where(R[i] == 0)[0]
    ank = {}
    for f in nahi_dekhi:
        dekha = R[:, f] > 0
        ank[film[f]] = round(float(paas[dekha] @ R[dekha, f]
                                   / paas[dekha].sum()), 1)
    return log[int(paas.argmax())], ank

for i in (0, 1):
    print(log[i], "jaisa:", *salah(i))
```

### Line by line
- NER ka pattern sirf wahi naam pakdega jo list mein hain. Asli duniya mein trained model ya LLM lagta hai, kyunki "Pushpa" naam bhi ho sakta hai aur film bhi.
- Summary ne mausam wali line chhod di, kyunki uske shabd baaki text mein nahi aate.
- Filter jahan 0 se 9 hua wahin bada number deta hai. CNN (vision ka purana mashhoor network) aise hi filters khud seekhta hai.
- Awaaz mein shor milane par bhi number sahi padhe gaye, kyunki **FFT** (lehar ko suron mein todne wala hisaab) mein asli sur sabse oonche rehte hain. Asli STT bhi pehle awaaz ko suron ki tasveer (**spectrogram**) mein badalta hai, phir neural network lagata hai.
- Riya ko Aman jaisa paaya, isliye uski pasand ka zyada asar pada.

Kaam par naapne ke tareeke alag hain: STT ke liye **WER** (Word Error Rate, kitne shabd galat), detection ke liye box kitna overlap hua, recommendation ke liye log sach mein click karte hain ya nahi.

### Galti mat karna
Saaf data par test karke launch mat karo. Shaant kamre mein STT achha chalta hai, par asli call mein pankha, traffic aur Hinglish aate hi galtiyan badh jaati hain. OCR saaf scan par achha, mudi hui raseed ki photo par kharab. Apne **asli** grahakon ki photo aur awaaz (ijaazat lekar) se test set banao, aur har bhasha aur haalat ka number alag nikaalo.

### Yaad rakho
Text, photo, awaaz: machine ke liye sab numbers hain. Vibhaag alag, idea ek: numbers mein pattern.

### Practice
Q55.1 In kaamon ka vibhaag batao: raseed se total nikaalna, call ko text banana, "yeh bhi pasand aayega", review gusse wala hai, gaadi ke aage aadmi hai.
Q55.2 `wer(sahi, mila)` likho: kitne shabd badle, jude ya chhoote, bhaag sahi shabdon ki ginti.
Q55.3 `shor` ko 1.5 se 20 karo. Number ab bhi sahi aate hain?
Q55.4 Naya user aaya jisne kuch nahi dekha. `salah` kyun tootegi, aur kya dikhaoge? Is dikkat ka naam **cold start** hai.
Q55.5 Roz 10 lakh message ka sentiment chahiye. LLM ya chhota model? Kaise tay karoge?

## Revision Test 10

R10.1 AI, ML, deep learning, GenAI, LLM: ek-ek line mein farak batao, bade se chhote.
R10.2 Expert system aur ML model: har ek ki ek khoobi aur ek kamzori.
R10.3 Neural network se saare activation hata do to kya hoga?
R10.4 Ek model ka train accuracy 99%, validation 70% hai. Dikkat ka naam aur teen ilaaj.
R10.5 `ce(chances, sahi)` likho jo softmax ke baad ke chances aur sahi index se cross-entropy de, aur chance 0 ho to bhi na toote.
R10.6 Language model A ki perplexity 12, B ki 30, dono usi text par. Kaun behtar? Kya yeh tulna hamesha sahi hai?
R10.7 STT, TTS, OCR, NER: poora naam aur ek-ek asli kaam.
R10.8 "Humara chatbot Turing test paas karta hai, isliye bharosa karo." Isme kya galat hai?

## Project 10: Shikayat Chhaantne Wali Machine

**Goal:** Company ko roz grahakon ke message aate hain. Ek program banao jo har message ko sahi team tak bheje: `paisa`, `delivery` ya `kharab`. Aur jab yakeen na ho to insaan ko de.

**Kaise dikhega:**

```text
baseline (niyam): test par 2/6 sahi
model           : test par 6/6 sahi
Mera refund abhi tak nahi aaya      -> paisa
Parcel kab pahunchega               -> delivery
Aaj mausam achha hai                -> insaan dekhega
```

**Niyam:**

- Sirf numpy se. Softmax wala network khud likho, taaki Chapter 53 aur 54 pakke ho jayein.
- Data teen hisson mein baanto: train, validation, test.
- Pehle haath ke niyam wala baseline banao, uska number likho.
- Model ka sabse bada chance had se kam ho to `insaan dekhega`.
- Had validation se chuno, test se nahi.

**Steps:**

1. Har team ke 12 message likho. Shabdon ki list (vocabulary) sirf train se banao.
2. Message ko ginti wale vector mein badlo.
3. Weights 0 se shuru karo, 300 kadam gradient descent chalao.
4. Baseline aur model dono ka test number nikaalo.
5. Kai had aazmao: kitne message machine ne khud sambhale, aur unme kitne sahi the.

**Extra challenge:** Har faisle ke saath batao ki kis shabd ne sabse zyada zor lagaya. Grahak seva wali team isi se bharosa karegi.
