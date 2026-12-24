# Part 11: Deep Learning

## 60. Neural network zero se: galti peeche ki taraf bhejo

### Kahani
School ki canteen mein samosa namkeen ban gaya. Principal ne rasoiye se kaha "namak zyada". Rasoiya masala wale se bola, masala wala dukaan wale se. Har kisi ne apna-apna hissa thoda sudhaara. Agle din samosa behtar. Neural network bhi yahi karta hai: aage ki taraf jawab banta hai, phir galti ki shikayat peeche ki taraf jaati hai, aur har number apna hissa thoda badalta hai.

### Matlab kya hai
- **Neuron** = inputs ka weight se guna, jod, plus bias, phir ek mod (activation). Logistic regression (Chapter 33) ek akela neuron hi hai.
- **Layer** = kai neuron saath. **Hidden layer** = beech wali. **MLP** = aisi layers ek ke baad ek.
- **Activation** = tedhapan. Iske bina 10 layer bhi ek hi seedhi line ke barabar hain.
- **Forward pass** = input se loss tak. **Backpropagation** = chain rule (Chapter 6) se loss ka gradient har weight tak, peeche se aage.
- **Init** = shuru ke weights. Sab 0 rakho to saare neuron ek jaise hi rahenge. Bahut bade rakho to number phat jaate hain.
- **Gradient check** = ek weight ko thoda hilao, loss ka farak dekho, formula se milao.

| Activation | Kya karta hai | Kahan |
|---|---|---|
| **ReLU** | minus ko 0, plus waisa hi | hidden layers, sabse aam |
| **GELU / SiLU** | ReLU ka chikna roop | Transformer |
| **Sigmoid** | 0 se 1 | haan/nahi wala aakhri neuron |
| **Tanh** | -1 se 1 | RNN ke andar |
| **Softmax** | sab ka jod 1 | kai class wala ant |

**Init ke naam:** **Xavier** tanh/sigmoid ke liye, **He** ReLU ke liye: `std = sqrt(2 / kitne input)`. Kaam ek hi: layer dar layer number na phatein, na mitein.

### Code
Do chaand jaisa data, jise seedhi line alag nahi kar sakti. Poora network NumPy mein:

```ml file=network.py
import numpy as np

class Network:
    """input -> hidden (ReLU) -> hidden (ReLU) -> softmax"""
    def __init__(self, size, seed=0, scale=None):
        rng = np.random.default_rng(seed)
        self.W = [rng.normal(0, np.sqrt(2 / a) if scale is None else scale,
                             (a, b)) for a, b in zip(size, size[1:])]
        self.b = [np.zeros(b) for b in size[1:]]

    def forward(self, X):
        self.a = [X]                           # har layer ka output yaad
        for k, (W, b) in enumerate(zip(self.W, self.b)):
            z = self.a[-1] @ W + b
            self.a.append(np.maximum(z, 0) if k < len(self.W) - 1 else z)
        z = self.a[-1] - self.a[-1].max(1, keepdims=True)
        return np.exp(z) / np.exp(z).sum(1, keepdims=True)

    def loss(self, X, y):
        return -np.log(self.forward(X)[np.arange(len(y)), y] + 1e-12).mean()

    def backward(self, X, y):
        g = self.forward(X)
        g[np.arange(len(y)), y] -= 1           # softmax + log loss
        g /= len(y)
        dW, db = [], []
        for k in range(len(self.W) - 1, -1, -1):
            dW.insert(0, self.a[k].T @ g)
            db.insert(0, g.sum(0))
            g = (g @ self.W[k].T) * (self.a[k] > 0)   # ReLU ka darwaza
        return dW, db

    def seekho(self, X, y, lr=0.5, kadam=1000):
        for _ in range(kadam):
            for w, d in zip(self.W + self.b, sum(self.backward(X, y), [])):
                w -= lr * d
        return self
```

Pehle gradient check. Iske bina training mat chalao:

```ml
import numpy as np
from network import Network

rng = np.random.default_rng(0)
X, y = rng.normal(size=(20, 2)), rng.integers(0, 2, 20)
net = Network([2, 8, 8, 2])
dW, db = net.backward(X, y)
h = 1e-5
for layer in range(3):
    W = net.W[layer]
    W[0, 1] += h; upar = net.loss(X, y)
    W[0, 1] -= 2 * h; neeche = net.loss(X, y)
    W[0, 1] += h
    print(f"layer {layer}: backprop {dW[layer][0, 1]:+.6f}  "
          f"numeric {(upar - neeche) / (2 * h):+.6f}")
```

Ab sikhao, aur dekho kis tarah ki boundary banti hai:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
from network import Network
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

X, y = make_moons(600, noise=0.2, random_state=0)
Xtr, ytr, Xte, yte = X[:400], y[:400], X[400:], y[400:]
net = Network([2, 16, 16, 2]).seekho(Xtr, ytr)
sahi = lambda n: (n.forward(Xte).argmax(1) == yte).mean()

print(f"logistic      {LogisticRegression().fit(Xtr, ytr).score(Xte, yte):.3f}")
print(f"hamara        {sahi(net):.3f}")
m = MLPClassifier((16, 16), max_iter=800, random_state=0).fit(Xtr, ytr)
print(f"sklearn MLP   {m.score(Xte, yte):.3f}")
for naam, s in (("sab 0", 0.0), ("bahut bade", 20.0)):
    n = Network([2, 16, 16, 2], scale=s)
    shuru = n.loss(Xtr, ytr)
    n.seekho(Xtr, ytr)
    print(f"init {naam:<10} loss {shuru:6.2f} -> {n.loss(Xtr, ytr):.2f}"
          f"  test {sahi(n):.3f}")

gx, gy = np.meshgrid(np.linspace(-2, 3, 150), np.linspace(-1.5, 2, 150))
p = net.forward(np.c_[gx.ravel(), gy.ravel()])[:, 1].reshape(gx.shape)
plt.figure(figsize=(5, 3.2))
plt.contourf(gx, gy, p, levels=[0, .5, 1], alpha=.3, cmap="coolwarm")
plt.scatter(*Xte.T, c=yte, s=10, cmap="coolwarm")
```

### Line by line
- Gradient check mein teeno layer par dono number same. Ab bharosa hai ki `backward` sahi hai.
- `g[..., y] -= 1` softmax aur log loss ka milkar gradient hai: "jo bola minus jo sach tha". Logistic regression mein bhi yahi tha.
- `(self.a[k] > 0)` ReLU ka darwaza hai: jo neuron band tha, uski koi galti nahi, use shikayat nahi jaati.
- Seedhi line wale logistic ne 0.895, hamare network ne 0.960. Graph mein boundary do jagah mudti hai. sklearn ka MLP Adam se seekhta hai (Chapter 62) aur 0.975 laaya.
- Init 0: loss 0.69 par jama raha. Sab neuron ek jaise, aur ReLU ke darwaze sab band, to gradient bhi 0. 0.69 = ln(2), yaani tukka.
- Bahut bade init: loss 14 se shuru, pehle kadam itne bade ki saare ReLU hamesha ke liye band ho gaye (**dead ReLU**). Phir wahi 0.69. Dono ne test par sirf ek class boli.

### Galti mat karna
Table wale data (rows aur columns, kuch hazaar rows) par seedha neural network mat uthao. Wahan boosting (Chapter 44) aksar behtar aur bahut jaldi chalta hai. Deep learning wahan chamakta hai jahan feature banana mushkil hai: photo, awaaz, text. Aur input scale karna mat bhoolna: network gradient descent se seekhta hai, Chapter 29 wali baat yahan aur bhi sach hai.

### Yaad rakho
Forward se loss, backward se gradient, thoda sa kadam. Activation tedhapan deta hai, achhi init shuruaat.

### Practice
Q60.1 Network `[4, 10, 3]` mein kitne number seekhe jaate hain (weights + bias)?
Q60.2 `Network` se XOR sikhao: `[[0,0],[0,1],[1,0],[1,1]]`, jawab `[0,1,1,0]`. Logistic yeh kyun nahi kar sakta?
Q60.3 ReLU hata do (activation ke bina) aur moons par test accuracy dekho.
Q60.4 Haath se: x = 2, w = 0.5, b = 0, sahi y = 3, loss = (wx + b - y) ka square. dloss/dw nikaalo.
Q60.5 Init 0 karne par test accuracy wahi kyun aayi jo sirf ek class bolne se aati?

## 61. PyTorch: gradient ab khud nikalta hai

### Kahani
Pichhle chapter mein tumne haath se roti beli: aata, belan, sab. Ab ghar mein roti maker aa gaya. Andar wahi ho raha hai, par tum sirf aata daalte ho. PyTorch bhi aisa hi hai: tum forward likhte ho, backward woh khud nikaal leta hai. Andar kya hai yeh tum jaante ho, isliye machine bigde to theek bhi kar loge.

### Matlab kya hai
- **Tensor** = NumPy array jaisa, par do taakat zyada: GPU par chal sakta hai aur apna gradient yaad rakh sakta hai.
- **Autograd** = jo hisaab kiya uski **computation graph** ban jaati hai. `loss.backward()` us par ulta chal kar har `requires_grad=True` wale ka `.grad` bhar deta hai.
- **nn.Module** = model ka dabba: layers `__init__` mein, raasta `forward` mein.
- **Dataset** = ek example kaise laana hai. **DataLoader** = unke batch banao, shuffle karo.
- **Epoch** = poora data ek baar. **Optimizer** = `.grad` dekh kar weights badalne wala.
- **train() / eval()** = kuch layers (dropout, batch norm) seekhte waqt alag chalti hain, jawab dete waqt alag.
- **Device** = kahan chale: `cpu`, `cuda` (NVIDIA GPU), `mps` (Apple ka GPU).

### Code
Tensor aur autograd, aur pichhle chapter wale Q60.4 jaisa hisaab:

```ml
import torch

