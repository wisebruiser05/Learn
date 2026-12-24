### Q51.1
- Calculator: seedha code, AI nahi.
- YouTube ki salah: ML (bade paimane par deep learning).
- Chess ka niyam wala program: AI, par ML nahi. Yeh purane daur ka AI hai.
- Photo banane wala app: GenAI, jo deep learning ke andar hai.
- Bijli bill ka andaza: ML, aksar chhota model hi kaafi.
### Q51.2
```python
def niyam(text):
    s = text.split()
    if "inaam" in s and "jeeto" in s:      # naya niyam 1
        return True
    if s[-2:] == ["free", "ho"]:           # naya niyam 2: "free ho?"
        return False
    return "free" in s or "lottery" in s

for t in ["free inaam jeeto", "inaam jeeto paisa pao",
          "kya tum kal free ho", "school ka match kal hai",
          "tum free kab ho", "muft mein phone le jao"]:
    print(f"{t:<26}", niyam(t))
```
Pehle chaar sahi ho gaye. Par "tum free kab ho" ko spam bola aur "muft mein phone le jao" ko chhod diya. Har niyam ek naya chhed chhodta hai. Isi thakan se ML paida hua.
### Q51.3
Discriminative = umpire. Gend dekh kar bolta hai: out ya not out. Khud gend nahi daal sakta. Generative = bowling machine. Usne gend ka andaaz seekha hai, isliye nayi gend daal sakti hai.
### Q51.4
Faayde: (1) mehngi training ek hi baar, phir har kaam ke liye prompt, RAG ya thodi fine-tuning kaafi. (2) Kam data mein bhi naya kaam chal jaata hai. Khatra: neev mein kami ho (bias, purani jaankari) to uske upar bane saare app mein wahi kami aati hai.
### Q51.5
```python
def chuno(niyam_saaf, data_kitna, kaam):
    if niyam_saaf:
        return "code"
    if kaam == "table":
        return "chhota ML"
    if kaam == "text" and data_kitna < 1000:
        return "LLM"
    return "deep learning" if data_kitna >= 10_000 else "chhota ML"

print(chuno(True, 0, "table"))
print(chuno(False, 5000, "table"))
print(chuno(False, 50, "text"))
print(chuno(False, 100_000, "photo"))
```
1,000 aur 10,000 humne andaze se rakhe hain, yeh koi pakka niyam nahi. Asli faisla dono tareeke chala kar, number dekh kar hota hai.
### Q52.1
Vaade bade the aur nateeje chhote. Aur system asli duniya ke badalte haalaat mein toot jaate the, jabki computer aur data bhi kam tha. Seekh: chhota vaada karo, asli data par naapo, aur demo ko launch mat samjho.
### Q52.2
```python
NIYAM = [
    ({"bukhar", "khaansi"}, "flu ka shak"),
    ({"flu ka shak", "saans mushkil"}, "turant doctor"),
    ({"turant doctor", "raat"}, "emergency number"),
]

def socho(baatein):
    pata, kaaran, badla = set(baatein), [], True
    while badla:
        badla = False
        for agar, to in NIYAM:
            if agar <= pata and to not in pata:
                pata.add(to)
                kaaran.append(to)
                badla = True
    return kaaran

print(socho(["bukhar", "khaansi", "saans mushkil", "raat"]))
print(socho(["bukhar", "khaansi", "saans mushkil"]))
```
Teen niyam zanjeer ki tarah chale. Loop isiliye zaroori hai: ek hi chakkar mein sab na bhi mile, agle mein mil jaata hai.
### Q52.3
```python
import difflib

JAANE = ["bukhar", "khaansi", "daane", "saans mushkil"]

def sudharo(shabd):
    mila = difflib.get_close_matches(shabd, JAANE, n=1, cutoff=0.8)
    return mila[0] if mila else shabd

for s in ["khansi", "bukhaar", "pet dard"]:
    print(s, "->", sudharo(s))
```
`cutoff` kam karoge to galat shabd bhi jud jayenge. Sehat wale system mein aise badlaav user se poochh kar hi karo.
### Q52.4
Data (ImageNet jaisi badi, label wali photo ki list), taakat (GPU), aur behtar tareeke (jaise ReLU aur dropout). 1990 mein idea tha, par teeno saath nahi the.
### Q52.5
Kuch aisa: "AGI ki ek maani hui paribhasha hi nahi hai, isliye 'pakka' bolna mushkil hai. Jaankaar log bhi sahmat nahi. Main yeh dekhunga ki aaj ka model mere kaam par kitna sahi hai."
### Q53.1
```python
print((100 * 50 + 50) + (50 * 10 + 10))
```
5,050 pehli layer mein aur 510 doosri mein.
### Q53.2
```python
import numpy as np
def chance(wazan, x, bias=-1.0):
    return 1 / (1 + np.exp(-(np.dot(wazan, x) + bias)))

sombar = [0, 1, 1]
print(f"pehle {chance([2.0, 1.0, -1.5], sombar):.0%}")
print(f"ab    {chance([2.0, 1.0, 0.0], sombar):.0%}")
```
Homework ka weight 0 kiya. 0 matlab "is baat ka koi asar nahi".
### Q53.3
```python
import numpy as np
w, b = np.array([1, 1]), -1.5
for x in ([0, 0], [0, 1], [1, 0], [1, 1]):
    print(x, int(w @ np.array(x) + b > 0))
```
Dono haan ho tabhi jod 1.5 ke paar jaata hai. Bahut saare aur weights bhi chalenge, jaise 2, 2 aur -3.
### Q53.4
```python
import numpy as np
z = np.array([1000.0, 1001.0])
with np.errstate(over="ignore", invalid="ignore"):
    e = np.exp(z)
    print("bina:", e, e / e.sum())
e = np.exp(z - z.max())
print("saath:", (e / e.sum()).round(2))
```
`exp(1000)` itna bada hai ki computer use `inf` likhta hai, aur `inf / inf` = `nan`. Max ghatane se jawab wahi rehta hai, kyunki softmax ko sirf farak se matlab hai.
### Q53.5
Parameter (model seekhta hai): bias, weight. Hyperparameter (tum chunte ho): layers ki ginti, learning rate, batch size.
### Q54.1
Ek epoch mein 1000 / 50 = 20 kadam. 4 epoch mein 80.
### Q54.2
```python
def sikhao(lr, kadam=6):
    w = 0.0
    out = []
    for _ in range(kadam):
        w -= lr * sum(2 * x * (w * x - 2 * x) for x in (1, 2, 3)) / 3
        out.append(round(w, 2))
    return out

for lr in (0.2, 0.21, 0.22):
    print(lr, sikhao(lr))
```
0.2 par weight idhar-udhar koodta hua 2 ke paas aa raha hai. 0.22 par har kood badi hoti ja rahi hai. Is sawaal mein had 0.214 ke aas-paas hai (2 bhaag 9.33). Asli network mein had pehle se pata nahi hoti, isliye kai learning rate aazmate hain.
### Q54.3
```python
import math
loss = -math.log(1 / 1000)
print(round(loss, 2), round(math.exp(loss)))
```
Perplexity theek 1000. Isiliye perplexity samajhna aasaan hai: options ki ginti. Naya, bina seekha LLM apni vocabulary jitni perplexity se shuru karta hai.
### Q54.4
```ml
import torch
from torch import nn

def chalao(wd):
    torch.manual_seed(1)
    X = torch.randn(600, 20)
    y = ((X[:, 0] + X[:, 1]) > 0).long()
    galat = torch.rand(600) < 0.15
    y[galat] = 1 - y[galat]
    net = nn.Sequential(nn.Linear(20, 64), nn.ReLU(), nn.Linear(64, 2))
    opt = torch.optim.AdamW(net.parameters(), lr=0.003, weight_decay=wd)
    for _ in range(60):
        order = torch.randperm(100)
        for i in range(0, 100, 20):
            idx = order[i:i + 20]
            loss = nn.functional.cross_entropy(net(X[idx]), y[idx])
            opt.zero_grad(); loss.backward(); opt.step()
    z = net(X)
    ok = (z.argmax(1) == y).float()
    loss = nn.functional.cross_entropy(z[300:], y[300:]).item()
    return ok[:100].mean().item(), ok[300:].mean().item(), loss

for wd in (0.0, 0.1, 5.0):
    a, b, c = chalao(wd)
    print(f"weight_decay {wd}: train {a:.0%}, test {b:.0%}, "
          f"test loss {c:.2f}")
```
0.1 se kuch khaas nahi badla. 5.0 par bhi "sahi" wahi raha, par test loss lagbhag aadha ho gaya: model ab galat jawab par kam ghamand karta hai. Itni badi value yahan is chhote data ke liye chali, asli kaam mein validation se chuno. Zyada data aksar isse bhi bada ilaaj hai.
### Q54.5
Nahi, yeh **underfitting** hai: model ne kitaab bhi nahi samjhi. Bada model lo, zyada der sikhao, learning rate jaancho, behtar features do. Data ke label bhi dekho, shayad data mein hi jawab nahi hai.
### Q55.1
Raseed ka total: OCR (phir NLP). Call ko text: STT. "Yeh bhi pasand aayega": recommendation. Gusse wala review: NLP, sentiment. Gaadi ke aage aadmi: computer vision, detection.
### Q55.2
```python
def wer(sahi, mila):
    a, b = sahi.split(), mila.split()
    d = list(range(len(b) + 1))            # a khaali: sab jodne pade
    for i, x in enumerate(a, 1):
        upar, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            upar, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1,
                                   upar + (x != y))
    return d[-1] / len(a)

print(wer("mujhe do kilo aam chahiye", "mujhe do kilo aam chahiye"))
print(wer("mujhe do kilo aam chahiye", "mujhe das kilo chahiye"))
```
Doosre mein ek shabd badla aur ek chhoota: 2 / 5. Dhyan do: "do" ka "das" sirf ek galti gini gayi, par order paanch guna ho gaya. WER bata nahi sakta ki kaunsi galti mehangi hai.
### Q55.3
```python
import numpy as np

RATE = 8000
SUR = {k: (r, c) for r, row in zip((697, 770, 852, 941),
                                   ("123", "456", "789", "*0#"))
       for k, c in zip(row, (1209, 1336, 1477))}

def suno(lehar):
    out, hz = "", np.fft.rfftfreq(800, 1 / RATE)
    for i in range(0, len(lehar), 800):
        t = np.abs(np.fft.rfft(lehar[i:i + 800]))
        bal = lambda f: t[np.abs(hz - f).argmin()]
        out += max(SUR, key=lambda k: bal(SUR[k][0]) + bal(SUR[k][1]))
    return out

t = np.arange(800) / RATE
awaaz = np.concatenate([np.sin(2 * np.pi * SUR[k][0] * t)
                        + np.sin(2 * np.pi * SUR[k][1] * t)
                        for k in "98765"])
for shor in (1.5, 5, 20, 60):
    rng = np.random.default_rng(0)
    print(shor, suno(awaaz + rng.normal(0, shor, len(awaaz))))
```
Shor badhte-badhte ek had ke baad ank galat hone lagte hain. Dhyan do: program ne kabhi "nahi suna" nahi bola, bas chup-chaap galat number diya. Asli system mein yakeen kam ho to dobara poochhna chahiye.
### Q55.4
Uski poori row 0 hai, to lambai 0 se bhaag hoga aur `nan` aayega. Naye user ko sabse mashhoor cheezein dikhao, ya shuru mein 3 pasand poochh lo. Nayi film ke saath bhi yahi dikkat hai: kisi ne dekhi hi nahi. Wahan film ki jaankari (kahani, hero) se milaan karo.
### Q55.5
Pehle LLM se 1,000-2,000 message label karao aur insaan se jaancho. Phir us data par chhota model sikhao. Dono ko ek hi test set par naapo. Chhota model paas ho to wahi chalao: 10 lakh message roz par sasta aur tez. Jo message chhote model ko samajh na aayein (yakeen kam), sirf woh LLM ko bhejo.
### R10.1
AI: samajh wale kaam machine se. ML: niyam data se seekho. Deep learning: kai paraton wale neural network se seekho. GenAI: naya text, photo, awaaz banao. LLM: text ka bada GenAI model.
### R10.2
Expert system: kaaran saaf batata hai, par nayi haalat mein chup ya galat. ML model: naye roop bhi sambhal leta hai, par kaaran batana mushkil aur achha data chahiye.
### R10.3
Saari layers mil kar ek hi seedhi (linear) layer ban jaati hain. 100 layers ka bhi utna hi dimaag jitna ek ka. XOR jaisa aasaan kaam bhi nahi hoga.
### R10.4
Overfitting. Zyada data lao, early stopping lagao, model chhota karo ya dropout/weight decay jodo.
### R10.5
```python
import math

def ce(chances, sahi):
    return -math.log(max(chances[sahi], 1e-12))

print(round(ce([0.7, 0.2, 0.1], 0), 3))
print(round(ce([1.0, 0.0], 1), 3))
```
`log(0)` error deta hai, isliye ek bahut chhoti had rakhi. PyTorch isse behtar karta hai: woh logits se seedha `log_softmax` nikaalta hai.
### R10.6
A behtar hai. Par tulna tabhi sahi hai jab dono ka tokenizer ek ho. Tokens alag honge to "agla token" hi alag cheez hai. Tab loss ko akshar ya byte par baanto.
### R10.7
STT = Speech-to-Text, call ko likhna. TTS = Text-to-Speech, station ki ghoshna. OCR = Optical Character Recognition, raseed padhna. NER = Named Entity Recognition, email se naam aur taareekh nikaalna.
### R10.8
Turing test sirf yeh dekhta hai ki baat insaan jaisi lagti hai ya nahi. Sach, suraksha aur sahi kaam alag cheezein hain. Meetha bolne wala bhi galat bol sakta hai. Bharose ke liye apne asli sawaalon par sahi ka number dikhao.
### P10
```python
import numpy as np

DATA = {
 "paisa": """refund abhi tak nahi aaya|paise do baar kat gaye
mera refund kab milega|bill mein zyada paise lage|coupon nahi laga
payment fail par paise kat gaye|paise wapas karo|bill galat hai
upi se paise kate order nahi bana|refund kam aaya hai
invoice mein galat rakam hai|cashback abhi nahi aaya""",
 "delivery": """parcel kab aayega|order abhi tak nahi pahuncha
delivery wala nahi aaya|parcel galat pate par gaya
order kahan pahuncha hai|delivery kal tak chahiye
courier ka phone nahi lagta|pata badalna hai parcel ka
delivery der se ho rahi hai|parcel raaste mein atka hai
order kab pahunchega|courier wala galat ghar gaya""",
 "kharab": """phone ki screen tooti hui hai|mixer chalu nahi hota
kapda phata hua nikla|charger kaam nahi karta
box khola to glass toota tha|ghadi band padi hai
speaker se awaaz nahi aati|cooler chalte hi band ho gaya
juta do din mein phat gaya|kursi ka pair toota hai
phone garam hokar band hota hai|mixer se dhuaan nikla""",
}
TEAM = list(DATA)
tr, va, te = [], [], []
for y, team in enumerate(TEAM):
    m = [x for l in DATA[team].split("\n") for x in l.split("|")]
    tr += [(t, y) for t in m[:8]]
    va += [(t, y) for t in m[8:10]]
    te += [(t, y) for t in m[10:]]

vocab = {w: i for i, w in enumerate(
    sorted({w for t, _ in tr for w in t.split()}))}   # sirf train se

def vec(text):
    v = np.zeros(len(vocab))
    for w in text.lower().split():
        if w in vocab:
            v[vocab[w]] = 1
    return v

def softmax(z):
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

X = np.array([vec(t) for t, _ in tr])
Y = np.eye(3)[[y for _, y in tr]]
W, b = np.zeros((len(vocab), 3)), np.zeros(3)
for _ in range(300):
    farak = softmax(X @ W + b) - Y        # cross-entropy ka gradient
    W -= 0.5 * (X.T @ farak / len(X) + 0.01 * W)      # weight decay
    b -= 0.5 * farak.mean(axis=0)

def niyam(t):
    if any(w in t for w in ("paise", "refund", "bill")):
        return 0
    return 1 if any(w in t for w in ("parcel", "delivery")) else 2

def model(t):
    p = softmax(vec(t) @ W + b)
    return int(p.argmax()), float(p.max())

ank = lambda f, d: sum(f(t) == y for t, y in d)
print(f"baseline (niyam): test par {ank(niyam, te)}/{len(te)} sahi")
print(f"model           : test par "
      f"{ank(lambda t: model(t)[0], te)}/{len(te)} sahi")

for had in (0.0, 0.4, 0.5, 0.6):          # had validation se chuno
    khud = [(model(t)[0], y) for t, y in va if model(t)[1] >= had]
    print(f"had {had}: khud sambhale {len(khud)}/{len(va)}, "
          f"sahi {sum(a == y for a, y in khud)}")

HAD = 0.5
for t in ["Mera refund abhi tak nahi aaya", "Parcel kab pahunchega",
          "Aaj mausam achha hai"]:
    team, p = model(t)
    jaane = [w for w in t.lower().split() if w in vocab]
    zor = max(jaane, key=lambda w: W[vocab[w], team], default="-")
    kahan = TEAM[team] if p >= HAD else "insaan dekhega"
    print(f"{t:<32} -> {kahan} ({p:.0%}, zor: {zor})")
```
36 message bahut kam hain, isliye test ke 6 message ka number sirf shuruaat hai. Ek message idhar-udhar hua to 17 percent badal jaata hai. Asli kaam mein kam se kam kuch sau message lo, aur jo message insaan ke paas gaye unhe roz naye training data mein jodo.
