# ML ki shuruaat
> Pehla kadam

## Machine Learning kya hai | 1 | 1
K: Aam wala haath laga kar bata deta hai ki aam meetha hai. Kisi ne formula nahi diya, hazaron aam dekh kar seekha.
M: Data se pattern seekhna aur naye par andaza lagana. **Feature** = jo dekhte hain (rang, naram). **Label** = jo batana hai (meetha). **Model** = seekha hua niyam.
G: Jahan do line ka `if` kaafi hai wahan ML lagana.
Y: Example do, pattern nikle, naye par andaza.
P: Pehle poocho: niyam likhna mushkil hai? Example hain? Thodi galti chalegi? Teeno haan, tab ML.
- course | Machine Learning Crash Course (Google) | https://developers.google.com/machine-learning/crash-course
- official | scikit-learn User Guide | https://scikit-learn.org/stable/user_guide.html

## Supervised Learning | 1 | 2
K: Teacher ke saath padhai: har sawaal ka sahi jawab saath mein.
M: Data mein jawab (label) hai. **Classification** = kaunsa dabba (spam ya nahi). **Regression** = kitna (ghar ka daam).
G: Label hi galat hon to model bhi galat seekhega.
Y: Sawaal + jawab dekh kar seekhna.
P: Company ke zyada tar ML project yahi hote hain.

## Unsupervised Learning | 1 | 2
K: Bina naam ke 100 button mile. Tumne khud rang aur size se dher bana diye.
M: Label nahi hai. **Clustering** (dher banana), **dimensionality reduction** (chhota karna), **anomaly** (alag cheez pakadna).
G: Dher bante hi "yeh sach hai" maan lena. Dher tumhare feature par tike hain.
Y: Bina jawab, dhaancha dhoondo.
P: Customers ke group, ajeeb transactions.

## Reinforcement Learning | 2 | 2, 58
K: Kutte ko "baith" sikhana: baitha to biscuit.
M: **Agent** kaam karta hai, duniya **reward** deti hai, woh zyada reward wala tareeka seekhta hai.
G: Reward galat rakhna. Agent usi ka shortcut dhoond lega.
Y: Karo, inaam dekho, sudhro.
P: Game, robot, aur LLM ki training ka ek hissa.

## Semi aur Self-supervised | 2 | 2, 59
K: 5 sawaal teacher ne karaye, 95 tumne unhi se seekh kar khud kiye.
M: **Semi-supervised** = thode label, bahut bina label. **Self-supervised** = data khud sawaal bane, jaise agla shabd chhupa kar poochna.
G: Model ke apne galat label se khud ko sikhate jaana.
Y: Label mehnge hain, bina label ka data sasta.
P: LLM ki pre-training self-supervised hai.

## Batch vs Online Learning | 2 | 2
K: Saal mein ek baar badi padhai, ya roz thoda-thoda.
M: **Batch** = poore data par, kabhi-kabhi dobara. **Online** = naya data aate hi thoda seekhna.
G: Online mein kharab data aaya to model turant bigdega.
Y: Batch se shuru karo.
P: `partial_fit` wale models bahut bade data ke liye bhi kaam aate hain.

## Parametric vs Non-parametric | 3 | 2
K: Ek bachcha teen niyam yaad rakhta hai. Doosra poori diary saath le kar chalta hai.
M: **Parametric** (linear, logistic) = tay ginti ke number, data kitna bhi ho. **Non-parametric** (KNN, tree) = data ke saath model bhi badhta hai.
G: "Non-parametric" ka matlab "koi setting nahi" samajhna.
Y: Tay shakal ya khuli shakal.
P: Data kam ho to tay shakal wale model aksar sambhal kar chalte hain.

> Project ka raasta

## Problem Framing | 1 | 3
K: "Dukaan theek karo" se kaam shuru nahi hota. "Roz bachne wali roti aadhi karo" se hota hai.
M: Business ka sawaal ko ML ke sawaal mein badalna: kya batana hai, kab batana hai, us andaze se **kaun kya karega**.
G: Model bana diya par kisi ko pata nahi uska kya karein.
Y: Faisla pehle, model baad mein.
P: Ek line likho: "X ke liye, Y samay par, Z batayenge, taaki W ho."
- course | Problem Framing (Google) | https://developers.google.com/machine-learning/problem-framing

## ML Project ka raasta | 1 | 3
K: Kheti: zameen, beej, paani, fasal, bazaar. Phir agla mausam.
M: Sawaal, data, EDA, baseline, features, model, jaanch, deploy, nazar, dobara. **CRISP-DM** isi ka naam wala dhaancha hai.
G: 80% samay model chunne mein lagana. Asli samay data maangta hai.
Y: Yeh gol chakkar hai, seedhi line nahi.
P: Har chakkar chhota rakho: ek hafte mein kuch chalta hua.

## Business Metric vs ML Metric | 1 | 3
K: Bowler ki raftaar badhi, par match haare. Kaam ka number wicket hai.
M: **ML metric** = F1, MAE. **Business metric** = paisa bacha, grahak ruke. Dono ka rishta pehle likho.
G: F1 0.02 badhane mein mahina, jabki business par asar zero.
Y: Model ka number raasta hai, manzil nahi.
P: Har model review mein dono number saath dikhao.

## ML Team ke Roles | 1 | 3
K: Shaadi mein cook, decorator, hisaab wala, sab alag.
M: **Data analyst** (kya hua), **data engineer** (data laana), **data scientist** (sawaal aur model), **ML engineer** (live chalana), **domain expert** (kaam ka jaankar).
G: Domain expert ko ant mein bulana.
Y: Chhoti company mein ek hi insaan kai topi pehenta hai.
P: Portfolio mein dikhao ki tum shuru se live tak le ja sakte ho.

## Baseline | 1 | 3, 4
K: Naya bowler achha hai ya nahi, purane bowler se hi pata chalega.
M: Sabse aasaan jawab: hamesha sabse aam class, ya average. Tumhara model isse behtar hona chahiye.
```python
from sklearn.dummy import DummyClassifier
aasaan = DummyClassifier(strategy="most_frequent")
aasaan.fit([[0], [1], [2], [3]], [0, 0, 0, 1])
print(aasaan.score([[4], [5]], [0, 1]))     # 0.5
```
G: "90% accuracy!" jab 90% log waise hi "nahi" hain.
Y: Pehle aasaan jawab ko harao.
P: Report mein baseline ka number hamesha pehli line mein.

## scikit-learn: fit, predict | 1 | 4
K: Har cooker alag, par dhakkan band karna aur seeti ek jaisi.
M: Har model: `fit` (seekho), `predict` (batao), `score` (naapo). Model badlo, code wahi.
```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
X, y = load_iris(return_X_y=True)
a, b, ya, yb = train_test_split(X, y, random_state=0, stratify=y)
m = RandomForestClassifier(random_state=0).fit(a, ya)
print(round(m.score(b, yb), 2))
```
G: `fit` ko test data par chala dena.
Y: fit train par, score test par.
P: Table wale data ka roz ka auzaar.
- official | Getting Started (scikit-learn) | https://scikit-learn.org/stable/getting_started.html

# Zaroori Maths
> Number aur dhalaan

## Vector aur Dot Product | 1 | 5
K: Tiffin: 2 roti, 1 sabzi, 3 laddu. Yeh list hi ek vector hai.
M: Vector = numbers ki list. **Dot product** = jodi-jodi guna karke jod: bill banana jaisa. Do vector ek disha mein hon to bada.
```python
import numpy as np
kitne, rate = np.array([2, 1, 3]), np.array([10, 40, 15])
print(kitne @ rate)          # 105
```
G: Alag lambai ke vector guna karna.
Y: Har row ek vector hai.
P: Recommendation, search, neural network: sabme yahi.
- video | Essence of linear algebra (3Blue1Brown) | https://www.3blue1brown.com/topics/linear-algebra

## Matrix | 1 | 5
K: Poori class ka marks register: rows bachche, columns subject.
M: Numbers ki table. Matrix guna = bahut saare dot product ek saath. Shape ka niyam: `(m, n) @ (n, p) = (m, p)`.
G: `*` aur `@` mila dena. `*` ek-ek jagah guna, `@` matrix guna.
Y: Shape pehle, guna baad mein.
P: Aadhi errors shape ki hoti hain. `print(X.shape)` aadat banao.

## Eigenvector aur SVD | 3 | 5, 50
K: Aata khincho: kuch disha mein sirf lamba hota hai, mudta nahi.
M: **Eigenvector** = woh disha jo matrix lagane par nahi mudti, bas lambi-chhoti hoti hai. **SVD** = matrix ko teen aasaan kadam mein todna.
G: Formula ratna bina photo samjhe.
Y: Khaas disha dhoondna.
P: PCA, recommendation, LoRA jaise idea isi se jude hain.

## Derivative aur Gradient | 2 | 6
K: Cycle par dhalaan: kitni teekhi, kis taraf?
M: **Derivative** = input thoda badla to output kitna badla. Kai input ho to sabki dhalaan ki list = **gradient**. **Chain rule** = jude hue kadamon ki dhalaan guna.
G: Formula ratna, matlab nahi samajhna.
Y: Dhalaan batati hai kis taraf chalna hai.
P: Training = dhalaan ke ulte chalna.
- video | Essence of calculus (3Blue1Brown) | https://www.3blue1brown.com/topics/calculus