x = torch.tensor([[1., 2.], [3., 4.]])
print(x.shape, x.dtype, (x @ x.T).tolist())

w = torch.tensor(0.5, requires_grad=True)
loss = (w * 2 - 3) ** 2
loss.backward()
print("gradient:", w.grad.item())
loss = (w * 2 - 3) ** 2
loss.backward()
print("bina zero kiye dobara:", w.grad.item())
with torch.no_grad():                          # yahan yaad mat rakho
    print("graph bani?", (w * 2).requires_grad)
```

Poora training loop. Haath se likhe ank, `load_digits`:

```ml
import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, Dataset

torch.manual_seed(0)
# chhota model: CPU hi theek. Bade par: "cuda" ya "mps" agar maujood ho
device = "cpu"

class Ank(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X / 16, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)
    def __len__(self):
        return len(self.y)
    def __getitem__(self, k):
        return self.X[k], self.y[k]

class Dimaag(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(64, 64), nn.ReLU(),
                                 nn.Dropout(0.2), nn.Linear(64, 10))
    def forward(self, x):
        return self.net(x)                     # logits, softmax nahi

X, y = load_digits(return_X_y=True)
Xtr, Xva, ytr, yva = train_test_split(X, y, test_size=0.25, stratify=y,
                                      random_state=0)
tr = DataLoader(Ank(Xtr, ytr), batch_size=64, shuffle=True)
va = DataLoader(Ank(Xva, yva), batch_size=256)

model = Dimaag().to(device)
opt = torch.optim.AdamW(model.parameters(), lr=3e-3)
loss_fn = nn.CrossEntropyLoss()

def jaancho():
    model.eval()                               # dropout band
    sahi = 0
    with torch.no_grad():
        for xb, yb in va:
            sahi += (model(xb.to(device)).argmax(1).cpu() == yb).sum().item()
    return sahi / len(va.dataset)

print(f"seekhne se pehle: {jaancho():.2f}")
for epoch in range(1, 16):
    model.train()                              # dropout chalu
    kul = 0
    for xb, yb in tr:
        xb, yb = xb.to(device), yb.to(device)
        loss = loss_fn(model(xb), yb)          # 1 forward
        opt.zero_grad()                        # 2 purana gradient saaf
        loss.backward()                        # 3 backward
        opt.step()                             # 4 kadam
        kul += loss.item() * len(yb)
    if epoch in (1, 5, 15):
        print(f"epoch {epoch:>2}: train loss {kul / len(tr.dataset):.3f}"
              f"  validation {jaancho():.3f}")

torch.save(model.state_dict(), "ank.pt")       # sirf weights
naya = Dimaag()
naya.load_state_dict(torch.load("ank.pt", weights_only=True))
naya.eval(); model.eval()
x = torch.tensor(Xva[:3] / 16, dtype=torch.float32)
print("load ke baad same jawab:", torch.equal(naya(x), model(x)))
print("parameters:", sum(p.numel() for p in model.parameters()))
```

Kaunsa device? Yeh teen line har script mein kaam aati hain:

```ml norun
import torch

device = ("cuda" if torch.cuda.is_available()
          else "mps" if torch.backends.mps.is_available() else "cpu")
print("device:", device)
```

Iska output har computer par alag hoga, isliye yahan nahi dikhaya.

### Line by line
- Gradient -8 aaya, Chapter 6 ke chain rule jaisa: 2 x (1 - 3) x 2. Dobara `backward` par -16 ho gaya: PyTorch gradient **jodta** hai, mitata nahi. Isliye har batch par `zero_grad()`.
- Seekhne se pehle 0.09, yaani 10 mein se 1 ka tukka. 15 epoch baad validation 0.967.
- Model logits deta hai, softmax nahi. `CrossEntropyLoss` ko wahi chahiye.
- `state_dict()` mein sirf weights hain. Load karne ke liye wahi class pehle banani padti hai. Isliye model ka code bhi weights ke saath Git mein rakho.
- Parameters 4,810: 64 x 64 + 64 pehli layer, 64 x 10 + 10 doosri.
- Chhote model ko GPU par bhejna aksar **dheema** hota hai, data le jaane mein hi samay lagta hai. Pehle CPU par naapo.
- Apni machine par seed ek hi rakhne par bhi alag computer ya alag version par aakhri ank thoda alag aa sakta hai.

**TensorFlow aur Keras kahan hain?** **TensorFlow** Google ka deep learning auzaar hai, PyTorch ka bada bhai-padosi. Purani company ke code mein bahut milega. **Keras** uske upar ki aasaan chaadar thi. Ab Keras 3 TensorFlow, JAX **ya PyTorch**, teeno par chalta hai. **JAX** = NumPy jaisa, par gradient aur tez compile ke saath. Yahan TensorFlow install nahi hai, sirf shakal dekho:

```python norun
import keras
model = keras.Sequential([keras.layers.Dense(64, activation="relu"),
                          keras.layers.Dense(10, activation="softmax")])
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
model.fit(X_train, y_train, epochs=5, validation_split=0.2)
```

Wahi cheez jo humne loop mein likhi: forward, loss, backward, step. `fit` ne chhupa li. Is book ki PyTorch samajh aa gayi to Keras padhna ek din ka kaam hai. Naya seekh rahe ho to PyTorch se shuru karo.

### Galti mat karna
Teen galtiyan jo error nahi deti, bas chupchaap number bigaadti hain:

- `CrossEntropyLoss` ko softmax ke baad ka output dena. Woh andar khud softmax karta hai, use **logits** do.
- `eval()` bhoolna: jaanch ke waqt bhi dropout neuron band karta rahega.
- `kul += loss` likhna, `.item()` ke bina. Har batch ka poora graph memory mein bacha rehta hai.

Anjaan jagah se aayi `.pt` file bina `weights_only=True` ke mat kholo: andar code chal sakta hai (Chapter 67).

### Yaad rakho
Forward, zero_grad, backward, step. Jaanch mein eval aur no_grad.

### Practice
Q61.1 In paanch ko sahi kram do: `opt.step()`, `loss = ...`, `opt.zero_grad()`, `pred = model(x)`, `loss.backward()`.
Q61.2 1,347 rows, batch 64: ek epoch mein kitne batch? Aakhri mein kitni rows?
Q61.3 `Linear(64, 64)` aur `Linear(64, 10)` ke parameters haath se gino, upar wale number se milao.
Q61.4 `y = 3x + 2 + shor` ko sirf tensor aur autograd se seekho, `nn` ke bina.
Q61.5 Model GPU par hai, data CPU par. Kaunsa error aayega (matlab batao), aur ilaaj?

## 62. Training ke gur: kab ruke, kitna tez, kahan atka

### Kahani
Aman cycle seekh raha hai. Shuru mein papa peeche se pakadte hain (warmup). Tez dhalaan par brake (chhota learning rate). Kabhi ek haath peeche bandh kar chalata hai taaki sirf ek haath par na tika rahe (dropout). Aur jab thak kar girne lage to papa bolte hain "aaj bas" (early stopping). Deep learning ki training mein bhi yahi sab gur hain.

### Matlab kya hai

| Optimizer | Soch |
|---|---|
| **SGD** | seedha gradient ke ulta |
| **Momentum** | pichhli raftaar bhi yaad, gend jaisa ludhakna |
| **Adam** | har weight ka apna kadam size, uske gradient ke itihaas se |
| **AdamW** | Adam + sahi tareeke se weight decay. Aaj ka aam chunaav |

- **Weight decay** = har kadam par weights thode chhote. Ridge (Chapter 32) wali soch.
- **Schedule** = learning rate samay ke saath badlo: shuru mein **warmup** (dheere badhao), phir **cosine** ya step se ghatao.
- **Dropout** = seekhte waqt kuch neuron kismat se band. Kisi ek par poora bharosa nahi banta. Jaanch mein sab chalu.
- **Batch norm** = har batch mein har feature ko average 0, std 1 ke paas lao. Training tez aur tikau. Batch bahut chhota ho to bigadta hai. **Layer norm** ek hi row ke andar yahi karta hai, isliye Transformer mein wahi.
- **Early stopping** = validation kuch epoch se behtar nahi hua to ruko, aur **sabse achhe** waqt ke weights wapas lao.
- **Vanishing gradient** = gehre network mein gradient peeche jaate-jaate mit jaata hai. Sigmoid mein aksar. Ilaaj: ReLU, He init, norm, skip connection.
- **Exploding gradient** = ulta, phat jaata hai, loss `nan`. Ilaaj: **gradient clipping**, chhota learning rate.

### Code
Optimizer haath se. Ek lambi patli khaai, jahan ek disha mein dhalaan 50 guna tez hai:

```ml
import numpy as np

