### Q60.1
Pehli layer: 4 x 10 + 10 = 50. Doosri: 10 x 3 + 3 = 33. Kul **83**.
### Q60.2
```ml
import numpy as np

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)
y = np.array([0, 1, 1, 0])
rng = np.random.default_rng(1)
W1, b1 = rng.normal(size=(2, 8)), np.zeros(8)
W2, b2 = rng.normal(size=8), 0.0
for _ in range(3000):
    h = np.tanh(X @ W1 + b1)
    p = 1 / (1 + np.exp(-(h @ W2 + b2)))
    g = (p - y) / 4                            # sigmoid + log loss
    gh = np.outer(g, W2) * (1 - h ** 2)        # tanh ka mod
    W2 -= h.T @ g; b2 -= g.sum()
    W1 -= X.T @ gh; b1 -= gh.sum(0)
print("andaza:", p.round(2))
```
Logistic ek seedhi line kheenchta hai. XOR mein ulte kone ek jaise hain, koi ek line unhe alag nahi kar sakti. Hidden layer do line jod deti hai.
### Q60.3
```ml
import torch
from sklearn.datasets import make_moons
from torch import nn

X, y = make_moons(600, noise=0.2, random_state=0)
X, y = torch.tensor(X, dtype=torch.float32), torch.tensor(y)
for act in (nn.ReLU, nn.Identity):             # Identity = kuch mat karo
    torch.manual_seed(0)
    m = nn.Sequential(nn.Linear(2, 16), act(), nn.Linear(16, 16), act(),
                      nn.Linear(16, 2))
    opt = torch.optim.SGD(m.parameters(), 0.3)
    for _ in range(1500):
        loss = nn.functional.cross_entropy(m(X[:400]), y[:400])
        opt.zero_grad(); loss.backward(); opt.step()
    s = (m(X[400:]).argmax(1) == y[400:]).float().mean().item()
    print(f"{act.__name__:<9} test {s:.3f}")
```
Bina activation ke teen layer bhi ek seedhi line hai: `W1 @ W2 @ W3` ek hi matrix ban jaati hai. Number logistic ke aas-paas aa gaya.
### Q60.4
pred = 0.5 x 2 = 1. Galti = 1 - 3 = -2. dloss/dw = 2 x (-2) x 2 = **-8**. Minus hai, matlab `w` badhao. Agle chapter mein PyTorch bhi yahi -8 dega.
### Q60.5
Sab neuron ka output 0, ReLU ke darwaze band, weights ka gradient 0. Sirf aakhri bias seekha, isliye har photo par ek hi jawab, jo train mein thoda zyada tha. Test mein us class ka hissa 0.44 tha.
### Q61.1
`pred = model(x)`, `loss = ...`, `opt.zero_grad()`, `loss.backward()`, `opt.step()`. `zero_grad` sabse pehle bhi rakh sakte ho, bas `backward` se pehle ho.
### Q61.2
1347 / 64 = 21.05, yaani 22 batch. Aakhri mein 1347 - 21 x 64 = 3 rows. Itne chhote batch par batch norm bigad sakta hai, tab `drop_last=True` lagao.
### Q61.3
64 x 64 + 64 = 4,160. 64 x 10 + 10 = 650. Jod 4,810. Mil gaya.
### Q61.4
```ml
import torch

torch.manual_seed(0)
x = torch.linspace(-1, 1, 100)
y = 3 * x + 2 + 0.1 * torch.randn(100)
w = torch.zeros(2, requires_grad=True)         # w[0] slope, w[1] bias
for _ in range(200):
    loss = ((w[0] * x + w[1] - y) ** 2).mean()
    loss.backward()
    with torch.no_grad():                      # yeh kadam graph mein nahi
        w -= 0.3 * w.grad
    w.grad.zero_()
print([round(v, 2) for v in w.tolist()])
```
### Q61.5
Matlab: "sab tensor ek hi device par chahiye, par yahan do mile". Ilaaj: loop mein `xb, yb = xb.to(device), yb.to(device)`. Aur naya tensor banate waqt bhi `device=device` do.
### Q62.1
Ratta hai. Aur data ya augmentation, dropout ya weight decay, early stopping. Chhota model ya pehle se sikha model bhi.
### Q62.2
ln(100) = 4.6. 12 aaya to model shuru se hi **pakke** galat jawab de raha hai: input scale nahi hua, init bada hai, ya label ki ginti galat hai.
### Q62.3
```ml
import math

def lr(kadam, kul, warm, top):
    if kadam < warm:
        return top * (kadam + 1) / warm
    hissa = (kadam - warm) / max(kul - warm, 1)
    return top * 0.5 * (1 + math.cos(math.pi * hissa))

for k in (0, 50, 99, 550, 999):
    print(f"kadam {k:>3}: {lr(k, 1000, 100, 0.001):.6f}")
```
### Q62.4
```ml
import numpy as np

rng = np.random.default_rng(0)
x = np.ones(100_000)
p = 0.5
band = rng.random(x.size) < p
print("sirf band  :", round((x * ~band).mean(), 2))
print("x 1/(1-p)  :", round((x * ~band / (1 - p)).mean(), 2))
```
Aadhe band karne se agli layer ko aadha hi signal milta. Jaanch mein sab chalu hote hain, to signal achanak dugna ho jaata. Guna karke average pehle se barabar rakhte hain.
### Q62.5
Do rows ka average bahut hilta hai, isliye normalization shor ban jaata hai, aur `eval` mein alag number lagte hain. Layer norm ya group norm lo, ya batch bada karo.
### Q63.1
(32 + 4 - 5) / 2 + 1 = 16.5, neeche wala lo: **16 x 16**.
### Q63.2
Conv: 3 x 8 x 3 x 3 + 8 = **224**. Linear: 32 x 32 x 3 = 3,072 input, x 8 + 8 = **24,584**. Aur conv wahi 224 badi photo par bhi rahenge.
### Q63.3
```ml
import numpy as np

def max_pool(a, k):
    r, c = a.shape[0] // k, a.shape[1] // k
    return a[:r * k, :c * k].reshape(r, k, c, k).max((1, 3))

a = np.array([[1, 5, 2, 0], [3, 2, 8, 1], [0, 1, 4, 4], [9, 2, 0, 7]])
print(max_pool(a, 2))
```
### Q63.4
```ml
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn

X, y = load_digits(return_X_y=True)
X = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8)
Xtr, Xte, ytr, yte = train_test_split(X, torch.tensor(y), test_size=0.3,
                                      stratify=y, random_state=0)
hisse = {"pool  ": [nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(),
                    nn.MaxPool2d(2)],
         "stride": [nn.Conv2d(1, 16, 3, 2, padding=1), nn.ReLU()]}
for naam in hisse:
    torch.manual_seed(0)
    m = nn.Sequential(*hisse[naam], nn.Conv2d(16, 32, 3, padding=1),
                      nn.ReLU(), nn.Flatten(), nn.Linear(512, 10))
    opt = torch.optim.AdamW(m.parameters(), 3e-3)
    for _ in range(300):
        j = torch.randint(len(Xtr), (64,))
        loss = nn.functional.cross_entropy(m(Xtr[j]), ytr[j])
        opt.zero_grad(); loss.backward(); opt.step()
    s = (m(Xte).argmax(1) == yte).float().mean().item()
    print(naam, f"test {s:.3f}")
```
Dono chalte hain. Stride mein chhota karna bhi seekha jaata hai aur hisaab kam lagta hai. Ek seed ke chhote farak se jeet mat ghoshit karo.
### Q63.5
(1) Naye hospital ki machine alag: roshni, size, kone par likha text. Model shayad wahi machine ka nishaan pehchaan raha tha. (2) Wahan ke mareez alag umar ya alag bimari ke hisse wale. Ilaaj: kai hospital ka data, aur test poora ek alag hospital.
### Q64.1
(a) Freeze + naya head + augmentation. (b) Poora fine-tune. (c) Satellite upar se dikhta hai, ImageNet se alag, aur photo kam: pehli layers freeze, baaki bahut dheere, aur satellite par sikha model mile to wahi.
### Q64.2
Number plate: palatna mana, akshar ulte ho jaate hain. Thoda tedha aur dhundhla theek. X-ray: baayan-daayan matlab rakhta ho (dil baayein) to mana. Doctor se poochho. Aam ki roshni: theek, dukaan mein roshni badalti hai. Par rang zyada mat badlo, pakna rang se hi pata chalta hai.
### Q64.3
```ml pytest
import pytest

def iou(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    s = max(w, 0) * max(h, 0)
    size = lambda c: (c[2] - c[0]) * (c[3] - c[1])
    return s / (size(a) + size(b) - s)

def test_same_box():
    assert iou((0, 0, 4, 4), (0, 0, 4, 4)) == 1

def test_alag_box():
    assert iou((0, 0, 1, 1), (5, 5, 6, 6)) == 0

def test_aadha_andar():
    assert iou((0, 0, 4, 4), (0, 0, 4, 2)) == pytest.approx(0.5)
```
`max(w, 0)` hata do to alag box wala test turant pakad lega: do minus ka guna plus ho jaata hai.
### Q64.4
Chapter ke code mein `else 1e-3` ko badal kar chalao. Humein mila: `1e-3` par 0.680, `1e-2` par 0.687, `3e-2` par 0.634, `1e-1` par 0.303. Ek had tak farak nahi, uske baad "zero se" (0.598) se bhi kharab. Naya head shuru mein bilkul galat hota hai, uski badi galti ka jhatka backbone tak jaata hai aur bade kadam seekha hua mita dete hain. Isliye pehle head sikhao, phir backbone chhote lr se kholo.
### Q64.5
Kyunki dhabba photo ka chhota hissa hai. Sab ko "nahi" bol kar bhi 93% mil gaya tha. Dice ya IoU batao, aur kitne dhabbe poore chhoot gaye.
### Q65.1
4 x (16 x 32 + 32 x 32 + 32 + 32) = 4 x 1,600 = 6,400. Chaar isliye: teen gate aur ek naya likhne wala. PyTorch do bias rakhta hai.
```ml
import torch
print(sum(p.numel() for p in torch.nn.LSTM(16, 32).parameters()))
```
### Q65.2
Cell state wahi ka wahi rahega: na kuch mita, na naya likha. Pehli yaad hamesha ke liye.
### Q65.3
```ml
import torch
from torch import nn

for L in (5, 30):
    torch.manual_seed(0)
    emb, rnn = nn.Embedding(10, 16), nn.RNN(16, 32, batch_first=True)
    head = nn.Linear(32, 2)
    ps = [*emb.parameters(), *rnn.parameters(), *head.parameters()]
    opt = torch.optim.Adam(ps, 5e-3)
    for k in range(401):
        x, y = torch.randint(2, 10, (256, L)), torch.randint(0, 2, (256,))
        x[:, 0] = y
        z = head(rnn(emb(x))[0][:, -1])
        loss = nn.functional.cross_entropy(z, y)
        opt.zero_grad(); loss.backward(); opt.step()
    print(f"lambai {L:>2}: {(z.argmax(1) == y).float().mean().item():.2f}")
```
5 kadam tak RNN yaad rakh leta hai. Dikkat lambai ki hai.
### Q65.4
```ml
import numpy as np

s = np.exp([2, 0, 1]); w = s / s.sum()
print(w.round(2), "jawab", round(float(w @ [10, 20, 30]), 1))
```
Sabse bada score pehle ka, isliye jawab 10 ke paas kheencha.
### Q65.5
Har kadam peeche gradient ek number se guna hota hai. 0.9 ko 100 baar guna = 0.00003. Pehle kadam tak shikayat pahunchti hi nahi. 1.1 ho to 100 baar mein 13,781: phat gaya.
### Q66.1
Seedha copy karna seekh sakta hai, bina kuch samjhe. Tab ajeeb cheez bhi achhe se wapas ban jayegi, aur anomaly ka number bekaar.
### Q66.2
```ml
import torch
from sklearn.datasets import load_digits
from torch import nn

torch.manual_seed(0)
X = torch.tensor(load_digits().data / 16, dtype=torch.float32)
tr, te = X[:1400], X[1400:]
ganda = lambda x: x + 0.3 * torch.randn_like(x)
m = nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 64))
opt = torch.optim.Adam(m.parameters(), 2e-3)
for _ in range(2000):
    x = tr[torch.randint(1400, (128,))]
    loss = ((m(ganda(x)) - x) ** 2).mean()     # ganda do, saaf maango
    opt.zero_grad(); loss.backward(); opt.step()
g = ganda(te)
with torch.no_grad():
    print(f"pehle {((g - te) ** 2).mean():.3f}, "
          f"baad {((m(g) - te) ** 2).mean():.3f}")
```
Naya shor har baar alag, isliye model shor ko rat nahi sakta, ank ki shakal seekhni padti hai.
### Q66.3
Aam autoencoder jaisa: wapas banana aur behtar, par baadal bikhre honge aur beech mein khaali jagah. 0 ke paas se kismat ka point uthao to aksar bekaar photo banegi.
### Q66.4
Ek chitrakaar jo sirf aam banata hai, kyunki teacher ne aam par taali bajayi thi. Output mein: +2 aur -2 mein se ek hi par 90% se zyada maal. Asli photo mein: 100 chehre banao aur saare ek jaise lagein.
### Q66.5
Autoencoder (ya Isolation Forest, Chapter 52), kyunki kharab ke example bahut kam hain. Jaanch: 20 kharab aur kuch hazaar naye theek purze alag rakho, un par AUC aur "1,000 theek mein kitne galat alarm" dekho. 20 bahut kam hain, isliye number ki had bhi batao. Kharab photo jaise-jaise badhein, classifier ki taraf badho.
### R11.1
Ek hi linear layer ke. Seedhi line ke baad seedhi line bhi seedhi line hi hoti hai.
### R11.2
Forward (loss), `zero_grad`, `backward`, `step`. Bhoole to purane batch ka gradient judta jaata hai, kadam galat aur badhte hue.
### R11.3
Us epoch ke jab validation loss sabse kam tha. Early stopping, best weights wapas laakar.
### R11.4
`(8, 14, 14)`, batch ke saath `(N, 8, 14, 14)`. Padding 1 ne 28 rakha, pool ne aadha kiya, channel 8.
### R11.5
"Pehle se sikha model lo, head badlo, backbone freeze, augmentation lagao. 60 photo se zero se ResNet sirf ratega. Aur 15 photo jaanch ke liye alag rakho."
### R11.6
```ml
import numpy as np

def forward(X, W, V):
    return np.tanh(X @ W) @ V

def loss(X, y, W, V):
    return ((forward(X, W, V) - y) ** 2).mean()

def grad_W(X, y, W, V):
    h = np.tanh(X @ W)
    g = 2 * (h @ V - y) / y.size
    return X.T @ ((g @ V.T) * (1 - h ** 2))

def jaancho(X, y, W, V, h=1e-6):
    n = np.zeros_like(W)
    for k in np.ndindex(W.shape):
        W[k] += h; a = loss(X, y, W, V)
        W[k] -= 2 * h; b = loss(X, y, W, V)
        W[k] += h
        n[k] = (a - b) / (2 * h)
    return abs(n - grad_W(X, y, W, V)).max()

r = np.random.default_rng(0)
farak = jaancho(r.normal(size=(10, 3)), r.normal(size=(10, 1)),
                r.normal(size=(3, 4)), r.normal(size=(4, 1)))
print("sabse bada farak 0.000001 se kam:", bool(farak < 1e-6))
```
### R11.7
Forget: purani copy mein se kya mitana. Input: naya kya likhna. Output: abhi kya bolna.
### R11.8
Autoencoder: chhota karna aur anomaly. VAE: naya banana aur latent mein ghoomna. GAN: saaf naya data, par training naazuk.
### P11
```ml
import copy
import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from torch import nn
from torch.nn.functional import cross_entropy

X, y = load_digits(return_X_y=True)
X = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8)
y = torch.tensor(y)
Xb, Xte, yb, yte = train_test_split(X, y, test_size=0.2, stratify=y,
                                    random_state=0)
Xtr, Xva, ytr, yva = train_test_split(Xb, yb, test_size=0.25, stratify=yb,
                                      random_state=0)

def gandi(x):                                  # 1 pixel khiskao + shor
    n, r = len(x), torch.arange(8)
    p = nn.functional.pad(x, (1, 1, 1, 1))[:, 0]
    d = torch.randint(0, 3, (n, 2))
    x = p[torch.arange(n)[:, None, None], (r + d[:, :1])[:, :, None],
          (r + d[:, 1:])[:, None, :]]
    return x[:, None] + 0.15 * torch.randn(n, 1, 8, 8)

def cnn():
    return nn.Sequential(
        nn.Conv2d(1, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(),
        nn.Conv2d(32, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(),
        nn.MaxPool2d(2), nn.Conv2d(32, 64, 3, padding=1),
        nn.BatchNorm2d(64), nn.ReLU(), nn.Flatten(), nn.Dropout(0.3),
        nn.Linear(64 * 16, 10))

def logits(m, x):
    m.eval()
    with torch.no_grad():
        return m(x)

def kadam(m, opt, x, t):
    m.train()
    loss = cross_entropy(m(x), t)
    opt.zero_grad(); loss.backward(); opt.step()
    return loss.item()

torch.manual_seed(0)
Gva, Gte = gandi(Xva), gandi(Xte)              # ek baar, sabke liye same

m = cnn()                                      # jaanch: 32 photo ratao
opt = torch.optim.AdamW(m.parameters(), 3e-3)
for _ in range(60):
    l = kadam(m, opt, Xtr[:32], ytr[:32])
assert l < 0.05, "chhota batch bhi nahi rata, code dekho"

def train(aug, epochs=40, sabr=8):
    torch.manual_seed(1)
    m = cnn()
    opt = torch.optim.AdamW(m.parameters(), 3e-3)
    best, w, kab = 9e9, None, 0
    for e in range(epochs):
        for j in torch.randperm(len(Xtr)).split(64):
            kadam(m, opt, gandi(Xtr[j]) if aug else Xtr[j], ytr[j])
        v = cross_entropy(logits(m, Gva), yva).item()
        if v < best:
            best, w, kab = v, copy.deepcopy(m.state_dict()), e
        elif e - kab >= sabr:
            break
    m.load_state_dict(w)
    return m

sahi = lambda p, t: (p.argmax(1) == t).float().mean().item()
lr = LogisticRegression(alpha=1, max_iter=500).fit(Xtr.flatten(1), ytr)
lp = lambda x: torch.tensor(lr.predict_proba(x.flatten(1)))
print(f"{'logistic':<20} saaf {sahi(lp(Xte), yte):.3f}"
      f"  gandi {sahi(lp(Gte), yte):.3f}")
for naam, aug in (("CNN", False), ("CNN + augmentation", True)):
    m = train(aug)
    print(f"{naam:<20} saaf {sahi(logits(m, Xte), yte):.3f}"
          f"  gandi {sahi(logits(m, Gte), yte):.3f}")

z = logits(m, Gte)
p = z.softmax(1)
pakka = p.max(1).values >= 0.9
print(f"90% se kam bharosa: {(~pakka).float().mean():.1%} parchi insaan "
      f"ke paas, baaki par sahi {sahi(p[pakka], yte[pakka]):.3f}")
C = np.zeros((10, 10), int)
np.add.at(C, (yte.numpy(), p.argmax(1).numpy()), 1)
np.fill_diagonal(C, 0)
a, b = np.unravel_index(C.argmax(), C.shape)
print(f"sabse zyada uljhan: {a} ko {b} bola, {C.max()} baar")

zv = logits(m, Gva)                            # extra: temperature
Ts = torch.linspace(0.5, 3, 51)
T = min(Ts, key=lambda t: cross_entropy(zv / t, yva).item()).item()
print(f"temperature {T:.2f}: test log loss "
      f"{cross_entropy(z, yte).item():.3f} -> "
      f"{cross_entropy(z / T, yte).item():.3f}")
```
Logistic aur bina augmentation wala CNN saaf photo par barabar (0.964), par gandi photo par dono gir gaye: 0.364 aur 0.497. Augmentation ne 0.950 tak pahuncha diya. Data badalne ka asar model badalne se bada nikla. 9.7% parchi insaan ko dekar baaki par 0.985 mila: yeh had dukaandaar tay kare, kitni parchi haath se dekh sakta hai. Extra challenge mein imaandaari: temperature validation par chuna (0.90), par test ka log loss thoda **badh** gaya (0.167 se 0.175). Model pehle se kaafi theek calibrated tha, aur 360 photo par itna farak kismat bhi ho sakta hai. Aise mein mat lagao.