## Jacobian aur Hessian | 3 | 6
K: Rasoi mein do button (chini, namak) aur do jawab (mithaas, swaad). Kaunsa button kis jawab ko kitna hilata hai, uski table.
M: **Gradient** = ek jawab, kai button. **Jacobian** = kai jawab, kai button: dhalaan ki table. **Hessian** = dhalaan ki dhalaan, gaddha kitna tez mudta hai.
G: Haath se nikalne baith jaana. Autograd nikaal deta hai.
Y: Jacobian table hai, Hessian mudna batata hai.
P: Paper padhte waqt, aur training kyun uchhal rahi hai samajhne mein.

## Probability | 1 | 7
K: Thaile mein 3 laal, 7 neeli goli. Laal aane ki chance 3/10.
M: 0 se 1 ke beech. **Conditional** = kuch pata chalne ke baad ki chance: baadal hain to baarish ki chance. **Independent** = ek ka doosre par asar nahi.
G: P(baadal agar baarish) aur P(baarish agar baadal) ko ek samajhna.
Y: "Kis shart ke baad?" hamesha poocho.
P: Model ka output aksar chance hota hai, faisla tum lete ho.

## Bayes Theorem | 2 | 7
K: Bimari 1000 mein 1 ko. Test 99% achha. Test positive aaya: phir bhi zyada chance hai ki bimari nahi!
M: Purana andaza + naya saboot = naya andaza. **Base rate** (cheez kitni aam hai) bhoolna sabse badi galti.
```python
bimar, sahi, galat = 0.001, 0.99, 0.01
p = bimar * sahi / (bimar * sahi + (1 - bimar) * galat)
print(round(p, 2))           # 0.09
```
G: Sirf "test kitna achha" dekhna, "bimari kitni aam" nahi.
Y: Kam milne wali cheez mein jhoothe alarm zyada.
P: Fraud, bimari, machine kharabi: sab mein yahi.
- video | Bayes theorem (3Blue1Brown) | https://www.3blue1brown.com/lessons/bayes-theorem

## Distributions | 2 | 8
K: Class ki lambai: zyada bachche beech mein, bahut lambe-chhote kam.
M: **Normal** (ghanti jaisa), **binomial** (kitne sikke seedhe), **Poisson** (ghante mein kitne call), **long tail** (kuch log bahut ameer). **CLT** = kai namoono ka average ghanti jaisa hone lagta hai.
G: Har data ko normal maan lena. Kamai, views aksar long tail hote hain.
Y: Pehle shakal dekho.
P: Long tail mein average nahi, median batao.
- article | Seeing Theory | https://seeing-theory.brown.edu/

## Sampling aur Central Limit Theorem | 2 | 8, 10
K: Kheer ka ek chammach chakh kar poore patile ka pata. Par pehle hilao!
M: Random namoona poore ki tasveer deta hai. Kai namoonon ke average ghanti jaisi shakal lete hain (kuch sharton ke saath).
G: Bada par jhuka hua namoona. Size jhukaav theek nahi karta.
Y: Hilao, phir chakho.
P: Survey, A/B test, label ke liye namoona chunna.

## Mean, Median, Spread | 1 | 9
K: Kamre mein 9 dost aur ek arabpati. "Average" sab crorepati!
M: **Mean** = jod/ginti. **Median** = beech wala. **Std/variance** = kitna phaila. **Percentile** = kitne log neeche.
G: Outlier wale data mein sirf mean batana.
Y: Beech bhi dekho, phailaav bhi.
P: Server ki der p95 se, kamai median se.

## Correlation vs Causation | 1 | 9
K: Ice cream bikti hai to log zyada doobte hain. Ice cream dubaati hai? Nahi, garmi dono badhati hai.
M: **Correlation** = saath chalte hain (-1 se 1). **Causation** = ek ki wajah se doosra. **Simpson's paradox** = group mila do to nateeja ulta dikh sakta hai.
G: Model ke zaroori feature ko "wajah" bol dena.
Y: Saath chalna, wajah hona nahi.
P: Wajah jaan-ni hai to experiment (A/B test).

## Hypothesis Test aur p-value | 2 | 10
K: Sikka 10 mein 7 baar seedha aaya. Sikka nakli hai ya bas kismat?
M: **p-value** = agar asli mein koi farak na ho, to itna ya isse bada farak dikhne ki chance. **Confidence interval** = asli number kahan ho sakta hai.
G: "p < 0.05 matlab 95% sach" bolna. Aur 20 cheezein test karke ek jeet dikhana.
Y: Kitna bada farak hai, yeh bhi batao.
P: A/B test, do models ki tulna.
- course | Statistics and probability (Khan Academy) | https://www.khanacademy.org/math/statistics-probability

## Type 1, Type 2 Error, Power | 2 | 10
K: Jhootha alarm (Type 1) aur sach mein aag par chup rehna (Type 2).
M: **Power** = asli farak ko pakadne ki chance. Zyada log = zyada power. Chhota farak pakadna ho to bahut log chahiye.
G: "Farak nahi mila" ko "farak hai hi nahi" bolna.
Y: Test se pehle ginti nikaalo kitne log chahiye.
P: A/B test ka size calculator yahi karta hai.

## Bootstrap | 2 | 10
K: Ek hi thaile se baar-baar goli nikaal kar wapas daalo, dekho jawab kitna hilta hai.
M: Data se dobara-dobara (wapas rakh kar) namoona lo, har baar number nikaalo, phailaav dekho. Formula ki zaroorat nahi.
G: Time series par seedha lagana. Wahan padosi jude hote hain.
Y: Number ke saath uska hilna bhi batao.
P: "F1 0.81 (0.78 se 0.84)" likhna, sirf 0.81 nahi.

## Entropy | 2 | 8, 39
K: Thaile mein sab laal goli: koi hairani nahi. Aadhi-aadhi: poori hairani.
M: Uljhan ka naap. Sab ek jaise = 0. Tree isi ko ghatata hai, cross-entropy loss bhi isi parivaar se hai.
G: Zyada entropy ko "kharab data" samajhna.
Y: Entropy = kitni hairani.
P: Decision tree ka split aur LLM ka loss.

# Auzaar
> Python ke dost

## NumPy | 1 | 11
K: Ek-ek roti belne ki jagah machine se 100 ek saath.
M: Tez arrays. **Vectorization** = loop ke bina poore array par kaam. **Axis** = kis taraf jodna hai. **Broadcasting** = chhoti cheez apne aap phail jaati hai.
```python
import numpy as np
marks = np.array([[80, 90], [60, 70]])
print(marks.mean(axis=0), marks[marks > 65])
```
G: `axis=0` ka ulta matlab lagana. 0 = rows ke upar-neeche, har column ka jawab.
Y: Loop se pehle NumPy socho.
P: Har ML library ke neeche yahi idea hai.
- official | NumPy: absolute basics | https://numpy.org/doc/stable/user/absolute_beginners.html

## Pandas | 1 | 12, 13
K: Excel, par hukum likh kar, aur dohrane layak.
M: **DataFrame** = table. Chunna, chhaantna, **groupby** (dher karke ginna), **merge** (do table jodna).
```python
import pandas as pd
d = pd.DataFrame({"shehar": ["Pune", "Pune", "Agra"],
                  "bikri": [100, 200, 50]})
print(d.groupby("shehar")["bikri"].agg(["sum", "mean"]))
```
G: Merge ke baad rows ki ginti na dekhna. Dohri chaabi se rows badh jaati hain.
Y: Har kadam ke baad `shape` dekho.
P: Merge mein `validate="many_to_one"` do, galti turant pakdi jaayegi.
- official | 10 minutes to pandas | https://pandas.pydata.org/docs/user_guide/10min.html
- course | Pandas (Kaggle Learn) | https://www.kaggle.com/learn/pandas

## Matplotlib aur Seaborn | 1 | 14
K: 1000 number padhne se ek photo behtar.
M: Line = samay, bar = tulna, histogram = shakal, scatter = rishta, box = phailaav.
G: Bar chart ka axis 0 se shuru na karna. Chhota farak pahaad dikhta hai.
Y: Sawaal pehle, chart baad mein.
P: Har chart ka title jawab bole: "Sham ko bikri dugni".
- official | Matplotlib quick start | https://matplotlib.org/stable/users/explain/quick_start.html

## Notebook se Project | 2 | 15
K: Rough copy aur fair copy alag hoti hai.
M: Notebook dhoondne ke liye. Pakka kaam `src/` mein functions, config, tests. **Seed** aur versions likho taaki dobara wahi nateeja aaye.
G: Cells ulte kram mein chala kar "chal gaya" bolna. Restart and Run All karo.
Y: Notebook mein khojo, file mein pakka karo.
P: Naukri mein code review file ka hota hai, notebook ka nahi.

## Polars aur bada data | 2 | 13
K: Cycle se bazaar theek hai, par sau bori ke liye truck.
M: Data RAM mein na aaye to: kam columns, sahi types, Parquet file, chunks. **Polars/DuckDB** ek machine par tez, **Spark** kai machines par.
G: 2 GB data ke liye Spark cluster.
Y: Pehle chhota auzaar poora nichodo.
P: CSV ki jagah Parquet: chhota, tez, types yaad.
- official | Polars docs | https://docs.pola.rs/