A = np.array([1.0, 50.0])                      # loss = (x^2 + 50 y^2) / 2
def daud(naam, lr, kadam=100):
    w, m, v = np.array([10.0, 1.0]), np.zeros(2), np.zeros(2)
    for t in range(1, kadam + 1):
        g = A * w
        if naam == "sgd":
            w = w - lr * g
        elif naam == "momentum":
            m = 0.9 * m + g
            w = w - lr * m
        else:                                  # adam
            m = 0.9 * m + 0.1 * g
            v = 0.999 * v + 0.001 * g ** 2
            w = w - lr * (m / (1 - 0.9 ** t)) / (
                np.sqrt(v / (1 - 0.999 ** t)) + 1e-8)
    return (A * w ** 2).sum() / 2

for naam, lr in (("sgd", 0.03), ("sgd", 0.041), ("momentum", 0.03),
                 ("adam", 0.5)):
    print(f"{naam:<9} lr {lr:<6} 100 kadam baad loss {daud(naam, lr):.2g}")
```

Vanishing gradient dekho: 10 layer, teen tareeke. Pehli layer tak kitna gradient pahuncha?

```ml
import torch
from torch import nn

def banao(act, norm):
    torch.manual_seed(0)
    layers = []
    for _ in range(10):
        layers += [nn.Linear(32, 32)] + [nn.BatchNorm1d(32)] * norm + [act()]
    return nn.Sequential(*layers, nn.Linear(32, 1))

x = torch.randn(128, 32, generator=torch.Generator().manual_seed(1))
for naam, act, norm in (("sigmoid", nn.Sigmoid, 0), ("relu", nn.ReLU, 0),
                        ("relu + batchnorm", nn.ReLU, 1)):
    m = banao(act, norm)
    ((m(x) - 1) ** 2).mean().backward()
    pehli = m[0].weight.grad.norm().item()
    aakhri = m[-1].weight.grad.norm().item()
    print(f"{naam:<18} pehli layer {pehli:.1e}  aakhri {aakhri:.1e}")
```

Regularization aur early stopping. Sirf 200 photo, jaan-boojh kar bada model:

```ml fig
import copy
import matplotlib.pyplot as plt
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn

X, y = load_digits(return_X_y=True)
Xtr, Xva, ytr, yva = train_test_split(X / 16, y, train_size=200,
                                      stratify=y, random_state=0)
T = lambda a, d: torch.tensor(a, dtype=d)
Xtr, Xva = T(Xtr, torch.float32), T(Xva, torch.float32)
ytr, yva = T(ytr, torch.long), T(yva, torch.long)
ce = nn.CrossEntropyLoss()

def train(drop, decay, sabr=None, epochs=200):
    torch.manual_seed(0)
    m = nn.Sequential(nn.Linear(64, 256), nn.ReLU(), nn.Dropout(drop),
                      nn.Linear(256, 256), nn.ReLU(), nn.Dropout(drop),
                      nn.Linear(256, 10))
    opt = torch.optim.AdamW(m.parameters(), 2e-3, weight_decay=decay)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    best, best_w, best_e, line = 9e9, None, 0, []
    for e in range(epochs):
        m.train()
        loss = ce(m(Xtr), ytr)
        opt.zero_grad(); loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(), 1.0)   # phatne se bachao
        opt.step(); sch.step()
        m.eval()
        with torch.no_grad():
            v = ce(m(Xva), yva).item()
        line.append(v)
        if v < best:
            best, best_e, best_w = v, e, copy.deepcopy(m.state_dict())
        elif sabr and e - best_e >= sabr:
            break
    if sabr:
        m.load_state_dict(best_w)
    with torch.no_grad():
        p = m(Xva)
    return line, ce(p, yva).item(), (p.argmax(1) == yva).float().mean().item()

plt.figure(figsize=(6, 3))
for naam, args in (("kuch nahi", (0, 0)), ("dropout + decay", (0.5, 0.1)),
                   ("dropout + early stop", (0.5, 0.1, 15))):
    line, l, a = train(*args)
    print(f"{naam:<21} {len(line):>3} epoch, val loss {l:.3f}, sahi {a:.3f}")
    plt.plot(line, label=naam, lw=1.2)
plt.xlabel("epoch"); plt.ylabel("validation loss"); plt.yscale("log")
plt.legend()
```

Naya model chal nahi raha? Yeh do jaanch pehle, dono ek minute mein:

```ml
import math
import torch
from torch import nn

torch.manual_seed(0)
X, y = torch.randn(16, 20), torch.randint(0, 10, (16,))
m = nn.Sequential(nn.Linear(20, 64), nn.ReLU(), nn.Linear(64, 10))
ce = nn.CrossEntropyLoss()
print(f"shuru ka loss {ce(m(X), y).item():.2f}, "
      f"tukke ka loss ln(10) = {math.log(10):.2f}")

opt = torch.optim.Adam(m.parameters(), 0.01)
for kadam in range(1, 201):                    # ek hi batch ratao
    loss = ce(m(X), y)
    opt.zero_grad(); loss.backward(); opt.step()
print(f"16 rows rat lene ke baad loss {loss.item():.4f}")
```

### Line by line
- Khaai mein SGD ka lr 0.03 theek, 0.041 par phat gaya (4.3e+05). Had 2 / 50 = 0.04 hai, sabse tez dhalaan tay karti hai. Isliye chhoti dhalaan wali disha mein woh rengta hai: loss 0.11 par.
- Momentum ne usi lr par 0.00034 kar diya: seedhi disha mein raftaar judti hai, idhar-udhar wali kat jaati hai. Adam ka lr hi alag maapne ka hai, kyunki woh har disha mein kadam ko barabar kar deta hai.
- 10 layer sigmoid: aakhri layer par gradient 6.9, pehli par 0.0000000073. Pehli layer kuch seekhegi hi nahi. ReLU se behtar, batch norm ke saath dono barabar ke aas-paas.
- Graph mein "kuch nahi" wali line kareeb 30 epoch par sabse neeche, phir dheere-dheere upar: ratta. Dropout wali neeche rehti hai.
- Early stopping ne 96 epoch par rok kar wahi val loss diya jo 200 epoch mein mila. Aadha samay bacha. Accuracy teeno ki lagbhag same hai: itna chhota farak 1,597 photo par kismat bhi ho sakta hai. Farak loss mein saaf dikhta hai, matlab bharosa behtar hai.
- Shuru ka loss 2.38, tukke wala 2.30: theek. Ek batch ka loss 0.0002 tak gaya: code mein bada bug nahi.

### Galti mat karna
Loss neeche nahi ja raha to layers mat jodo. Is kram se chalo:

1. Ek batch dekho: shape, had, label sahi photo ke saath hai?
2. Shuru ka loss `ln(class)` ke paas hai?
3. Ek chhota batch rat pa raha hai? Nahi to code mein bug hai, model mein nahi.
4. Learning rate 10 guna kam aur 10 guna zyada karke dekho.
5. Ab poora data. Train theek, validation kharab: dropout, decay, augmentation, aur data.
6. Ek baar mein **ek** cheez badlo, aur likho kya badla (Chapter 69).

### Yaad rakho
AdamW se shuru, cosine se ghatao, early stopping se ruko. Pehle ek batch ratao.

### Practice
Q62.1 Train loss 0.02, validation 1.4. Teen ilaaj.
Q62.2 Shuru ka loss 100 class wale kaam mein lagbhag kitna hona chahiye? 12 aaya to pehla shak kis par?
Q62.3 Warmup + cosine ka `lr(kadam, kul, warm, top)` function likho aur 5 jagah chhaapo.
Q62.4 Dropout haath se: seekhte waqt 0.5 par band karo aur bache hue ko 2 se guna karo. Guna kyun?
Q62.5 Batch size 2 hai aur batch norm laga hai. Dikkat kya ho sakti hai, aur kya logey?

## 63. CNN: photo wala network

### Kahani
Riya ke paas ek chhota chaukor lens hai. Woh use poori photo par baayein se daayein khiskaati hai aur har jagah ek hi sawaal poochti hai: "yahan khadi line hai?" Doosra lens poochta hai "yahan kona hai?" In chhote jawabon ko jod kar woh bata deti hai ki photo mein 7 likha hai. 7 photo mein thoda daayein ho to bhi lens use dhoond leta hai.

### Matlab kya hai
- **Filter** (kernel) = chhota lens, jaise 3 x 3 number. Yeh number **seekhe** jaate hain.
- **Convolution** = lens har jagah rakho, guna karo, jodo. Jawab ki nayi photo = **feature map**.
- **Stride** = lens ek baar mein kitna khiske. **Padding** = kinare par 0 ki jhaalar taaki size na ghate.
- **Pooling** = 2 x 2 ka sabse bada number rakho (**max pool**). Size aadha, thoda khiskana maaf.
- **Channel** = ek jagah par kitni parat. Rangeen photo mein 3 (laal, hara, neela). Layer ke baad jitne filter utne channel.
- **Weight sharing** = ek hi lens poori photo par. Isliye MLP se bahut kam parameters.

```text
naya size = (purana + 2 * padding - filter) / stride + 1
8 x 8, filter 3, padding 1, stride 1 -> 8 x 8
```

**ResNet** = gehre CNN ka bada kadam. Layer `f(x)` ki jagah `x + f(x)` deti hai. `x` seedha aage jaata hai (**skip connection**), isliye gradient bhi seedha peeche aata hai. Isi se 50 aur 150 layer wale network seekh paaye, aur Transformer mein bhi yahi chaal hai.

### Code
Convolution khud, do lens: khadi line aur leti line:

```ml fig
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.datasets import load_digits

photo = load_digits().images[7]                # 8 x 8 ka ank 7
khadi = np.array([[1, 0, -1]] * 3)
leti = khadi.T

def conv(photo, f, stride=1, pad=0):
    p = np.pad(photo, pad)
    k = f.shape[0]
    n = (p.shape[0] - k) // stride + 1
    return np.array([[(p[r * stride:r * stride + k,
                         c * stride:c * stride + k] * f).sum()
                      for c in range(n)] for r in range(n)])

a = conv(photo, khadi, pad=1)
t = lambda z: torch.tensor(z, dtype=torch.float32)[None, None]
b = torch.nn.functional.conv2d(t(photo), t(khadi), padding=1)[0, 0]
print("size:", a.shape, "| PyTorch se same:", np.allclose(a, b.numpy()))
print("stride 2, bina padding:", conv(photo, khadi, 2).shape)
pool = a[:8, :8].reshape(4, 2, 4, 2).max((1, 3))
print("max pool ke baad:", pool.shape)

fig, ax = plt.subplots(1, 3, figsize=(6.5, 2.4))
for x, d, naam in zip(ax, (photo, abs(a), abs(conv(photo, leti, pad=1))),
                      ("photo", "khadi line lens", "leti line lens")):
    x.imshow(d, cmap="gray"); x.set_title(naam); x.axis("off")
```

Chhota CNN aur MLP, lagbhag barabar parameters. Test do baar: aam photo, aur 1 pixel khiski hui photo:

```ml
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn

X, y = load_digits(return_X_y=True)
X = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8)
y = torch.tensor(y)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y,
                                      random_state=0)
khiski = torch.roll(Xte, 1, dims=3)            # 1 pixel daayein
khiski[..., 0] = 0

def cnn():
    return nn.Sequential(
        nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(),
        nn.MaxPool2d(2),                       # 8 -> 4
        nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(),
        nn.AdaptiveMaxPool2d(1), nn.Flatten(), nn.Linear(32, 10))

def mlp():
    return nn.Sequential(nn.Flatten(), nn.Linear(64, 70), nn.ReLU(),
                         nn.Linear(70, 10))

for naam, banao in (("MLP", mlp), ("CNN", cnn)):
    torch.manual_seed(0)
    m = banao()
    opt = torch.optim.AdamW(m.parameters(), 5e-3)
    for _ in range(15):
        m.train()
        for j in torch.randperm(len(Xtr)).split(64):
            loss = nn.functional.cross_entropy(m(Xtr[j]), ytr[j])
            opt.zero_grad(); loss.backward(); opt.step()
    m.eval()
    with torch.no_grad():
        a, b = [(m(q).argmax(1) == yte).float().mean().item()
                for q in (Xte, khiski)]
    n = sum(p.numel() for p in m.parameters())
    print(f"{naam}: {n:,} parameters | aam {a:.3f} | khiski hui {b:.3f}")
```

Skip connection ka asar, 30 layer gehra network:

```ml
import torch
from torch import nn

class Block(nn.Module):
    def __init__(self, skip):
        super().__init__()
        self.f = nn.Sequential(nn.Linear(16, 16), nn.ReLU(),
                               nn.Linear(16, 16))
        self.skip = skip
    def forward(self, x):
        return x + self.f(x) if self.skip else self.f(x)

g = torch.Generator().manual_seed(0)
X = torch.randn(256, 16, generator=g)
y = (X[:, 0] * X[:, 1] > 0).long()
for skip in (False, True):
    torch.manual_seed(0)
    m = nn.Sequential(*[Block(skip) for _ in range(15)], nn.Linear(16, 2))
    opt = torch.optim.Adam(m.parameters(), 1e-3)
    for _ in range(150):
        loss = nn.functional.cross_entropy(m(X), y)
        opt.zero_grad(); loss.backward(); opt.step()
    sahi = (m(X).argmax(1) == y).float().mean().item()
    print(f"30 layer, skip={skip}: train loss {loss.item():.3f}, "
          f"sahi {sahi:.2f}")