# Data ki Taiyaari
> Laana aur dekhna

## Data Collection | 1 | 16
K: Sirf apni gali se poochoge to poore shehar ka pata nahi chalega.
M: Files, database, API, logs, form. Data usi tarah ka ho jaisa asli use mein aayega. Ijaazat (consent) bhi.
G: **Selection bias**: sirf bache hue customers dekh kar "sab khush hain" kehna.
Y: Data kaise aaya, yeh data jitna hi zaroori.
P: Ek data dictionary: column, matlab, unit, kab bharta hai.

## Labeling | 2 | 16
K: Do teacher ek hi copy ko alag number dein to galti copy ki nahi, kasauti ki hai.
M: Sahi jawab lagana. Saaf niyam likho, do log se karwao, **agreement** naapo, jhagde par niyam sudharo.
G: Sasta aur jaldi label, mehnga model.
Y: Label ki quality = model ki chhat.
P: Pehle 100 khud label karo. Tab pata chalega kaam kitna dhundhla hai.

## Sampling Bias | 1 | 16
K: Gym ke bahar poocho "kasrat karte ho?" Sab haan bolenge.
M: Namoona asli bheed jaisa nahi. **Survivorship bias** = sirf bache hue dikhte hain.
G: Purane model ke chune hue logon par hi naya model sikhana.
Y: Kaun is data mein nahi hai?
P: Loan mein: jinhe mana kiya unka nateeja pata hi nahi. Yeh sach likh kar rakho.

## EDA | 1 | 17
K: Naye shehar mein pehle ghoom lo, phir ghar kharido.
M: Data ko dekhna: kitni rows, types, khaali, shakal, target se rishta, ajeeb cheezein.
```python
print(d.shape)
print(d.dtypes)
print(d.isna().mean().sort_values(ascending=False).head())
print(d.describe())
```
G: 40 chart bana kar koi nateeja na likhna.
Y: Har chart se ek line ka jawab.
P: Test data ko EDA mein mat dekho, warna faisle usse rang jaayenge.

## Data Validation | 2 | 16, 70
K: Mandi mein bori khol kar dekhte hain, phir paisa dete hain.
M: Niyam: umar 0-120, id dohra nahi, tareekh aage ki nahi. Toota to ruk jao. Auzaar: Pandera, Great Expectations.
G: Chup-chaap galat rows hata dena.
Y: Darwaze par jaanch.
P: Training aur live, dono par wahi niyam.
- official | Pandera docs | https://pandera.readthedocs.io/en/stable/

> Safai

## Missing Values | 1 | 18
K: Form mein "kamai" khaali hai. Bhool gaya, ya batana nahi chahta?
M: Kyun khaali hai: **MCAR** (kismat se), **MAR** (doosri cheez se juda), **MNAR** (usi value ki wajah se). Upaay: median, KNN, aur "khaali tha" ka naya column.
G: Poore data ka median pehle nikaal kar phir train/test baantna. Leakage!
Y: Khaali bhi ek jaankari hai.
P: XGBoost, HistGradientBoosting khaali khaane khud sambhal lete hain.
- official | Imputation (scikit-learn) | https://scikit-learn.org/stable/modules/impute.html

## Imputation ke tareeke | 2 | 18
K: Album ki ek photo gum: beech wali laga do, ya dost ki album dekh kar andaza.
M: **Simple** (median/sabse aam), **KNN**, **Iterative** (doosre column se andaza). Saath mein "khaali tha" ka flag.
G: Test ke data se bhi seekh lena.
Y: Simple se shuru, flag zaroor.
P: Naap kar dekho. Aksar median + flag kaafi hota hai.

## Outliers | 1 | 19
K: Class mein kisi ki umar 200 likhi hai. Galti hai. Kisi ki kamai 10 crore: ho sakta hai sach ho.
M: **IQR** ya **z-score** se pakdo. Phir socho: galti (sudharo), sach (rakho), ya had laga do (**cap**).
G: Har outlier mitana. Fraud pakadna hai to outlier hi khazana hai.
Y: Pehle poocho kyun, phir chhuo.
P: Paise wale column par log lena aksar mitane se behtar.

## Duplicates aur gandi likhawat | 1 | 19
K: "Mumbai", "mumbai ", "Bombay": teen shehar ya ek?
M: Dohri rows hatao, spelling, space, unit ek karo.
G: Wahi row train aur test dono mein. Number jhootha achha aayega.
Y: Ek cheez, ek naam.
P: Safai ka code function mein likho, live data par bhi chalega.

## Class Imbalance | 2 | 21
K: 1000 mein 5 fraud. "Koi fraud nahi" bolne wala bhi 99.5% sahi!
M: Upaay: sahi metric (PR-AUC, recall), **class_weight**, **threshold** badalna, over/undersampling, **SMOTE** (nakli example).
G: SMOTE ko train/test baantne se pehle lagana. Aur resampling ke baad chance ko asli maanna.
Y: Accuracy bhoolo, kam wali class dekho.
P: Pehle class_weight + threshold. Aksar kaafi hai.
- official | imbalanced-learn docs | https://imbalanced-learn.org/stable/

> Baantna

## Train, Validation, Test | 1 | 20
K: Practice, mock test, board exam. Board ka paper pehle dekh liya to exam bekaar.
M: **Train** seekhne ke liye, **validation** chunne ke liye, **test** sirf ant mein ek baar. **Stratify** = har hisse mein class ka anupaat same.
G: Ek customer ki rows train aur test dono mein. **Group split** karo.
Y: Test ko taale mein rakho.
P: Samay wala data ho to purane se seekho, naye par jaancho.

## Group aur Time Split | 2 | 20, 41
K: Judwa bhai: ek train mein, ek test mein. Pehchan to lega hi!
M: **Group split** = ek insaan/dukaan sirf ek taraf. **Time split** = purane par seekho, naye par jaancho.
G: Default random split har jagah.
Y: Live mein jaisa hoga, waisa hi baanto.
P: Yahi galti sabse zyada jhoothi khushi deti hai.

## Data Leakage | 2 | 20
K: Match ka andaza lagana hai, aur feature mein "jeetne ke baad ka bonus" likha hai.
M: Model ko woh jaankari mil gayi jo asli faisle ke **waqt** nahi hogi. Kism: target leakage, split se pehle fit, aage ka samay.
G: 99% aaya to party karna. Pehle shak karo.
Y: Poocho: "faisle ke waqt yeh pata hota?"
P: Har feature ke aage likho kab milta hai.
- official | Common pitfalls (scikit-learn) | https://scikit-learn.org/stable/common_pitfalls.html

# Feature Engineering
> Number wale

## Feature Engineering kya hai | 1 | 22
K: Doctor ko wajan aur lambai alag do, ya seedha BMI. BMI se jaldi samajhta hai.
M: Kachche data se kaam ke column banana. Achha feature + simple model aksar kharab feature + bade model ko harata hai.
G: Bina soche 500 feature.
Y: Jo insaan dekh kar faisla leta, woh feature banao.
P: Us kaam ke jaankar se ek ghanta baat karo: sabse sasta sudhaar.
- course | Feature Engineering (Kaggle Learn) | https://www.kaggle.com/learn/feature-engineering

## Scaling | 1 | 22
K: Umar 0-100, kamai 0-10 lakh. Bina scale ke kamai hi chilla kar jeet jaati hai.
M: **Standard** (mean 0, std 1), **MinMax** (0-1), **Robust** (outlier ho to). Zaroori: KNN, SVM, linear, neural net, K-Means, PCA. Tree ko nahi.
G: Test par dobara `fit`. Sirf `transform`.
Y: Doori ya dhalaan wala model = scale karo.
P: Pipeline mein daalo, bhoolna namumkin.
- official | Preprocessing (scikit-learn) | https://scikit-learn.org/stable/modules/preprocessing.html

## Categorical Encoding | 1 | 23
K: "Laal, Neela, Hara" ko 1, 2, 3 likha to model samjha hara laal se teen guna.
M: **One-hot** = har value ka apna column. **Ordinal** = jab sach mein kram ho (S, M, L). **Target encoding** = us category ka average jawab. **Hashing/frequency** = bahut zyada values ho to.
G: Target encoding bina cross-fitting. Seedha leakage.
Y: Kram hai to ordinal, nahi to one-hot.
P: `handle_unknown="ignore"`: live mein nayi category zaroor aayegi.

## Target Encoding aur Hashing | 3 | 23
K: 5,000 pin code: har ek ka column banaoge to almirah bhar jaayegi.
M: **Target encoding** = us value ka average jawab, **smoothing** ke saath, **cross-fitting** se. **Hashing** = tay ginti ke khaane.
G: Kam baar aayi value par poora bharosa.
Y: Bahut values = smoothing + cross-fitting.
P: sklearn ka `TargetEncoder` cross-fitting khud karta hai.

## Log aur Power Transform | 2 | 24
K: 10, 100, 1000, 10000: log lo to 1, 2, 3, 4. Pahaad seedhi ban gaya.
M: Lambi poonch wale column ko chhota karna. **Log1p** (0 ke saath bhi), **Box-Cox**, **Yeo-Johnson**.
G: Target par log liya aur andaze ko wapas `expm1` karna bhoola.
Y: Guna wali duniya mein log.
P: Daam, kamai, views, ginti.