```

### Line by line
- `khadi` lens baayein aur daayein ka farak nikaalta hai, isliye khadi kinaare par chamakta hai. `leti` upar-neeche ka farak. CNN aise lens khud dhoond leta hai.
- Hamara loop aur PyTorch same. (Kitabon ka asli "convolution" lens ko pehle palat deta hai. Deep learning mein bina palte karte hain, naam wahi chalta hai.)
- MLP aur CNN ke parameters barabar. Aam photo par 0.972 aur 0.989. Par 1 pixel khiskate hi MLP 0.435 par gir gaya, CNN 0.869 par raha. MLP ke liye har pixel ki jagah alag cheez hai. CNN lens har jagah chalata hai.
- `AdaptiveMaxPool2d(1)` poori photo mein har feature ka sabse bada jawab rakhta hai: "kahin bhi kona mila kya?"
- 30 layer bina skip: loss 0.693 = ln(2), kuch nahi seekha. Skip ke saath train par 1.00. Yeh sirf dikhata hai ki gehra network **seekh paa raha** hai, test par achha hoga yeh nahi.

### Galti mat karna
Model photo ki jagah **kuch aur** pehchaan sakta hai. Saari gaay ki photo ghaas par, saare kutte ghar mein? Model ghaas dekh kar "gaay" bolega. Galat wali 20 photo khud aankh se dekho, aur test photo alag jagah, alag phone, alag roshni ki rakho. Ek hi video ke frame train aur test dono mein mat daalo: woh leakage hai (Chapter 20).

### Yaad rakho
Chhota lens, poori photo par, wahi weights. Pool se khiskana maaf. Gehra karna ho to skip connection.

### Practice
Q63.1 32 x 32 photo, filter 5, padding 2, stride 2. Naya size?
Q63.2 `Conv2d(3, 8, 3)` mein kitne parameters? Yahi 32 x 32 rangeen photo par `Linear` se 8 neuron banate to kitne?
Q63.3 `max_pool(a, 2)` NumPy se khud likho aur ek 4 x 4 par chalao.
Q63.4 CNN mein pooling hata kar `stride=2` wala conv lagao. Accuracy dekho.
Q63.5 X-ray mein bimari pakadne wala model naye hospital mein fail hua. Do wajah socho.

## 64. Transfer learning aur Augmentation: seekha hua dobara kaam lo

### Kahani
Aman ko cricket aata hai. Baseball seekhne mein use ek hafta laga, jabki naye bachche ko mahine lage. Haath-aankh ka taalmel pehle se tha, sirf niyam naye the. Model bhi aisa hi hai: lakhon photo par kona, line, gol seekh chuka. Tumhare 100 patton ki photo ke liye use zero se shuru karwana samay aur paisa dono barbaad karna hai.

### Matlab kya hai
- **Transfer learning** = bade data par sikha model lo, apne kaam par thoda sikhao.
- **Backbone** = purana hissa jo photo se vector banata hai. **Head** = naya chhota aakhri hissa, tumhari classes ke liye.
- **Freeze** = backbone ke weights band, sirf head seekhe. Data bahut kam ho tab.
- **Fine-tune** = backbone bhi seekhe, par **bahut chhote** learning rate se.
- **Augmentation** = photo ko thoda badlo: khiskao, ghumao, roshni badlo. Label wahi rahe. Muft ka naya data. Test par **nahi**.

| Tumhara data | Kya karo |
|---|---|
| Kam, milta-julta kaam | freeze, sirf head |
| Kam, alag kaam | freeze, ya pehle ki layers freeze aur baaki dheere |
| Zyada, milta-julta | poora fine-tune |
| Bahut zyada, bilkul alag | zero se bhi soch sakte ho |

Photo ke doosre kaam:

- **Detection** = kya hai **aur kahan**, dabba (box) banao. **YOLO** poori photo ek hi baar mein dekh kar saare box bol deta hai. Naap **IoU** = do box ka saajha hissa / kul hissa. Ek hi cheez par kai box aayein to **NMS** sabse pakka rakhta hai. Poora naap **mAP**.
- **Segmentation** = har pixel ka label. **U-Net** photo ko chhota karta hai (kya hai), phir bada (kahan hai), aur beech mein skip connection se bareek jaankari seedhi bhejta hai.

### Code
Asli kaam mein yahi likhoge. `torchvision` pehle se sikhe weights download karta hai, isliye yahan chalaya nahi:

```ml norun
import torch
from torch import nn
from torchvision.models import ResNet18_Weights, resnet18

weights = ResNet18_Weights.DEFAULT
model = resnet18(weights=weights)              # ImageNet par sikha hua
for p in model.parameters():
    p.requires_grad = False                    # backbone freeze
model.fc = nn.Linear(model.fc.in_features, 5)  # naya head, 5 tarah ke patte
opt = torch.optim.AdamW(model.fc.parameters(), lr=1e-3)
taiyaari = weights.transforms()                # wahi size, wahi scaling
```

Wahi baat bina download ke, chhote roop mein. Photo ko thoda gandi karte hain: khiski hui aur shor wali. Backbone ko ank 0-4 par sikhao, wahan bahut photo hain. Naya kaam: 5-9, aur har ank ki sirf 5 photo:

```ml file=photo.py
import torch
from sklearn.datasets import load_digits
from torch import nn

def ank():                                     # 8 x 8, charon taraf jagah
    X, y = load_digits(return_X_y=True)
    X = torch.tensor(X / 16, dtype=torch.float32).view(-1, 1, 8, 8)
    return nn.functional.pad(X, (2, 2, 2, 2)), torch.tensor(y)   # 12 x 12

def gandi(x):                                  # har photo alag khiski + shor
    n, r = len(x), torch.arange(12)
    d = torch.randint(-2, 3, (n, 2))
    i, j = (r - d[:, :1]) % 12, (r - d[:, 1:]) % 12
    x = x[torch.arange(n)[:, None, None], 0, i[:, :, None], j[:, None, :]]
    return x[:, None] + 0.15 * torch.randn(n, 1, 12, 12)

def sikhao(m, X, y, groups, kadam, aug=False):
    opt = torch.optim.Adam(groups)
    for _ in range(kadam):
        j = torch.randint(len(X), (64,))
        x = gandi(X[j]) if aug else X[j]
        loss = nn.functional.cross_entropy(m(x), y[j])
        opt.zero_grad(); loss.backward(); opt.step()

def sahi(m, X, y):
    with torch.no_grad():
        return (m(X).argmax(1) == y).float().mean().item()
```

```ml
import copy
import torch
from photo import ank, gandi, sahi, sikhao
from torch import nn

def body():
    return nn.Sequential(
        nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(),
        nn.AdaptiveMaxPool2d(1), nn.Flatten())

torch.manual_seed(0)
X, y = ank()
purana = y < 5
back = body()
m = nn.Sequential(back, nn.Linear(32, 5))
sikhao(m, X[purana], y[purana],
       [{"params": m.parameters(), "lr": 5e-3}], 500, aug=True)

Xn, yn = gandi(X[~purana]), y[~purana] - 5
print("har ank ki 5 photo, 5 alag baar ka average:")
for naam in ("zero se", "freeze", "fine-tune"):
    s = []
    for seed in range(5):
        torch.manual_seed(seed)
        kram = torch.randperm(len(yn))
        thode = torch.cat([kram[yn[kram] == c][:5] for c in range(5)])
        test = kram[~torch.isin(kram, thode)]
        zero = naam == "zero se"
        b, h = body() if zero else copy.deepcopy(back), nn.Linear(32, 5)
        g = [{"params": h.parameters(), "lr": 5e-3 if zero else 1e-2}]
        if naam != "freeze":                   # backbone dheere seekhe
            g.append({"params": b.parameters(),
                      "lr": 5e-3 if zero else 1e-3})
        n = nn.Sequential(b, h)
        sikhao(n, Xn[thode], yn[thode], g, 200)
        s.append(sahi(n, Xn[test], yn[test]))
    print(f"{naam:<10} test {sum(s) / 5:.3f}")
```

Augmentation: train mein photo ko har baar thoda khiskao aur thoda shor milao:

```ml
import torch
from photo import ank, gandi, sahi, sikhao
from sklearn.model_selection import train_test_split
from torch import nn

X, y = ank()
Xtr, Xte, ytr, yte = train_test_split(X, y, train_size=300, stratify=y,
                                      random_state=0)
torch.manual_seed(9)
asli_jaisi = gandi(Xte)                        # live mein aisi aayegi
for aug in (False, True):
    torch.manual_seed(0)
    m = nn.Sequential(nn.Flatten(), nn.Linear(144, 256), nn.ReLU(),
                      nn.Linear(256, 10))
    sikhao(m, Xtr, ytr, [{"params": m.parameters(), "lr": 2e-3}], 2000, aug)
    print(f"augmentation={aug!s:<5} saaf photo {sahi(m, Xte, yte):.3f}, "
          f"gandi photo {sahi(m, asli_jaisi, yte):.3f}")
```

IoU aur NMS haath se, detection ka dil:

```ml
def iou(a, b):                                 # box = x1, y1, x2, y2
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    saajha = max(w, 0) * max(h, 0)
    size = lambda c: (c[2] - c[0]) * (c[3] - c[1])
    return saajha / (size(a) + size(b) - saajha)

def nms(boxes, had=0.5):
    bache = []
    for bharosa, box in sorted(boxes, reverse=True):
        if all(iou(box, b) < had for _, b in bache):
            bache.append((bharosa, box))
    return bache

boxes = [(0.9, (10, 10, 50, 50)), (0.8, (12, 12, 52, 52)),
         (0.7, (80, 20, 110, 60))]
print("pehle do ka IoU:", round(iou(boxes[0][1], boxes[1][1]), 2))
print("NMS ke baad:", nms(boxes))
```

Segmentation: chhota U-Net. Photo mein gol dhabba kahan hai, har pixel par haan/nahi (photo banayi hui):

```ml fig
import matplotlib.pyplot as plt
import torch
from torch import nn