## Binning | 2 | 24
K: Umar 0-12 bachcha, 13-19 teen, 20+ bada.
M: Number ko khaano mein daalna. Samjhana aasaan, tedhe rishte pakadta hai.
G: 19 aur 20 ko bilkul alag bana dena; andar ka farak bhi khota hai.
Y: Tabhi jab matlab ho.
P: Tree khud khaane banata hai, wahan aksar faayda nahi.

> Khaas wale

## Date-time Features | 1 | 25
K: Diwali se pehle mithai ki dukaan, somvaar ko sunsaan.
M: Din, mahina, hafta, chhutti, "pichhli kharid ko kitne din". **Cyclical** = 23 baje aur 0 baje paas hain, isliye sin/cos.
G: Timezone na dekhna.
Y: Tareekh mein bahut kahaniyan chhupi hain.
P: "Kitne din pehle" wale feature aksar sabse taakatwar.

## Text Features, TF-IDF | 2 | 25, 57
K: Har chitthi mein "hai" hota hai, "refund" kuch mein. Refund wala shabd zyada kaam ka.
M: **Bag of words** = ginti. **TF-IDF** = is text mein zyada, baaki mein kam = zaroori. Ya **embedding** model se vector.
G: Vocabulary poore data par banana.
Y: Kam milne wala shabd zyada bolta hai.
P: TF-IDF + logistic regression: tez, sasta, aksar kaafi.

## Interaction aur Aggregate Features | 2 | 26
K: Garmi aur chhutti: alag-alag theek, dono saath to ice cream khatam.
M: Do column mila kar (guna, bhaag), ya group ka jod: "is customer ki 30 din ki kharid".
G: Aggregate mein faisle ke baad ka data ghus jaana.
Y: Anupaat aksar sabse kaam ka.
P: Fraud mein: "is rakam / is user ka average".

## Feature Selection | 2 | 26
K: Trip ke bag mein 30 joote mat bharo.
M: **Filter** (correlation, mutual information), **wrapper** (RFE), **embedded** (Lasso, tree importance). **VIF** = columns ek doosre ki copy to nahi.
G: Poore data par chunna aur phir cross-validation. Chunna bhi fold ke andar.
Y: Kam feature = kam kharcha, kam tootna.
P: Har feature live mein lana aur sambhalna padta hai. Kamzor ko hatao.
- official | Feature selection (scikit-learn) | https://scikit-learn.org/stable/modules/feature_selection.html

## Multicollinearity aur VIF | 2 | 26
K: Do dost ek hi baat bolein to credit kise dein?
M: Do column lagbhag same hon to linear model ke wazan hilte rehte hain. **VIF** se pakdo. Andaza theek reh sakta hai, samjhana mushkil.
G: Us haalat mein wazan ka matlab nikalna.
Y: Ek baat, ek column.
P: Ridge isme madad karta hai.

## Pipeline aur ColumnTransformer | 2 | 27
K: Factory ki belt: dhona, kaatna, pakana, hamesha usi kram mein.
M: Safai + feature + model ek hi object. Leakage rukta hai, live mein wahi kadam chalte hain.
```python
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
taiyaari = make_column_transformer(
    (StandardScaler(), ["umar", "kamai"]),
    (OneHotEncoder(handle_unknown="ignore"), ["shehar"]))
model = make_pipeline(taiyaari, LogisticRegression())
```
G: Notebook mein haath se safai, live mein alag safai (**training-serving skew**).
Y: Ek dor, ek file.
P: Yahi object joblib se save hota hai.
- official | Pipelines (scikit-learn) | https://scikit-learn.org/stable/modules/compose.html

## Feature Store | 3 | 27
K: Saanjha masala dabba: sab cook wahi masala use karein.
M: Features ek jagah: training ke liye purani value, live ke liye taazi, dono ka hisaab ek.
G: Ek model ke liye feature store lagana.
Y: Kai team, kai model: tab.
P: Pehle ek saanjhi Python file aur table kaafi hai.

# Regression
> Seedhi line

## Linear Regression | 1 | 28
K: Auto: Rs 25 shuru + Rs 15 per km. Yahi seedhi line hai.
M: `y = m*x + c`. Woh line jisse saare points ki galti ka square sabse kam. Har feature ka wazan samjha sakte ho.
```python
import numpy as np
km, kiraya = np.array([1, 2, 3, 4]), np.array([40, 55, 70, 85])
m, c = np.polyfit(km, kiraya, 1)
print(round(m, 1), round(c, 1))       # 15.0 25.0
```
G: Data ki had se bahar andaza (1-4 km se 500 km ka).
Y: Shuru + per unit.
P: Pehla regression model hamesha yahi.
- official | Linear models (scikit-learn) | https://scikit-learn.org/stable/modules/linear_model.html

## Regression ke Assumptions, Residuals | 2 | 28, 30
K: Bachi hui galtiyon mein bhi kahani chhupi hoti hai.
M: **Residual** = asli - andaza. Graph mein koi shakal dikhe to model kuch chhod raha hai. Shart: seedha rishta, galti ka phailaav barabar, rows alag-alag.
G: Sirf R2 dekhna.
Y: Residual bikhra hua hona chahiye.
P: Kaunse group mein galti ek hi taraf hai? Wahin naya feature.

## Ek number nahi, had bhi (Prediction Interval) | 3 | 30
K: "6 baje aaunga" ya "6 se 6:30 ke beech". Doosra zyada imaandaar.
M: **Quantile regression** ya **conformal prediction** se andaze ki had.
G: Confidence interval (average ki had) aur prediction interval (ek naye case ki had) ko ek maanna.
Y: Andaza + had.
P: Delivery ka samay, stock mangwana.

## Regression Metrics | 1 | 30
K: "Kitna chooka?" ko naapne ke kai scale.
M: **MAE** = average galti (rupaye mein). **RMSE** = badi galti ko zyada saza. **R2** = average bolne se kitna behtar. **MAPE** = percent galti.
G: MAPE jab asli value 0 ke paas ho: phat jaata hai.
Y: Boss ko MAE batao, samajh aata hai.
P: Galti ka graph dekho: kis tarah ke case mein zyada chookte ho?

## Gradient Descent (ML) | 2 | 29
K: Kohre mein pahaad se utarna, chhote kadam.
M: **Batch** (poora data), **stochastic** (ek-ek), **mini-batch** (thoda-thoda). Learning rate sabse zaroori button.
G: Bina scaling ke chalana: tedha-medha, dheema.
Y: Scale karo, chhota kadam, dekhte raho.
P: Bahut bade data par `SGDRegressor`.

> Aage

## Polynomial Regression | 2 | 31
K: Ball ka raasta seedha nahi, mudta hai.
M: `x`, `x^2`, `x^3` ko feature bana kar wahi linear model.
G: Degree 15: har point chhoota hai, aur beech mein pagal.
Y: Mod chahiye, kalabaazi nahi.
P: Aksar tree ya spline behtar.

## Bias-Variance | 2 | 31
K: Ek teer-andaz hamesha same galat jagah (bias). Doosra har taraf (variance).
M: Simple model = zyada bias, bahut tedha = zyada variance. **Learning curve** batata hai: data chahiye ya bada model.
G: Har dikkat ka ilaaj "aur data" samajhna.
Y: Train bhi kharab = bias. Train achha, test kharab = variance.
P: Agla kadam isi se chuno.
- article | Bias-Variance (MLU-Explain) | https://mlu-explain.github.io/bias-variance/

## Ridge, Lasso, ElasticNet | 2 | 32
K: "Bag ka wajan 10 kilo se zyada nahi": sirf zaroori cheez aayegi.
M: Bade wazan par saza (**regularization**). **L2/Ridge** sabko chhota karta hai, **L1/Lasso** kuch ko seedha 0. Dono = ElasticNet.
G: Bina scale ke lagana: saza na-insaafi se lagti hai.
Y: Alpha bada = model seedha.
P: Feature bahut, rows kam: yahin se shuru.

## GLM: ginti aur daam ke liye | 3 | 32
K: Dukaan mein "minus 3 grahak" nahi aa sakte.
M: **Poisson** regression = ginti. **Gamma** = daam jaisi plus wali cheez. Linear ka bada parivaar.
G: Ginti par seedhi line: andaza 0 se neeche.
Y: Jawab ki shakal dekh kar model.
P: Call center mein ghante ke call, insurance claims.

# Classification
> Naap

## Confusion Matrix | 1 | 34
K: Aag ka alarm: aag thi baja (TP), aag thi nahi baja (FN), aag nahi baja (FP), shaant (TN).
M: Chaar dabbe jo batate hain **kaunsi** galti ho rahi hai.
G: Positive kise bola, yeh na likhna.
Y: Do tarah ki galti, do alag keemat.
P: Dono galti ki keemat rupaye mein likho.
- course | Classification (Google) | https://developers.google.com/machine-learning/crash-course/classification/thresholding

## Precision, Recall, F1 | 1 | 34
K: Machhli pakadna: jaal mein kitni sach mein machhli (precision), talab ki kitni machhli pakdi (recall).
M: **Precision** = bola haan, kitne sahi. **Recall** = asli haan mein se kitne pakde. **F1** = dono ka santulan.
```python
tp, fp, fn = 8, 2, 4
p, r = tp / (tp + fp), tp / (tp + fn)
print(p, round(r, 2), round(2 * p * r / (p + r), 2))
```
G: Sirf accuracy batana.
Y: Jhootha alarm mehnga = precision. Chhootna mehnga = recall.
P: Cancer jaanch: recall. Spam folder: precision.

## ROC-AUC aur PR-AUC | 2 | 35
K: Alarm ka button dheela-tight karke har setting ka hisaab.
M: Threshold badalne par model kaisa hai. **ROC-AUC** = kisi asli haan ko asli na se upar rakhne ki chance. **PR-AUC** = kam milne wali class ke liye behtar nazar.
G: Bahut imbalance mein sirf ROC-AUC dekh kar khush hona.
Y: AUC = kram kitna achha.
P: Aakhri faisla threshold par hota hai, AUC par nahi.
- article | ROC and AUC (MLU-Explain) | https://mlu-explain.github.io/roc-auc/

## Threshold chunna | 2 | 35
K: Kitne baadal par chhata lena hai? Bheegne ki keemat par tika hai.
M: 0.5 koi jaadu nahi. Har galti ki keemat likho, sabse kam kharche wala threshold validation par chuno.
G: Threshold test data par chunna.
Y: Chance model deta hai, faisla keemat deti hai.
P: "Team roz 100 case dekh sakti hai" bhi threshold hai.
- official | Tuning the decision threshold (scikit-learn) | https://scikit-learn.org/stable/modules/classification_threshold.html

## Calibration | 3 | 35
K: Mausam wala "70% baarish" bole, to aise 100 dinon mein lagbhag 70 din baarish honi chahiye.
M: Chance ka number sach se mile. **Reliability curve**, **Brier score**; theek karna: **Platt**, **isotonic**.
G: Random forest ya resampled model ke number ko sachchi chance maanna.
Y: Kram achha hona alag, chance sahi hona alag.
P: Insurance, risk, paise ka hisaab ho to zaroori.
- official | Probability calibration (scikit-learn) | https://scikit-learn.org/stable/modules/calibration.html

> Models

## Logistic Regression | 1 | 33
K: Tarazu: saboot jodte jao, ek taraf jhuke to haan.
M: Linear jod ko **sigmoid** se 0-1 mein badalna. Naam regression, kaam classification. Wazan samjha sakte ho.
G: Naam se dhokha khana.
Y: Classification ka pehla model.
P: Bank mein aaj bhi, kyunki wajah batani padti hai.

## KNN | 1 | 36
K: Naye padosi kaise hain? 5 paas wale gharon se poocho.
M: Sabse paas ke **k** example dekho, vote lo. Training kuch nahi, poochne par saara kaam.
G: Bina scaling, ya bahut saare features (**curse of dimensionality**: sab door).
Y: Jaise padosi, waise tum.
P: Vector search asal mein yahi hai.

## Naive Bayes | 2 | 37
K: "Lottery", "free", "jaldi": har shabd thoda-thoda shak badhata hai.
M: Bayes + "sab feature alag-alag hain" maan lena (naive). Text par tez. **Laplace smoothing** = naye shabd par 0 na ho.
G: Iski chance ko sachcha maanna; bahut zyada bharosa dikhata hai.
Y: Seedha, tez, text ka dost.
P: Spam filter ka pehla version.

## SVM | 2 | 38
K: Do team ke beech sabse chaudi sadak banao.
M: Sabse zyada **margin** wali line. Kinare wale points = **support vectors**. **Kernel** se tedhi line. `C` = kitni sakhti.
G: Lakhon rows par RBF SVM: bahut dheema.
Y: Chaudi sadak.
P: Chhota, saaf data ho to achha.
- official | SVM (scikit-learn) | https://scikit-learn.org/stable/modules/svm.html

## Decision Tree | 1 | 39
K: "20 sawaal" wala khel: jaanwar hai? Udta hai?
M: Aise sawaal chuno jisse dher saaf ho (**Gini/entropy** kam). Padhne mein aasaan.
G: Bina had ke ped: har row ka ratta.
Y: Achhe sawaal, chhota ped.
P: Boss ko samjhana ho to 3 level ka ped.
- article | Decision Trees (MLU-Explain) | https://mlu-explain.github.io/decision-tree/

## Gini, Information Gain, Pruning | 2 | 39
K: Achha sawaal woh jo dher ko sabse saaf baante.
M: **Gini** aur **entropy** = dher kitna mila-jula. **Information gain** = sawaal ke baad kitna saaf hua. **Pruning** = faaltu daali kaatna.
G: `max_depth` khula chhodna.
Y: Saaf dher, chhota ped.
P: `min_samples_leaf` bada karo: seedha aur kaam ka ilaaj.

## Multi-class aur Multi-label | 2 | 40
K: Ek bachcha ek hi class mein (multi-class), par kai club mein (multi-label).
M: **Softmax** ya **one-vs-rest**. Multi-label mein har label ka alag haan/na. Naap: **macro** (sab class barabar), **micro** (sab example barabar).
G: Multi-label par softmax lagana.
Y: Ek chunna hai ya kai?
P: "Pakka nahi" ka raasta rakho, insaan dekhe.

# Ensemble aur Tuning
> Milkar taakat

## Cross-validation | 1 | 41
K: Ek test kismat ho sakta hai. Paanch test ka average bharosa hai.
M: Data ke k hisse, har baar ek par jaancho. **Stratified**, **group**, **time series** split. Average ke saath phailaav bhi.
G: Samay wale data ko phent dena.
Y: Ek number nahi, number +- kitna.
P: Do model ka farak phailaav se chhota hai to simple wala lo.
- official | Cross-validation (scikit-learn) | https://scikit-learn.org/stable/modules/cross_validation.html

## LOOCV | 2 | 41
K: 30 bachche, har baar ek ko chhod kar baaki 29 se taiyaari, us ek par test. 30 baar.
M: **Leave-One-Out Cross-Validation**: har row ek baar akeli test banti hai. n rows = n model.
G: Lakh rows par lagana. Lakh model banenge.
Y: Bahut chhota data ho tab, warna 5 ya 10 fold.
P: Medical jaisi jagah jahan sirf 30-50 example hon.

## Random Forest | 1 | 42
K: Ek jaankar galat ho sakta hai. 300 logon ka vote kam.
M: Kai ped, har ek alag rows (**bagging**) aur alag features par, phir vote. **OOB** = muft validation.
G: Default importance par andha bharosa: zyada values wale column ko badhata hai.
Y: Thode alag, bahut saare.
P: Bina zyada tuning ke achha. Doosra model yahi aazmao.
- article | Random Forest (MLU-Explain) | https://mlu-explain.github.io/random-forest/

## Bootstrap aur OOB | 2 | 42
K: Har dost ko thaile se alag goli; jo goli kisi ko nahi mili, usse uska test lo.
M: Rows wapas rakh kar chunna = bootstrap. Har ped se lagbhag ek tihaai rows bahar rehti hain: unhi par muft jaanch = **out-of-bag**.
G: Group ya samay wale data mein OOB par bharosa.
Y: Muft ka mock test.
P: Data kam ho tab kaam ka.

## Gradient Boosting | 2 | 43
K: Pehla dost jawab deta hai, doosra uski galti sudharta hai, teesra bachi hui.
M: Chhote ped ek ke baad ek, har naya pichhli **galti** par. **Learning rate** chhota, ped zyada, **early stopping**.
G: Early stopping ke bina hazaron ped.
Y: Forest = saath-saath vote. Boosting = ek ke baad ek sudhaar.
P: Table wale data par aksar sabse achha.

## AdaBoost | 2 | 43
K: Teacher un sawaalon par zyada zor deti hai jo galat hue.
M: Har naya chhota model **galat hue example** ko zyada wazan deta hai. Boosting ka pehla mashhoor roop.
G: Galat label wale data par: usi galti ke peeche padh jaata hai.
Y: Galti par zor.
P: Aaj gradient boosting zyada chalta hai, idea yahin se.

## XGBoost, LightGBM, CatBoost | 2 | 44
K: Ek hi recipe ke teen mashhoor halwai.
M: Tez boosting libraries. **LightGBM** bade data par tez, **CatBoost** category ke liye suvidha, **XGBoost** sabse jaana-pehchana. sklearn mein **HistGradientBoosting**.
G: 15 parameter ek saath ghumana.
Y: learning_rate, ped ki ginti, gehraai: pehle yeh teen.
P: Table data ka default: pehle linear, phir boosting.
- official | XGBoost docs | https://xgboost.readthedocs.io/en/stable/
- official | LightGBM docs | https://lightgbm.readthedocs.io/en/stable/

## Voting aur Stacking | 3 | 45
K: Kaptaan teen salahkaar ki sunta hai aur jaanta hai kaun kab sahi hota hai.
M: **Voting** = vote/average. **Stacking** = unke jawab par ek aur model. **Out-of-fold** jawab se, warna leakage.
G: 0.1% ke liye 5 model live rakhna.
Y: Alag tarah ke model milao.
P: Kaggle mein aam, company mein kam.