torch.manual_seed(0)
def data(n):
    yy, xx = torch.meshgrid(torch.arange(24.), torch.arange(24.),
                            indexing="ij")
    c = 5 + 14 * torch.rand(n, 2, 1, 1)
    r = 2 + 3 * torch.rand(n, 1, 1)
    mask = ((xx - c[:, 0]) ** 2 + (yy - c[:, 1]) ** 2 < r ** 2).float()
    return (mask + 0.6 * torch.randn(n, 24, 24))[:, None], mask[:, None]

conv = lambda a, b: nn.Sequential(nn.Conv2d(a, b, 3, padding=1), nn.ReLU())
class UNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.neeche, self.andar = conv(1, 8), conv(8, 16)
        self.upar = nn.ConvTranspose2d(16, 8, 2, stride=2)
        self.ant = nn.Sequential(conv(16, 8), nn.Conv2d(8, 1, 1))
    def forward(self, x):
        a = self.neeche(x)                     # 24 x 24
        b = self.andar(nn.functional.max_pool2d(a, 2))     # 12 x 12
        return self.ant(torch.cat([a, self.upar(b)], 1))   # skip

m = UNet()
opt = torch.optim.Adam(m.parameters(), 5e-3)
for _ in range(250):
    x, t = data(32)
    loss = nn.functional.binary_cross_entropy_with_logits(m(x), t)
    opt.zero_grad(); loss.backward(); opt.step()

x, t = data(200)
with torch.no_grad():
    p = (m(x) > 0).float()
dice = lambda p: (2 * (p * t).sum() / (p.sum() + t.sum())).item()
print(f"pixel sahi: sab 0 bolo {(t == 0).float().mean():.3f}, "
      f"model {(p == t).float().mean():.3f}")
print(f"Dice: sab 0 {dice(t * 0):.2f}, seedhi had {dice((x > .5) * 1.):.2f},"
      f" model {dice(p):.2f}")
fig, ax = plt.subplots(1, 3, figsize=(6, 2.2))
for a, d, n in zip(ax, (x, t, p), ("photo", "sach", "model")):
    a.imshow(d[0, 0], cmap="gray"); a.set_title(n); a.axis("off")
```

### Line by line
- Har ank ki 5 photo se: zero se 0.598, freeze 0.642, fine-tune 0.680. Backbone ne 5-9 kabhi nahi dekha tha, par line aur kone pehchaanta tha.
- Fine-tune mein do learning rate: naya head tez, purana backbone 10 guna dheere. Isi ko **discriminative learning rate** kehte hain.
- Numbers chhote hain kyunki backbone bhi sirf 900 chhoti photo par sikha. Lakhon photo wale asli backbone se farak bahut bada hota hai.
- Augmentation ke bina gandi photo par 0.204, yaani lagbhag tukka. Uske saath 0.874. Saaf photo par thoda gira (0.942 se 0.926): model ab mushkil kaam seekh raha hai. Live mein jaisi photo aayegi, usi ka number dekho.
- NMS ne 0.8 wala box hataya, kyunki 0.9 wale se IoU 0.82 tha. Doosri jagah wala box bacha.
- U-Net: sab pixel ko "nahi" bolo to bhi 93.1% sahi! Isliye **Dice** (dhabbe ka milaan): sab 0 par 0.00, seedhi had par 0.35, model 0.91. Chitra mein aankh se dhabba mushkil se dikhta hai, model ne lagbhag sahi jagah aur aakaar pakda, kinaare thode kate hain.

### Galti mat karna
Pehle se sikhe model ko photo waise hi do jaise use sikhaya gaya tha: wahi size, wahi rang ka kram, wahi scaling. `weights.transforms()` isi liye hai. Galat scaling par error nahi aata, bas model bewakoof lagta hai. Aur augmentation wahi jo asli duniya mein hota hai: 6 ko ulta kar do to 9 ban jaata hai. Weights ka **licence** bhi padho: kuch sirf padhai ke liye hote hain, dukaan ke liye nahi.

### Yaad rakho
Zero se mat shuru karo. Head badlo, freeze karo, phir dheere fine-tune. Augmentation label nahi badalna chahiye.

### Practice
Q64.1 Kaunsa tareeka: (a) 80 patton ki photo, (b) 2 lakh kapdon ki photo, (c) satellite ki 300 photo.
Q64.2 Augmentation chuno ya mana karo, kaaran ke saath: gaadi ki number plate padhna, kaan ke x-ray ko left-right palatna, aam ki photo ki roshni badalna.
Q64.3 `iou` ke teen test likho: same box, alag box, aadha andar.
Q64.4 Fine-tune wale code mein backbone ka lr `1e-3` se `1e-2` aur phir `1e-1` karo. Kya hua aur kyun?
Q64.5 Segmentation mein "98% pixel sahi" boss ko kyun nahi bolna chahiye?

## 65. RNN, LSTM, Attention: yaad rakhne wale network

### Kahani
Dadi kahani suna rahi hain. Riya har vaakya ke baad apne man mein ek chhoti si yaad badalti hai: kaun, kahan, kya hua. Lambi kahani mein shuru ki baat dhundhli ho jaati hai. Phir Riya ne copy rakhi, jisme zaroori baatein likhti aur bekaar kaat deti. Aur aakhir mein samajh aaya: poori kahani likhi ho, to jawab dete waqt seedha us panne par nazar daal lo. RNN, LSTM aur attention, teeno yahi hain.

### Matlab kya hai
- **Sequence** = kram wala data: shabd, awaaz, roz ki bikri. Lambai alag-alag.
- **RNN** = ek hi chhota network, har kadam par: `nayi yaad = tanh(W * input + U * purani yaad + b)`. **Hidden state** = woh yaad.
- **Backprop through time** = galti samay mein peeche jaati hai. 100 kadam = 100 baar guna, isliye gradient mit jaata hai ya phat jaata hai.
- **LSTM** = ek alag "copy" (**cell state**) aur teen **gate** (0 se 1 ke darwaze): **forget** (kya mitaun), **input** (kya likhun), **output** (kya bolun).
- **GRU** = LSTM ka chhota roop, do gate. Aksar utna hi achha.
- **Attention** = har purane kadam ko score do, softmax karo, unka vazan wala average lo. Beech ka rasta nahi, seedha nazar.

**Transformer kyun jeete?** RNN ek-ek shabd kram se padhta hai, isliye GPU ko intezaar karna padta hai. Attention mein saare shabd ek saath. Aur 500 shabd peeche ki baat bhi ek hi kadam door. Q, K, V, multi-head, mask aur poora mini GPT AI Agents book ke Chapter 58 se 60 mein banaya hai, isliye yahan dohrayenge nahi.

RNN aaj bhi kahan: chhote device par lagataar aate sensor ke number, jahan har naya number aate hi chhoti si yaad badal kar turant jawab chahiye.

### Code
RNN ka ek kadam haath se, PyTorch se milao:

```ml
import numpy as np
import torch

torch.manual_seed(0)
rnn = torch.nn.RNN(2, 3, batch_first=True)
W, U, b1, b2 = [p.detach().numpy() for p in rnn.parameters()]
x = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]], dtype=np.float32)

h = np.zeros(3)
for t, xt in enumerate(x):
    h = np.tanh(W @ xt + b1 + U @ h + b2)
    print(f"kadam {t + 1}: yaad {h.round(3)}")
out, _ = rnn(torch.tensor(x)[None])
print("PyTorch same:", np.allclose(out[0, -1].detach().numpy(), h,
                                   atol=1e-6))
```

LSTM ka ek kadam bhi, taaki gate dikhein:

```ml
import numpy as np
import torch

torch.manual_seed(0)
lstm = torch.nn.LSTM(2, 3, batch_first=True)
W, U, b1, b2 = [p.detach().numpy() for p in lstm.parameters()]
sig = lambda z: 1 / (1 + np.exp(-z))

def kadam(x, h, c):
    i, f, g, o = np.split(W @ x + b1 + U @ h + b2, 4)
    f, i, o = sig(f), sig(i), sig(o)           # teen darwaze
    c = f * c + i * np.tanh(g)                 # copy: mitao + likho
    return o * np.tanh(c), c, f

h = c = np.zeros(3)
x = np.array([[1., 0.], [0., 1.], [1., 1.]], dtype=np.float32)
for xt in x:
    h, c, f = kadam(xt, h, c)
out, _ = lstm(torch.tensor(x)[None])
print("aakhri yaad:", h.round(3), "| forget gate:", f.round(2))
print("PyTorch same:", np.allclose(out[0, -1].detach().numpy(), h,
                                   atol=1e-6))