## Hyperparameter Tuning | 2 | 46
K: Radio ka button: pehle bada ghumao, phir baareek.
M: **Grid** (sab), **random** (kuch), **Optuna** (pichhle nateeje dekh kar agla chuno). Log scale par learning rate.
G: Tuning data ki galti theek nahi karti.
Y: Random se shuru, Optuna se baareek.
P: Had rakho: 50 koshish ya 1 ghanta.
- official | Optuna docs | https://optuna.readthedocs.io/en/stable/

## SHAP aur Explainability | 2 | 47
K: Team jeeti: kis khiladi ka kitna haath?
M: **Permutation importance** = column phent do, kitna bigda. **SHAP** = ek andaze mein har feature ka hissa. **PDP** = feature badle to andaza kaise badle.
G: SHAP ko duniya ki wajah maanna. Yeh model ki wajah hai.
Y: Model ne kyun bola, duniya mein kyun hua: alag sawaal.
P: Ajeeb feature sabse upar? Leakage dhoondo.
- official | SHAP docs | https://shap.readthedocs.io/en/latest/
- article | Interpretable Machine Learning (book) | https://christophm.github.io/interpretable-ml-book/

# Unsupervised Learning
> Dher banana

## K-Means | 1 | 48
K: 3 dost maidan mein khade ho. Har bachcha paas wale ke paas jaye. Dost beech mein sarke. Dohrao.
M: k kendra, har point paas wale mein, kendra average par. **Elbow**, **silhouette** se k ka ishaara.
G: Bina scaling, ya lambe-tedhe dher par.
Y: Gol, barabar dher ke liye.
P: Dher ka naam rakh sako aur alag kaam kar sako, tabhi k sahi hai.
- official | Clustering (scikit-learn) | https://scikit-learn.org/stable/modules/clustering.html

## Elbow aur Silhouette | 2 | 48
K: Kitne dher banayein? Itne ki har dher ka naam rakh sako.
M: **Elbow** = kitne dher ke baad fayda kam. **Silhouette** (-1 se 1) = apne dher mein kitna fit, padosi se kitna door.
G: Number ko aakhri sach maanna.
Y: Ishaara number ka, faisla kaam ka.
P: 3 aur 5 dono dikhao, business se poocho kaunsa kaam ka.

## Hierarchical, DBSCAN, GMM | 2 | 49
K: Khaandaan ka ped; bheed wali jagah; dhundhle gole.
M: **Hierarchical** = ped (dendrogram). **DBSCAN** = ghani jagah dher, akela point shor. **GMM** = har point ka har dher mein thoda hissa.
G: DBSCAN ka `eps` andaze se.
Y: Tedhi shakal = DBSCAN, narm sarhad = GMM.
P: Naksha par bheed wali jagah dhoondna.

> Chhota karna

## PCA | 2 | 50
K: 3D khilone ki aisi parchhai jisme sabse zyada dikhe.
M: Zyada phailaav wali nayi dishaayein, kam column mein zyada jaankari.
G: Bina scale. Aur nayi dishaon ka seedha matlab dhoondna.
Y: Sabse zyada phailaav pakdo.
P: Bahut jude hue numbers wale data mein. Tree model ke liye aksar bekaar.
- official | Decomposition (scikit-learn) | https://scikit-learn.org/stable/modules/decomposition.html

## t-SNE aur UMAP | 2 | 51
K: Globe ko kaagaz par chipkana: paas wale paas, par door ki doori jhoothi.
M: Bahut column wale data ki 2D photo. Paas ke rishte bachte hain.
G: Do dher ki doori ya size ka matlab nikalna.
Y: Dekhne ke liye, naapne ke liye nahi.
P: Embeddings ko dekh kar galat label dhoondna.
- article | How to Use t-SNE Effectively | https://distill.pub/2016/misread-tsne/

> Aur kaam

## Anomaly Detection | 2 | 52
K: Bhed ke jhund mein ek bakri.
M: **Isolation Forest** = ajeeb point jaldi akela ho jaata hai. **LOF**, **One-Class SVM**, seedha z-score.
G: Bina kisi label ke "achha chal raha" bolna. 50 case haath se dekho.
Y: Ajeeb = kharab nahi, bas dekhne layak.
P: Machine, server, transactions.
- official | Outlier detection (scikit-learn) | https://scikit-learn.org/stable/modules/outlier_detection.html

## Association Rules | 2 | 53
K: Chai lene wala biscuit bhi leta hai.
M: **Support** = kitni baar saath, **confidence** = chai wale mein kitne, **lift** = aam se kitna zyada. **Apriori** algorithm.
G: Sirf confidence dekhna. Doodh to sab lete hain; lift dekho.
Y: Lift 1 se zyada = sach mein saath.
P: Dukaan ki almirah, combo offer.

# Khaas Problems
> Samay

## Time Series | 2 | 54
K: Dadi ki dukaan: Diwali par bheed, June mein sunsaan, har saal thodi badhat.
M: **Trend** + **season** + shor. Kal aaj se juda hai (**autocorrelation**). Pehla baseline: "pichhle hafte jaisa".
G: Rows phent kar train/test.
Y: Waqt ka teer aage hi jaata hai.
P: Naive baseline ko harana aksar mushkil hota hai. Pehle naapo.
- article | Forecasting: Principles and Practice (book) | https://otexts.com/fpp3/

## Forecasting | 3 | 55
K: Pichhle 4 somvaar dekh kar agle somvaar ka doodh mangwana.
M: **Exponential smoothing**, **ARIMA/SARIMA**, ya lag features + boosting. **Backtesting** = kai purani tareekhon se aage ka andaza jaancho.
G: Lag banate waqt aage ka data ghus jaana.
Y: Ek number nahi, had bhi do (kam se kam, zyada se zyada).
P: Stock mangwane mein kam aur zyada ki keemat alag: quantile forecast.

## ARIMA aur Exponential Smoothing | 3 | 55
K: Kal ka khana aaj ke jaisa, thoda pichhle Sunday jaisa.
M: **Exponential smoothing** = naye din ko zyada wazan. **ARIMA** = apni purani value aur galtiyon se; **SARIMA** mausam ke saath. **Stationary** = shakal samay ke saath na badle.
G: Bina plot dekhe number (p, d, q) dhoondna.
Y: Chhota data, ek series: yahi se.
P: Hazaron series ho to lag features + boosting aasaan.

> Pasand aur bhasha

## Recommendation Systems | 2 | 56
K: Tumhare jaisi pasand wale dost ko jo film achhi lagi, tumhe bhi lagegi.
M: **Popularity**, **content-based** (cheez milti-julti), **collaborative** (log milte-julte), **matrix factorization**. **Cold start** = naya user, kuch pata nahi.
G: Jo dikhaya wahi click hua: apne hi asar se seekhna.
Y: Pehle popular, phir personal.
P: Bade system: hazaron chuno, phir rank karo.
- course | Recommendation Systems (Google) | https://developers.google.com/machine-learning/recommendation

## Matrix Factorization aur Cold Start | 3 | 56
K: Har film ke chhupe swaad (action, hansi) aur har insaan ki chhupi pasand.
M: User x cheez ki khaali-khaali table ko do chhoti table mein todna. **Cold start**: naye user/cheez ke liye popularity ya content.
G: Offline number achha, par sabko wahi 10 cheezein.
Y: Chhupi pasand ka guna.
P: **Two-tower** model isi ka bada roop.

## Classic NLP | 2 | 57
K: Har shabd ki parchi bana kar thaile mein.
M: Saaf karo, tokens, **n-gram**, TF-IDF, classifier. **Word2vec** = shabd ka vector. **Topic modeling** = kis baare mein.
G: Stopwords mein "nahi" hata dena. Matlab ulta!
Y: Lakhon chhote text, tay label: classic abhi bhi raja.
P: Pehle TF-IDF, phir LLM se tulna: kharcha aur number dono.

## Word Embeddings aur Topic Modeling | 2 | 57
K: "Raja" aur "Rani" paas, "gajar" door.
M: **Word2vec/GloVe** = shabd ka ek tay vector. **LDA/NMF** = documents ke chhupe topic.
G: Purana embedding "bank" (nadi/paisa) ko ek hi maanta hai.
Y: Shabd ka pata.
P: Aaj sentence embedding + clustering aksar behtar.

> Inaam aur kam label

## Bandits aur Q-learning | 3 | 58
K: 3 golgappe wale: roz naya aazmao ya pasandida par jao?
M: **Explore vs exploit**. **Epsilon-greedy** = kabhi-kabhi naya. **Q-learning** = har haalat mein har kaam ki keemat seekhna.
G: Asli users par bina had ke explore.
Y: Thoda naya, zyada pakka.
P: Banner chunna, recommendation.
- course | Deep RL Course (Hugging Face) | https://huggingface.co/learn/deep-rl-course/unit0/introduction
- article | Reinforcement Learning (Sutton, Barto) | http://incompleteideas.net/book/the-book-2nd.html

## Policy Gradient aur Deep RL | 3 | 58
K: Table yaad rakhne ki jagah seedha aadat badlo: jo chala, use zyada karo.
M: **Policy** = kis haalat mein kya karna. **Policy gradient** achhe nateeje wale kaam ki chance badhata hai. **PPO** mashhoor tareeka. **DQN** = Q-table ki jagah neural network.
G: Asli duniya mein seedha seekhne dena. Pehle simulator.
Y: Value seekho ya aadat seekho.
P: LLM ki RLHF mein bhi yahi parivaar.