```

Yaad ki pariksha: pehla number yaad rakho, beech mein bahut saara shor aaye, ant mein batao. Chaar model:

```ml
import torch
from torch import nn

LAMBAI = 30
def data(n):
    x = torch.randint(2, 10, (n, LAMBAI))
    y = torch.randint(0, 2, (n,))
    x[:, 0] = y                                # jawab sirf shuru mein
    return x, y

class Yaad(nn.Module):
    def __init__(self, kism):
        super().__init__()
        self.emb = nn.Embedding(10, 16)
        self.kism = kism
        if kism == "attention":
            self.pos = nn.Parameter(torch.randn(LAMBAI, 16) * 0.1)
            self.score = nn.Linear(16, 1)      # har kadam ka score
            self.head = nn.Linear(16, 2)
        else:
            self.rnn = getattr(nn, kism.split(",")[0])(16, 32, batch_first=True)
            if kism == "LSTM, yaad khuli":     # forget gate ka bias
                with torch.no_grad():
                    self.rnn.bias_hh_l0[32:64] = 2.0
            self.head = nn.Linear(32, 2)
    def forward(self, x):
        e = self.emb(x)
        if self.kism == "attention":
            e = e + self.pos
            self.w = self.score(e).softmax(1)
            return self.head((self.w * e).sum(1))
        return self.head(self.rnn(e)[0][:, -1])

for kism in ("RNN", "LSTM", "LSTM, yaad khuli", "attention"):
    torch.manual_seed(0)
    m = Yaad(kism)
    opt = torch.optim.Adam(m.parameters(), 5e-3)
    for _ in range(400):
        x, y = data(64)
        loss = nn.functional.cross_entropy(m(x), y)
        opt.zero_grad(); loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    x, y = data(1000)
    with torch.no_grad():
        sahi = (m(x).argmax(1) == y).float().mean().item()
    print(f"{kism:<17}{LAMBAI} kadam baad yaad: {sahi:.2f}")
print("attention ka vazan pehle kadam par:",
      round(m.w[:, 0].mean().item(), 2))
```

### Line by line
- RNN ka poora raaz ek line: `tanh(W @ xt + b1 + U @ h + b2)`. Har kadam par wahi `W` aur `U`.
- LSTM mein `c = f * c + i * naya`. Agar `f` 1 ke paas ho to purani yaad bina guna-guna ke aage chali jaati hai. Yahi gradient ko bhi zinda rakhta hai.
- 30 kadam ki pariksha: RNN 0.51, yaani sikka uchhalna. Aam LSTM bhi 0.53 par atak gaya! Shuru mein forget gate 0.5 ke paas hota hai, aur 0.5 ko 30 baar guna karo to kuch nahi bachta. Jaise hi gate shuru se khula rakha (bias 2), wahi LSTM 1.00.
- Yani "LSTM lambi yaad rakhta hai" aadha sach hai. Seekhne ka mauka shuruaat par tika hai.
- Attention bina kisi jugaad ke 1.00, aur uska 0.95 vazan pehle kadam par. Usne khud dhoonda ki jawab kahan likha hai. Vazan dekh kar pata bhi chalta hai kahan dekha.

### Galti mat karna
Alag lambai ke vaakyon ko barabar karne ke liye 0 jodte hain (**padding**). Us 0 ko asli data mat samjho: "aakhri kadam" ki yaad padding ki yaad hogi. `pack_padded_sequence` ya attention **mask** lagao. Doosri galti: time series ke liye seedha LSTM. Chapter 55 ke seasonal naive aur boosting se pehle harao, tab.

### Yaad rakho
RNN chhoti yaad, LSTM copy wali yaad, attention seedhi nazar. Naya text kaam: Transformer.

### Practice
Q65.1 LSTM(input 16, hidden 32) mein kitne parameters? Formula likho, PyTorch se milao.
Q65.2 Forget gate hamesha 1 aur input gate hamesha 0 ho to cell state ka kya hoga?
Q65.3 `LAMBAI` 5 karke sirf RNN chalao. Ab yaad rehta hai?
Q65.4 Attention haath se: score `[2, 0, 1]`, values `[10, 20, 30]`. Softmax aur jawab.
Q65.5 RNN ka gradient kyun mitta hai? 0.9 ko 100 baar guna karke samjhao.

## 66. Autoencoder, VAE, GAN: seekh kar naya banao

### Kahani
Aman ko poori film 10 shabd mein likhni hai, aur Riya ko un 10 shabdon se film dobara sunani hai. Dono milkar seekhte hain ki kya likhna zaroori hai. Phir ek din Riya ne bina film dekhe khud 10 shabd likhe aur nayi kahani suna di. Pehla autoencoder hai, doosra VAE. Aur jab ek dost nakli chitra banaye, doosra pakde, aur dono behtar hote jaayein, woh GAN hai.

### Matlab kya hai
- **Autoencoder** = **encoder** (chhota karo) + **decoder** (wapas banao). Beech ka patla hissa = **bottleneck** ya **latent**. Label nahi chahiye: jawab khud input hai.
- **Reconstruction error** = wapas banaya hua asli se kitna alag. Ajeeb cheez par zyada, isliye **anomaly detection** mein kaam.
- **Denoising autoencoder** = gandi photo do, saaf maango.
- **VAE** = encoder ek point nahi, ek chhota baadal deta hai (average aur phailaav). Loss mein ek aur hissa (**KL**) baadalon ko 0 ke paas rakhta hai. Isliye 0 ke paas se koi bhi point uthao, decoder kuch theek-thaak bana deta hai.
- **GAN** = **generator** nakli banaye, **discriminator** pakde. Dono ka muqabla. Dikkat: **mode collapse**, jab generator ek hi cheez baar-baar banane lage.
- **Diffusion** = photo mein dheere-dheere shor milao, phir model ko shor hatana sikhao. Aaj ki photo banane wali duniya zyada tar isi par hai. AI Agents book ka Chapter 84 dekho.

| | Achha | Mushkil |
|---|---|---|
| Autoencoder | seedha, anomaly | naya nahi banata |
| VAE | tikau, latent mein ghoom sakte ho | photo dhundhli |
| GAN | tez aur saaf photo | training naazuk |
| Diffusion | sabse achhi quality | banane mein kai kadam |

### Code
Autoencoder se anomaly. Sirf ank 0-8 par sikhao, 9 kabhi mat dikhao:

```ml
import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.metrics import roc_auc_score
from torch import nn

X, y = load_digits(return_X_y=True)
X = X / 16
rng = np.random.default_rng(0)
aam = rng.permutation(np.flatnonzero(y != 9))
tr, te = aam[:1200], np.r_[aam[1200:], np.flatnonzero(y == 9)]
ajeeb = y[te] == 9
T = lambda a: torch.tensor(a, dtype=torch.float32)

torch.manual_seed(0)
ae = nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 8),
                   nn.Linear(8, 32), nn.ReLU(), nn.Linear(32, 64),
                   nn.Sigmoid())
opt = torch.optim.Adam(ae.parameters(), 3e-3)
for _ in range(1500):
    x = T(X[tr[rng.integers(len(tr), size=128)]])
    loss = ((ae(x) - x) ** 2).mean()
    opt.zero_grad(); loss.backward(); opt.step()

with torch.no_grad():
    e_ae = ((ae(T(X[te])) - T(X[te])) ** 2).mean(1).numpy()
pca = PCA(8).fit(X[tr])
e_pca = ((pca.inverse_transform(pca.transform(X[te])) - X[te]) ** 2).mean(1)
print("64 number -> 8 -> 64")
for naam, e in (("autoencoder", e_ae), ("PCA", e_pca)):
    print(f"{naam:<12} galti: aam {e[~ajeeb].mean():.4f}, "
          f"ajeeb {e[ajeeb].mean():.4f} | AUC "
          f"{roc_auc_score(ajeeb, e):.2f}")
```

VAE: naye ank banao jo data mein kabhi the hi nahi:

```ml fig
import matplotlib.pyplot as plt
import torch
from sklearn.datasets import load_digits
from torch import nn

torch.manual_seed(0)
X = torch.tensor(load_digits().data / 16, dtype=torch.float32)
enc = nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 16))
dec = nn.Sequential(nn.Linear(8, 128), nn.ReLU(), nn.Linear(128, 64),
                    nn.Sigmoid())
opt = torch.optim.Adam([*enc.parameters(), *dec.parameters()], 2e-3)
for kadam in range(1, 3001):
    x = X[torch.randint(len(X), (128,))]
    avg, logvar = enc(x).chunk(2, 1)
    z = avg + (logvar / 2).exp() * torch.randn_like(avg)   # baadal se point
    wapas = ((dec(z) - x) ** 2).sum(1).mean()
    kl = 0.5 * (avg ** 2 + logvar.exp() - 1 - logvar).sum(1).mean()
    loss = wapas + 0.1 * kl
    opt.zero_grad(); loss.backward(); opt.step()
    if kadam in (1, 300, 3000):
        print(f"kadam {kadam:>4}: wapas banane ki galti {wapas:.2f}, "
              f"KL {kl:.1f}")

with torch.no_grad():
    naye = dec(torch.randn(10, 8)).view(-1, 8, 8)
fig, ax = plt.subplots(2, 10, figsize=(7, 1.7))
for k in range(10):
    ax[0, k].imshow(X[k].view(8, 8), cmap="gray")
    ax[1, k].imshow(naye[k], cmap="gray")
    ax[0, k].axis("off"); ax[1, k].axis("off")
fig.suptitle("upar asli, neeche VAE ke banaye", y=1.08)
```

Sabse chhota GAN. Asli data: do dher, -2 aur +2 ke paas. Generator ko sirf shor milta hai:

```ml
import torch
from torch import nn

def asli(n):
    kaun = torch.randint(0, 2, (n, 1)) * 4.0 - 2
    return kaun + 0.3 * torch.randn(n, 1)

def net(a):
    return nn.Sequential(nn.Linear(a, 32), nn.ReLU(), nn.Linear(32, 32),
                         nn.ReLU(), nn.Linear(32, 1))
bce = nn.functional.binary_cross_entropy_with_logits
haan, na = torch.ones(128, 1), torch.zeros(128, 1)

def daud(k):                                   # D ek baar mein k dekhe
    torch.manual_seed(0)
    G, D = net(4), net(k)
    og = torch.optim.Adam(G.parameters(), 1e-3, betas=(0.5, 0.9))
    od = torch.optim.Adam(D.parameters(), 1e-3, betas=(0.5, 0.9))
    banao = lambda: G(torch.randn(128 * k, 4)).view(128, k)
    for kadam in range(1, 3001):
        nakli = banao().detach()
        d = bce(D(asli(128 * k).view(128, k)), haan) + bce(D(nakli), na)
        od.zero_grad(); d.backward(); od.step()        # pakadne wala
        g = bce(D(banao()), haan)
        og.zero_grad(); g.backward(); og.step()        # banane wala
        if kadam in (100, 500, 3000):
            with torch.no_grad():
                s = G(torch.randn(2000, 4))
            a, b = [((s - c).abs() < 0.9).float().mean() for c in (-2, 2)]
            print(f"  kadam {kadam:>4}: -2 ke paas {a:.0%}, "
                  f"+2 ke paas {b:.0%}")

for k in (1, 4):
    print(f"discriminator ek baar mein {k} namoone dekhe")
    daud(k)
```

### Line by line
- 64 number ko 8 mein dabaya. Aam ank par galti 0.0156, kabhi na dekhe 9 par 0.0306, AUC 0.89. PCA (Chapter 50) seedhi line wala autoencoder jaisa hai: 0.83. Farak hai par bada nahi, isliye pehle PCA aazmao.
- Ajeeb wala AUC 1.00 kyun nahi? 9 aur 3, 8 milte-julte hain, unke tukdon se 9 ban jaata hai.
- VAE: shuru mein wapas banane ki galti 11.56, ant mein 1.08. KL 0 se 9 tak badha: encoder ne baadalon mein jaankari bharna shuru kiya. Neeche wali line ke kuch ank saaf padhe jaate hain, kuch 9 aur 7 ke beech ke hain. Chhoti dhundhli photo, VAE ki yahi aadat hai.
- `z = avg + std * shor` isliye likha ki shor ko bahar rakh kar gradient `avg` aur `std` tak pahunch sake. Ise **reparameterization trick** kehte hain.
- GAN ek namoona dekhne wale discriminator ke saath: 100 kadam par 93% maal sirf -2 par, +2 par 0%. Yahi mode collapse hai. Is baar 3,000 kadam tak theek ho gaya, par har baar kismat saath nahi deti.
- Discriminator ko ek saath 4 namoone dikhao to woh "yeh chaaron ek jaise kyun hain?" pakad leta hai. 500 kadam par hi 48% aur 44%. Is chaal ka naam **PacGAN** hai.
- `detach()` par dhyan do: discriminator seekhte waqt generator ko gradient nahi jaana chahiye.

### Galti mat karna
Autoencoder ka anomaly system bina jaanch ke live mat karo. Kabhi-kabhi woh ajeeb cheez ko bhi achhe se wapas bana deta hai, kyunki bottleneck zyada chauda tha. Thode se asli kharab example dhoondo aur AUC naapo. Aur insaan ki photo ya awaaz banane wala model: us insaan ki ijazat aur saaf nishaan ke bina mat chalao. AI Agents book ke Chapter 101 mein iske niyam hain.

### Yaad rakho
Autoencoder: chhota karo, wapas banao. VAE: baadal se naya. GAN: banane wala aur pakadne wala.

### Practice
Q66.1 Bottleneck 64 kar dein (input jitna) to autoencoder kya seekh sakta hai? Anomaly mein kya hoga?
Q66.2 Denoising: photo mein shor milao, model se saaf maango. Error pehle aur baad ka chhaapo.
Q66.3 VAE mein KL ka vazan 0 kar do to kya milega? Naye ank kaise dikhenge?
Q66.4 Mode collapse kya hai, apni kahani se. GAN wale output mein use kaise pehchanoge?
Q66.5 Factory ke 5 lakh theek purze ki photo hain, kharab sirf 20. Classifier ya autoencoder? Kaise jaanchoge?

## Revision Test 11

R11.1 Activation function na ho to 5 layer ka network kiske barabar hai? Kyun?
R11.2 PyTorch loop ke chaar kadam likho, aur `zero_grad` bhoolne par kya hota hai.
R11.3 Train loss 0.01, validation loss badh raha hai. Kis epoch ke weights rakhoge? Tareeke ka naam?
R11.4 28 x 28 photo, `Conv2d(1, 8, 3, padding=1)` phir `MaxPool2d(2)`. Output ki shape?
R11.5 Dost ke paas 60 photo hain aur woh ResNet zero se sikha raha hai. Kya bologe?
R11.6 Linear layer, ek hidden wala network, `forward` aur loss ka gradient: `dL/dW` ko numeric tareeke se jaanchne wala function likho.
R11.7 LSTM ke teen gate, ek-ek line.
R11.8 Autoencoder, VAE, GAN: kaunsa kis kaam ke liye?

## Project 11: Haath se likha Ank Pehchano

**Goal:** Dukaan ki parchi par haath se likhe ank padhne wala model. Asli jaisi halat mein: photo thodi khiski hui, thoda shor. Aur jahan model pakka nahi, wahan insaan se poochhe.

**Kaise dikhega:**

```text
logistic            saaf 0.9..   gandi 0.6..
CNN                 saaf ...     gandi ...
CNN + augmentation  saaf ...     gandi ...
90% se kam bharosa: ... % parchi insaan ke paas, baaki par sahi ...
sabse zyada uljhan: 8 ko 1 bola, ... baar
```

**Niyam:**

- `load_digits` lo, 60/20/20 baanto. Test ek hi baar.
- "Gandi" test photo tum banao: kismat se 1 pixel khiskao aur shor milao, fixed seed.
- Early stopping, sabse achhe weights wapas.
- Model 5 epoch mein andha na ho: pehle ek batch ratne wali jaanch code mein ho.
- Confusion ka sabse bada jodi chhaapo.

**Steps:**

1. Baseline: logistic regression, saaf aur gandi dono par.
2. Chhota CNN, Chapter 63 jaisa.
3. `gandi(x)` function: khiskao + shor. Train mein har batch par lagao.
4. Validation par early stopping. Validation bhi gandi banao, kyunki live mein wahi aayega.
5. Softmax ka sabse bada number = bharosa. Had lagao, dekho kitni parchi insaan ke paas gayi.

**Extra challenge:** Bharosa sach mein bharosa hai? Bharose ke hisaab se 5 dher banao aur har dher mein kitne sahi the, yeh dekho (calibration, Chapter 35). Phir **temperature scaling** lagao: logits ko ek number se bhaag do, jo validation par log loss sabse kam kare.