## Active Learning | 3 | 59
K: Teacher se wahi sawaal poocho jo samajh nahi aa raha.
M: Model jin par sabse kam pakka hai, unhi ko label karwao. **Weak supervision** = chhote niyamon se kachche label.
G: Sirf mushkil example: aam wale chhoot jaate hain. Thode random bhi.
Y: Label ka paisa sahi jagah.
P: 10,000 ki jagah 1,000 label mein kaam.

## Transfer aur Few-shot | 2 | 59, 64
K: Harmonium aata hai to piano jaldi aata hai.
M: Pehle se sikhe model ko thode data par lagana. Embedding + logistic regression bahut achha shuru.
G: Bilkul alag duniya ke model se umeed.
Y: Zero se mat shuru karo.
P: 200 photo ho tab bhi classifier ban sakta hai.

## Federated Learning | 3 | 59
K: Sab ghar par padho, sirf notes ka saar teacher ko bhejo.
M: Data phone par hi, sirf model ka badlaav bahar. Beech mein jodte hain.
G: Isse apne aap poori privacy maanna. Badlaav se bhi kuch pata chal sakta hai.
Y: Model data ke paas jaye.
P: Keyboard, hospital.

# Deep Learning
> Neev

## Neural Network zero se | 2 | 60
K: Chhote-chhote faislon ki kai mezein, ek ke baad ek.
M: Guna, jod, activation; peeche ki taraf galti baantna (**backprop**). NumPy mein 40 line.
G: Saare weights 0 se shuru: sab neuron ek jaise reh jaate hain.
Y: Aage jawab, peeche galti.
P: Ek baar khud likho, phir PyTorch.
- video | Neural networks (3Blue1Brown) | https://www.3blue1brown.com/topics/neural-networks

## Vanishing aur Exploding Gradient | 3 | 62
K: Kaan mein baat 20 bachchon se guzre: ya to gayab, ya cheekh.
M: Gehre network mein dhalaan bahut chhoti ya bahut badi ho jaati hai. Ilaaj: ReLU, sahi **initialization**, normalization, residual, **gradient clipping**.
G: Aur gehra network laga kar theek karne ki koshish.
Y: Dhalaan ka size bhi dekho.
P: Loss NaN: LR kam, clip lagao, input mein NaN dhoondo.

## PyTorch | 2 | 61
K: NumPy jise dhalaan nikalna bhi aata hai, aur GPU par bhi chalta hai.
M: **Tensor**, **autograd**, `nn.Module`, `DataLoader`. Loop: forward, loss, `zero_grad`, `backward`, `step`.
```python
for X, y in loader:
    loss = loss_fn(model(X), y)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```
G: Jaanch ke waqt `model.eval()` aur `torch.no_grad()` bhoolna.
Y: Paanch line, har training.
P: Pehle ek chhote batch ko ratta marwao. Nahi ho raha to bug hai.
- official | Learn the Basics (PyTorch) | https://docs.pytorch.org/tutorials/beginner/basics/intro.html

## TensorFlow, Keras, JAX | 2 | 61
K: PyTorch ek rasoi hai. TensorFlow doosri. Keras aisa bawarchi jo dono mein pakata hai.
M: **TensorFlow** = Google ka deep learning auzaar. **Keras 3** = aasaan chaadar jo TensorFlow, JAX ya PyTorch par chalti hai. **JAX** = NumPy jaisa, gradient aur tez compile ke saath.
G: Teeno ek saath seekhna. Ek ko gehra karo, baaki padhna aa jayega.
Y: Naya project PyTorch, purana code Keras.
P: Purani company ke code mein `model.fit` dikhega, wahi forward-loss-backward-step hai.
- official | Keras 3 | https://keras.io/keras_3/

## Deep Learning Debugging | 2 | 62
K: Bulb nahi jala: pehle plug dekho, phir bijli ghar.
M: Kram: ek batch ko ratta marwao, shape aur label chhaapo, shuru ka loss andaze jaisa hai?, LR badlo, train/val graph.
G: Ek saath 5 cheez badalna.
Y: Chhote se bade ki taraf.
P: Yeh list deewar par laga lo.
- article | A Recipe for Training Neural Networks | https://karpathy.github.io/2019/04/25/recipe/
- article | Deep Learning Tuning Playbook | https://github.com/google-research/tuning_playbook

## Optimizers aur Learning Rate Schedule | 2 | 62
K: Shuru mein bade kadam, manzil ke paas chhote.
M: **SGD + momentum**, **Adam**, **AdamW**. **Warmup** aur **cosine** schedule.
G: Loss NaN ho to sabse pehle learning rate dekho.
Y: AdamW se shuru.
P: LR ke 4-5 number chhoti daud mein aazmao.

## Dropout, BatchNorm, Early Stopping | 2 | 62
K: Practice mein kabhi ek khiladi bench par: team ek par tiki na rahe.
M: **Dropout** = kuch neuron band. **BatchNorm** = beech ke number sambhalna. **Weight decay**, **early stopping**.
G: Test ke waqt dropout chalu.
Y: Ratta rokne ke tareeke.
P: Pehla ilaaj phir bhi zyada aur alag data.

> Dhaanche

## CNN | 2 | 63
K: Chhoti khidki poori photo par sarkao, har jagah "kona hai kya?" poocho.
M: **Filter** sarakta hai, **pooling** chhota karta hai. Pehle line, phir shakal, phir cheez. **ResNet** = shortcut wale gehre CNN.
G: Photo ko seedha lambi line bana kar dense network.
Y: Ek khidki, har jagah.
P: Khud se nahi, pehle se sikhe model se shuru.
- course | CS231n (Stanford) | https://cs231n.github.io/convolutional-networks/

## Transfer Learning (photo) | 2 | 64
K: Painter ko naya phool banana jaldi aa jaata hai.
M: Sikha hua model lo, aakhri parat badlo, pehle wahi sikhao, phir dheere baaki kholo.
G: Us model ki photo taiyaari (size, normalize) na karna.
Y: Neev purani, chhat nayi.
P: Zyada tar photo project ka sahi raasta.
- official | Transfer learning (PyTorch) | https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html

## Data Augmentation | 2 | 64
K: Wahi billi, thodi tedhi, thodi andheri: phir bhi billi.
M: Ghumao, kaato, rang badlo: muft example. Sirf train par.
G: 6 ko ghuma kar 9 bana dena!
Y: Aisa badlo ki jawab na badle.
P: Asli camera ki kharabi ki nakal karo.

## Object Detection, Segmentation | 2 | 64
K: "Photo mein kutta hai" vs "kutta yahan" vs "kutte ke yeh pixel".
M: **YOLO** jaise model dabbe banate hain, **U-Net** jaise har pixel. Naap: **IoU**, **mAP**.
G: Dabbon ke label jaldi-jaldi banana.
Y: Kya, kahan, kaunse pixel.
P: Ginti, suraksha, kheti ki bimari.

## RNN, LSTM, GRU | 2 | 65
K: Kahani sunte hue ek chhoti yaad saath rakhna.
M: Ek-ek kadam padho, **hidden state** badlo. **LSTM/GRU** ke darwaze tay karte hain kya bhoolna hai.
G: Bahut lambe text par: purana bhool jaata hai, aur saath-saath chal nahi sakta.
Y: Kram se padhne wala.
P: Aaj bhasha mein Transformer, chhote sensor data mein kabhi-kabhi LSTM.
- article | Understanding LSTM Networks | https://colah.github.io/posts/2015-08-Understanding-LSTMs/

## Attention aur Transformer | 2 | 65
K: Sawaal ka jawab dene ke liye poori kitaab nahi, zaroori line par ungli.
M: Har hissa sab hisson ko dekh kar wazan deta hai, sab saath-saath. Poori kahani AI Roadmap aur AI Agents book ke Part 11 mein.
G: Chhote table data par transformer.
Y: Dhyan hi chaabi.
P: Bhasha, photo, awaaz, sab mein.
- article | The Illustrated Transformer | https://jalammar.github.io/illustrated-transformer/

## Autoencoder, VAE, GAN | 3 | 66
K: Autoencoder: kahani ko 5 shabd mein chhota karo, phir dobara sunao. GAN: nakli note wala vs police.
M: **Autoencoder** = chhota karo, wapas banao; galti zyada = ajeeb cheez. **VAE** = usse naya bhi. **GAN** = banane wala aur pakadne wala ka muqabla.
G: GAN ki training ka bigadna (ek hi cheez baar-baar) aam hai.
Y: Chhota karo, banao, muqabla karo.
P: Aaj photo banane mein diffusion aage; autoencoder anomaly mein kaam ka.

# MLOps: asli duniya
> Live karna

## Model Save aur Version | 1 | 67
K: Achaar ki barni par tareekh aur naam likhte hain.
M: Poori pipeline save (`joblib`), saath mein: data version, library version, metric, **model card**. **ONNX** = alag bhasha/machine ke liye.
G: Anjaan pickle/joblib file kholna: usme chhupa code chal sakta hai.
Y: File + parchi.
P: Load ke turant baad ek jaana hua example chala kar jaancho.
- official | Model persistence (scikit-learn) | https://scikit-learn.org/stable/model_persistence.html

## Model Serving (API) | 2 | 68
K: Halwai ki dukaan: order aaya, garam jalebi di.
M: **Online** (API, turant), **batch** (raat ko sabka), **streaming**. FastAPI + Pydantic + Docker.
G: Har request par model load karna. Shuru mein ek baar.
Y: Batch se kaam chale to batch.
P: Jawab ke saath model version bhi bhejo.

## Online, Batch, Streaming Prediction | 2 | 68
K: Garam jalebi, raat ka tiffin, ya chalti belt.
M: **Online** = abhi jawab, milliseconds. **Batch** = raat ko sabka, table mein. **Streaming** = event aate hi.
G: Sab ko real-time banana. Mehnga aur nazuk.
Y: Faisla kab hota hai, usi se chuno.
P: Churn: batch. Card fraud: online.

## Experiment Tracking (MLflow) | 2 | 69
K: Cook ki diary: kis din kitna namak, kaisa bana.
M: Har daud ka parameter, metric, file, code version. **Registry** = kaunsa live hai.
G: "final_v2_asli_final.pkl".
Y: Na likha to hua hi nahi.
P: Pehle din se lagao, 5 line ka kaam hai.
- official | MLflow docs | https://mlflow.org/docs/latest/

## Data Versioning (DVC) | 2 | 69
K: Kis aate ki roti thi, yeh bhi pata ho.
M: Bada data Git mein nahi, uski parchi Git mein; asli file storage mein.
G: Sirf code ka version rakhna.
Y: Code + data + model = ek nateeja.
P: Shuru mein tareekh wala folder aur checksum bhi chalega.
- official | DVC docs | https://dvc.org/doc

## ML Testing aur CI | 2 | 70
K: Nayi dawai: asar bhi jaancho, nuksaan bhi.
M: Data test, code test, **model test**: naam badalne se jawab na badle (invariance), kamai badhe to risk na badhe (directional), kam se kam number.
G: Sirf ek aggregate number.
Y: Har purani galti ek test.
P: CI chhote data par poori pipeline chalaye.
- article | Rules of ML (Google) | https://developers.google.com/machine-learning/guides/rules-of-ml

> Nazar

## Data Drift aur Concept Drift | 2 | 71
K: Garmiyon ka menu December mein nahi chalta.
M: **Data drift** = input badla. **Concept drift** = rishta badla. Naap: **PSI**, KS test, aur asli label aane par metric.
G: Har chhote drift par alarm. Log dekhna band kar denge.
Y: Model doodh hai, achaar nahi.
P: Pehle yeh teen dekho: khaali khaane, andaze ka average, input ki had.
- opensource | Evidently | https://docs.evidentlyai.com/

## PSI aur Monitoring | 2 | 71
K: Roz ka bukhaar naapna: 98.6 se kitna door?
M: **PSI** = purani aur nayi shakal ka farak ek number mein. Aam ishaara: 0.1 se kam theek, 0.25 se upar dekho. Yeh andaza hai, kanoon nahi.
G: Label ka intezaar kiye bina "model theek hai" bolna.
Y: Input, andaza, nateeja: teeno par nazar.
P: Label der se aate hain to beech mein andaze ki shakal dekho.

## Retraining | 2 | 72
K: Har saal naya syllabus.
M: Tay samay par, ya number girne par. Naya model purane ko **naye test** par haraye, tabhi badlo (champion/challenger).
G: Bina jaanch auto-deploy.
Y: Dobara sikhao, dobara jaancho.
P: Rollback ek button ka ho.

## A/B Testing Models | 2 | 72
K: Do chai, do group, bina bataye.
M: Users ko kismat se baanto, business ka number naapo. Pehle **shadow**, phir **canary**.
G: Beech mein baar-baar dekh kar jeet bata dena.
Y: Offline number ishaara, A/B faisla.
P: Pehle hi likho: kitne din, kitne log, kaunsa number.

## Workflow Orchestration | 3 | 72
K: Shaadi ka manager: kaun kab, kiske baad, na aaye to kya.
M: Airflow, Prefect, Dagster: kadam, kram, retry, alert.
G: Ek cron se kaam chal raha ho phir bhi bada system.
Y: Kram + retry + khabar.
P: Raat ki training aur batch andaza.
- official | Airflow docs | https://airflow.apache.org/docs/

> Zimmedari aur design

## Fairness aur Bias | 2 | 73
K: Tarazu ek dukaandaar ke liye theek, doosre ke liye halka.
M: Har group ka alag number: kitne chune, recall kitna. Pin code, naam jaise column **proxy** ban jaate hain.
G: "Gender column hata diya, ab insaaf" maanna.
Y: Sabka average nahi, har group ka number.
P: Fairness ke naap aapas mein takraate hain. Kaunsa chuna, kyun, likho.
- official | Fairlearn | https://fairlearn.org/

## ML mein Privacy | 2 | 73
K: Doctor ki parchi sabko nahi dikhate.
M: Kam data lo, pehchaan hatao, kitne din rakhoge tay karo. **Differential privacy** = thoda shor taaki ek insaan na pehchana jaye.
G: Naam hata kar "anonymous" bolna. Janm-tareekh + pin code se bhi pehchaan ho jaati hai.
Y: Jo zaroori nahi, mat lo.
P: India DPDP Act, GDPR.

## ML System Design | 3 | 74
K: Naksha pehle, eent baad mein.
M: Sawaal, metric, data, features, model, serving, nazar, fail hone par kya, kharcha.
G: Seedha "deep learning lagayenge".
Y: Simple se shuru, naap kar bada.
P: Interview mein baseline aur monitoring bolna sabse zyada chhoot-ta hai.
- course | Made With ML | https://madewithml.com/

## Data Lake, Warehouse, Lakehouse | 2 | 74
K: Warehouse = saaf almari, har cheez ka khaana. Lake = bada talaab, sab daal do.
M: **Warehouse** = tay table, report ke liye. **Lake** = kachcha data, ML ke liye. **Lakehouse** = lake ki sasti jagah par table ke niyam.
G: Bina naam-pate ke daalna. Lake daldal ban jati hai.
Y: Saaf almari, bada talaab, ya dono ka mel.
P: Feature banane ka data aksar yahin se aata hai.

## Kubeflow | 3 | 74
K: Ek poora karkhana jisme har machine ML ke kaam ki hai.
M: Kubernetes par ML pipeline, bade training job aur serving chalane ke projects ka parivaar.
G: 3 logon ki team mein lagana. Karkhana sambhalne mein hi din nikal jayega.
Y: Kubernetes pehle se ho aur kai ML team hon, tab.
P: Chhoti team: cron + MLflow kaafi.
- official | Kubeflow Introduction | https://www.kubeflow.org/docs/started/introduction/

## Kaggle vs Asli Kaam | 1 | 74
K: Net practice aur asli match.
M: Kaggle: saaf data, tay metric. Asli: gandi data, dhundhla sawaal, live rakhna, log ko samjhana. Dono se alag cheez seekhte ho.
G: Sirf certificate jodna.
Y: Ek poora project das adhoore se behtar.
P: Portfolio: sawaal, faisle, number, demo, aur kya nahi chala.
- course | Kaggle Learn | https://www.kaggle.com/learn

# Project Ready
> Banao

## Project: Ghar ka Daam | 1 | 28, 32
K: Pehla ghar kaagaz par.
M: Regression: EDA, baseline, linear, boosting, MAE, galti ka graph.
G: Location jaisi sabse zaroori cheez bhoolna.
Y: Chhota par poora.
P: README: baseline kitna, tumhara kitna, kahan chookta hai.

## Project: Spam Filter | 1 | 37, 57
K: Darwaze par chowkidar.
M: TF-IDF + Naive Bayes/logistic, precision par nazar, chhoti API.
G: Dost ki asli mail spam mein.
Y: Precision pehle.
P: 20 apne messages par aazmao.

## Project: Customer Segments | 2 | 48, 50
K: Grahak ke dher: roz wale, tyohaar wale, ek baar wale.
M: Recency, frequency, paisa (**RFM**), scale, K-Means, naam, har dher ke liye ek kaam.
G: Chart bana kar ruk jaana.
Y: Dher + naam + kaam.
P: Dukaandaar ko 1 panne ki report.

## Project: Photo Classifier | 2 | 63, 64
K: Patte dekh kar ped ka naam.
M: 5 tarah ki 100-100 photo, transfer learning, confusion matrix, chhota web page.
G: Sab photo ek hi mez par: model mez pehchanega.
Y: Alag roshni, alag jagah.
P: Galat wali 20 photo khud dekho.

## Final Project: Churn Prediction | 3 | 74
K: Kaunsa grahak jaane wala hai, jaane se pehle pata chale.
M: Kachcha data se: jaanch, pipeline, tuning, keemat wala threshold, model card, API, tests, drift report, Docker, CI. Book ke Part 12 mein poora code.
G: "Jaane wale" ki tareekh ke baad ka data feature mein.
Y: Yahi project tumhe ready banata hai.
P: GitHub par daalo, README mein faisle aur unki wajah.
