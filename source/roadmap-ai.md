# Taiyaari

## Basic Backend Development | 1 | 1
K: Natak mein stage par hero dikhta hai, par light aur awaaz parde ke peeche se aati hai. Backend wahi parde ke peeche wala kaam hai.
M: Backend = server par chalne wala code. Uske teen kaam: **request lena**, **niyam check karna**, **data rakhna**. AI agent zyada tar backend mein hi rehta hai.
G: Niyam sirf frontend mein lagana. Koi bhi seedha backend ko request bhej sakta hai, isliye asli jaanch backend mein ho.
Y: Request lo, jaancho, data rakho, jawab do.
P: Tumhare agent ka `/chat` endpoint, users ka login aur baatcheet ka database, sab backend hai.

## Git and Terminal Usage | 1 | 2, 3
K: Game mein "save point" hota hai. Haar gaye to wahin se dobara. Git code ka save point hai, aur terminal woh jagah jahan tum computer ko likh kar hukum dete ho.
M: **Terminal** mein command likhte hain (`ls`, `cd`). **Git** har badlaav ka itihaas rakhta hai. **Commit** = ek save. **Branch** = alag kaapi jisme bina dar ke kaam karo.
```bash
git switch -c naya-tool      # alag branch
git add tool.py
git commit -m "mausam tool jodo"
git push -u origin naya-tool
```
G: `.env` ya API key commit kar dena. Baad mein file hatane se bhi purane commit mein key rehti hai. Key turant badlo.
Y: Chhote commit, saaf message, secrets kabhi nahi.
P: Har team mein kaam branch se shuru hota hai aur Pull Request se judta hai. Coding agents bhi yahi karte hain.

## REST API Knowledge | 1 | 4
K: Hotel mein tum kitchen mein nahi jaate. Waiter ko order dete ho, woh khana laata hai. API wahi waiter hai.
M: Do program HTTP se baat karte hain. **GET** = dikhao, **POST** = naya banao, **PUT/PATCH** = badlo, **DELETE** = hatao. Jawab ke saath **status code** aata hai: `200` theek, `404` nahi mila, `429` bahut zyada request, `500` server ki gadbad.
```python
import httpx
r = httpx.get("https://api.example.com/mausam",
              params={"shehar": "Pune"}, timeout=10)
r.raise_for_status()          # galat status par ruk jao
print(r.json())
```
G: `timeout` na lagana. Server atka to tumhara program bhi hamesha ke liye atka.
Y: Method + pata + data bhejo, status code dekh kar aage badho.
P: LLM ko bulana bhi ek POST request hi hai. Agent ke zyada tar tools bhi andar se API hote hain.

# AI ki duniya
> AI ka ghar

## AI kya hai | 1 | 51
K: Chhota bachcha pehle girta hai, phir chalna seekh jaata hai. Computer se bhi hum samajhdaari wale kaam karwana chahte hain: pehchanna, samajhna, faisla lena.
M: **Artificial Intelligence** = computer se woh kaam karwana jisme aam taur par insaan ka dimaag lagta hai. Yeh sabse bada dabba hai. Iske andar Machine Learning, uske andar Deep Learning, aur uske andar aaj ke LLM aate hain.
G: AI ko jaadu ya zinda samajhna. Yeh ganit aur data se bana program hai.
Y: AI bada ghar hai. ML, DL aur GenAI uske andar ke kamre hain.
P: Pehla sawaal hamesha yeh ho: kya is kaam mein AI chahiye bhi, ya do line ka `if` kaafi hai?
- article | What is AI? (IBM) | https://www.ibm.com/think/topics/artificial-intelligence

## Rules vs Learning | 1 | 51
K: Dadi ki recipe mein har kadam likha hai: yeh rules hain. Par tumne cycle chalana kitaab se nahi, kar-kar ke seekha: yeh learning hai.
M: **Rule-based** program mein insaan niyam likhta hai. **Machine Learning** mein hum example dete hain aur program khud niyam nikalta hai.

| | Rules | Learning |
|---|---|---|
| Kab achha | niyam saaf aur kam | niyam likhna mushkil |
| Example | GST ka hisaab | photo mein billi |
G: Har jagah ML lagana. Tax ka hisaab ML se karoge to kabhi-kabhi galat aayega.
Y: Niyam likh sakte ho to likho. Nahi likh sakte to seekhne do.
P: Asli systems dono milate hain: model andaza lagata hai, rules use had mein rakhte hain.

## Machine Learning | 1 | 51
K: Aam wala haath laga kar bata deta hai ki aam meetha hai. Usne hazaron aam dekhe hain. Kisi ne use formula nahi diya.
M: Data se pattern seekhna. **Training** = seekhna. **Inference** = seekha hua istemaal karna. Teen badi kism: **supervised** (jawab ke saath example), **unsupervised** (bina jawab), **reinforcement** (inaam se seekhna).
G: Sirf training data par number dekh kar khush hona. Asli imtihaan naye data par hota hai.
Y: Example do, pattern seekhega, naye par andaza lagayega.
P: Spam filter, loan ka risk, dukaan ki sales ka andaza. Poori kahani `ML Roadmap` page par hai.
- course | Machine Learning Crash Course (Google) | https://developers.google.com/machine-learning/crash-course

## Deep Learning | 1 | 51, 53
K: Relay race mein ek khiladi doosre ko baton deta hai. Deep learning mein ek parat apna kaam karke agli parat ko deti hai.
M: Bahut saari paraton wala **neural network**. Pehli parat chhoti cheezein dekhti hai (line, kona), aage wali badi (aankh, chehra). "Deep" ka matlab hai bahut saari paratein.
G: Chhote table wale data par seedha deep learning lagana. Wahan aksar tree wale models (jaise XGBoost) aasaan aur behtar rehte hain.
Y: Photo, awaaz, bhasha: deep learning. Chhoti table: pehle simple ML.
P: Face unlock, awaaz se likhna, aur saare LLM isi par bane hain.
- course | Practical Deep Learning (fast.ai) | https://course.fast.ai/

## Generative AI | 1 | 51
K: Ek bachcha batata hai "yeh billi hai". Doosra khud billi ki drawing banata hai. Doosra wala generative hai.
M: Nayi cheez banane wala AI: text, photo, awaaz, video, code. **Discriminative** model pehchanta hai, **generative** model banata hai. **Foundation model** = bahut data par sikha bada model jisse kai kaam nikalte hain.
G: Banayi hui cheez ko sach maan lena. Model sundar jhooth bhi bana sakta hai.
Y: Pehchanna alag, banana alag. GenAI banata hai.
P: Product ka description, support ka jawab, test data, design ka pehla draft.

## Narrow AI, AGI, Superintelligence | 1 | 52
K: Shatranj ka champion zaroori nahi ki chai bhi banaye. Aaj ka AI bhi apne kaam mein tez hai, har kaam mein nahi.
M: **Narrow AI** = kuch tay kaam. **AGI** = insaan jitna har tarah ka kaam; iski ek pakki paribhasha par sab sehmat nahi hain. **Superintelligence** = insaan se bahut aage, abhi ek vichaar.
G: News ki headline se faisla lena ki "AGI aa gaya". Poocho: kaunse test par, kisne naapa?
Y: Kaam dekho, naam nahi.
P: Client ko hamesha batao ki system kya kar sakta hai aur kya nahi.

## AI ka itihaas | 1 | 52
K: Pahaad chadhte waqt kabhi tez chalte hain, kabhi thak kar baithte hain. AI ki kahani mein bhi tezi aur "sardi" dono aayi.
M: 1950: Turing ka sawaal, "kya machine soch sakti hai?" 1956: "AI" naam mila. Beech mein **AI winter**: paisa aur umeed kam. 2012: **AlexNet** ne photo pehchanne mein badi chhalaang lagayi. 2017: **Transformer** paper. 2022: **ChatGPT** aam logon tak.
G: Sochna ki AI kal hi paida hua. Bahut se idea purane hain; data aur computer ab bade hue.
Y: Idea + data + tez computer = aaj ka AI.
P: Purani galtiyon se seekho: zyada vaada, kam kaam = project band.

> Neural network ki neev

## Neural Network | 2 | 53
K: Class monitor teen dost se poochta hai, par sabki baat ka wazan barabar nahi. Sabko jod kar faisla leta hai. Ek neuron yahi karta hai.
M: **Neuron** = inputs ko **weight** se guna karo, jodo, **bias** milao, phir activation. Bahut saare neuron = **layer**. Bahut saari layer = network. Yeh saare weights model ke **parameters** hain.
```python
inputs  = [1.0, 0.5]        # mausam achha, thoda thaka
weights = [0.9, -0.4]       # mausam zyada zaroori
bias = -0.3
z = sum(i * w for i, w in zip(inputs, weights)) + bias
print("khelne jao" if z > 0 else "ghar raho", round(z, 2))
```
G: Yeh sochna ki yeh sach mein dimaag jaisa hai. Naam wahan se aaya hai, kaam ganit ka hai.
Y: Guna, jod, activation. Bas yahi baar-baar.
P: "7B model" ka matlab: 7 billion aise weights.
- video | Neural networks (3Blue1Brown) | https://www.3blue1brown.com/topics/neural-networks

## Activation Functions | 2 | 53
K: Darwaze par guard kehta hai: "ticket hai to andar, nahi to bahar." Activation yahi tay karta hai ki signal kitna aage jaye.
M: **ReLU** = minus ko 0 kar do. **Sigmoid** = 0 se 1 ke beech. **Softmax** = kai numbers ko percent mein badlo jinka jod 100% ho. **GELU/SwiGLU** = LLM mein aam. Activation na ho to kitni bhi paratein lagao, sab milkar ek seedhi line hi rahengi.
G: Beech ki paraton mein har jagah sigmoid lagana. Gehre network mein seekhna bahut dheema ho jaata hai.
Y: Activation se hi network tedhi cheezein seekhta hai.
P: Softmax tumhe roz milega: LLM agla token chunne se pehle yahi lagata hai.

## Loss Function | 2 | 54
K: Teacher copy check karke batati hai "10 mein se 4 galat". Loss wahi number hai: kitni galti hui.
M: Model ka jawab aur sahi jawab kitne door hain. Number wale kaam mein **MSE**, chunne wale kaam mein **cross-entropy**. LLM ki training bhi cross-entropy se hoti hai: sahi agle token ko kitni kam chance di, utni saza.
G: Loss aur accuracy ko ek samajhna. Loss kam hote hue bhi tumhara asli kaam bigad sakta hai.
Y: Loss kam karna hi training hai.
P: Training ke waqt loss ka graph dekho: gir raha hai, ruk gaya, ya phat gaya?

## Gradient Descent | 2 | 54
K: Kohre mein pahaad se utarna hai. Pair se dhalaan mehsoos karo aur neeche ki taraf ek kadam lo. Phir dobara.
M: **Gradient** = kis taraf jaane se loss badhega. Uski ulti taraf chhota kadam lo. Kadam ka size = **learning rate**. **SGD** aur **Adam/AdamW** kadam lene ke tareeke hain.
```python
w = 0.0                      # chahiye: w * 2 == 6
for _ in range(20):
    galti = w * 2 - 6
    w -= 0.1 * (2 * galti * 2)   # dhalaan ki ulti taraf
print(round(w, 3))           # 3.0
```
G: Learning rate bahut bada rakhna. Model ghaati ke aar-paar koodta rehta hai.
Y: Dhalaan dekho, chhota kadam lo, dohrao.
P: Fine-tuning mein sabse pehle yahi number sambhalna padta hai.
- course | Gradient descent (Google) | https://developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent

## Backpropagation | 3 | 54
K: Match haare to coach peeche jaata hai: aakhri over, us se pehle ka over, kiski kitni galti. Backprop bhi peeche ki taraf jaata hai.
M: Loss se shuru karke, parat-dar-parat peeche jaate hue har weight ka hissa nikalna. Ganit ka naam **chain rule**. Libraries (PyTorch) ise khud kar deti hain: `loss.backward()`.
G: PyTorch mein `optimizer.zero_grad()` bhoolna. Purani galti ka hisaab naye mein jud jaata hai.
Y: Forward mein jawab, backward mein kiski kitni galti.
P: Seedha likhna kam padega, par training phate to yahi samajh kaam aati hai.
- opensource | micrograd (Andrej Karpathy) | https://github.com/karpathy/micrograd

## Epoch, Batch, Learning Rate | 2 | 54
K: Poori kitaab ek baar padhna = epoch. Ek baar mein 5 panne padhna = batch. Padhne ki raftaar = learning rate.
M: **Epoch** = poora data ek baar. **Batch** = ek kadam mein kitne example. **Step** = ek batch ke baad weights ka badlaav. Yeh sab **hyperparameters** hain: inhe tum chunte ho, model nahi seekhta.
G: "Zyada epoch = zyada achha" maanna. Ek had ke baad model ratta maarne lagta hai.
Y: Parameters model seekhta hai, hyperparameters tum chunte ho.
P: GPU mein jagah kam? Batch chhota karo aur **gradient accumulation** lagao.

## Overfitting | 2 | 54
K: Aman ne pichhle saal ka paper ratt liya. Wahi paper aaya to 100, naya aaya to 20.
M: Training data par bahut achha, naye data par kharab = **overfitting**. Dono par kharab = **underfitting**. Isliye data ke teen hisse: **train**, **validation** (chunne ke liye), **test** (aakhri imtihaan). Ilaaj: zyada data, chhota model, dropout, jaldi rukna.
G: Test data dekh-dekh kar model sudharna. Phir woh test bhi ratta ban jaata hai.
Y: Naye sawaal par number hi asli number hai.
P: Prompt bhi overfit hota hai! Sirf 5 example par prompt sudharoge to chhatha toot jaayega.

> AI ke kaam

## NLP: bhasha samajhna | 1 | 55
K: Dadi ka "haan haan, theek hai" kabhi haan hota hai, kabhi gussa. Bhasha mein matlab shabd se aage hota hai.
M: **Natural Language Processing** = computer aur insaani bhasha. Kaam: **sentiment** (khush ya naraz), **NER** (naam, jagah, tareekh nikalna), **classification**, **translation**, **summarization**, sawaal-jawab.
G: Bada LLM har chhote kaam par lagana. Lakhon messages ko 3 dher mein baantna ho to chhota classifier sasta aur tez hai.
Y: Pehle kaam ka naam pehchano, phir auzaar chuno.
P: Support tickets ko team mein baantna, review se shikayat nikalna.
- course | LLM Course (Hugging Face) | https://huggingface.co/learn/llm-course/chapter1/1

## Computer Vision | 1 | 55
K: Tum photo dekh kar bol dete ho "yeh Riya hai". Computer ke liye photo sirf numbers ki table hai.
M: Photo/video samajhna. **Classification** (kya hai), **detection** (kahan hai, dabba banao), **segmentation** (har pixel kiska), **OCR** (photo se text). Models: **CNN** aur **Vision Transformer**.
G: Saaf studio photo par test karna. Asli duniya mein andhera, dhundhla aur tirchha sab aata hai.
Y: Photo = numbers ki table. Model usme pattern dhoondta hai.
P: Bill scan, factory mein kharab maal pakadna, gaadi ki number plate.
- course | Computer Vision Course (Hugging Face) | https://huggingface.co/learn/computer-vision-course/unit0/welcome/welcome

## Speech: STT aur TTS | 1 | 55, 84
K: Ek dost sun kar likhta hai, doosra likha hua padh kar sunata hai.
M: **Speech-to-Text (STT/ASR)** = awaaz se text. **Text-to-Speech (TTS)** = text se awaaz. **Speaker diarization** = kaun kab bola.
G: Sirf saaf English par test karna. Shor, Hinglish aur alag lehja alag se jaancho.
Y: STT sunta hai, TTS bolta hai.
P: Call center ki recording ka saar, bol kar order lena.
- course | Audio Course (Hugging Face) | https://huggingface.co/learn/audio-course/chapter0/introduction

# LLM Fundamentals
> LLM kya hai

## Transformer Models and LLMs | 1 | 5
K: Dost bole "Chanda mama door..." aur tum bol do "ke". LLM bhi agla tukda batane ka khel khelta hai, bas usne bahut zyada padha hai.
M: **LLM** = bahut bade text par sikha model jo **agla token** batata hai. **Transformer** = uska dhaancha. **Attention** = har token doosre tokens ko dekh kar tay karta hai kaun zaroori hai.
G: LLM ko sach ki kitaab samajhna. Woh sambhav jawab deta hai, isliye bharose se galat bhi bolta hai.
Y: LLM = agla tukda, phir agla, phir agla.
P: Chat, code, saar, agent: sabke andar yahi ek khel chal raha hai.

> Model Mechanics

## Tokenization | 1 | 6, 56
K: Maa roti ke tukde karke khilati hai. Model bhi text ko tukdon mein khaata hai.
M: **Token** = text ka tukda: poora shabd, aadha shabd ya nishaan. **Tokenizer** text ko token number mein badalta hai. Hindi mein aksar English se zyada token lagte hain.
```python
import tiktoken
t = tiktoken.get_encoding("o200k_base")
print(len(t.encode("Namaste duniya")), "tokens")
```
G: "1 shabd = 1 token" maan kar bill ka andaza lagana.
Y: Model shabd nahi, token dekhta hai. Paisa bhi token ka lagta hai.
P: Request bhejne se pehle token gino: bill aur context, dono sambhalte hain.

## Context Windows | 1 | 7
K: Padhai ki mez par 5 kitaabein aati hain. Chhathi rakhni ho to ek hatao.
M: Ek request mein model kitne tokens dekh sakta hai. Isme system prompt, purani baatein, tool ke jawab **aur** naya jawab, sab aata hai. Model ko pichhli request yaad nahi rehti, history dobara bhejni padti hai.
G: Mez badi hai to sab kuch daal dena. Bheed mein zaroori baat kho jaati hai, aur bill badhta hai.
Y: Kam par sahi saamaan = achha jawab.
P: Lambi chat mein purani baaton ka saar banao, aur zaroori niyam hamesha rakho.

## Token Based Pricing | 1 | 8, 69
K: Auto ka meter: jitne kilometer, utna kiraya. Yahan kilometer token hain.
M: **Input** aur **output** token ka alag rate, output aksar mehnga. Reasoning ke chhupe token bhi gine jaate hain. **Prompt caching** se dohraya input sasta padta hai.
```python
rate_in, rate_out = 100, 500      # nakli: Rs per 10 lakh token
bill = (3000 * rate_in + 500 * rate_out) / 1_000_000
print(f"Rs {bill:.2f} ek request")
```
G: Sirf ek request ka kharcha dekhna. Agent ek kaam mein 20 request kar sakta hai.
Y: Kharcha = token x rate x kitni baar.
P: "Ek ticket hal karne ka kharcha" naapo, "ek call ka" nahi.

> Generation Controls

## Temperature | 1 | 9, 63
K: Class mein seedha bachcha hamesha ek hi jawab deta hai. Mastikhor har baar kuch naya bolta hai. Temperature masti ka button hai.
M: Kam = jawab lagbhag same aur seedha. Zyada = alag-alag aur kabhi ajeeb. Ganit: softmax se pehle scores ko temperature se bhaag dete hain.
G: "Temperature 0 = hamesha bilkul same" maanna. Server par chhote farak phir bhi aa sakte hain. Kuch reasoning models yeh button lete hi nahi.
Y: Data nikalna: kam. Kahani likhna: zyada.
P: Ek hi button badlo (temperature **ya** top-p), dono saath nahi.

## Top-k | 1 | 64
K: Kaptaan kehta hai: "sirf sabse achhe 5 khiladiyon mein se chuno." Baaki bench par.
M: Agla token chunte waqt sirf upar ke **k** tokens rakho, baaki hatao, phir unhi mein se chuno. `k=1` ka matlab hamesha sabse upar wala (greedy).
G: Har company ki API mein top-k nahi hota. Docs dekho.
Y: Top-k = ginti ki had.
P: Local model (Ollama, vLLM) chalate waqt yeh button milega.
- article | How to generate text (Hugging Face) | https://huggingface.co/blog/how-to-generate

## Top-p | 1 | 9, 64
K: Laddu bade se chhote rakho aur tab tak uthao jab tak pet 90% na bhare. Kabhi 2 laddu, kabhi 10.
M: Upar se tokens jodte jao jab tak unki chance ka jod **p** na ho jaye. Sirf un mein se chuno. Model pakka ho to kam token bachte hain, confuse ho to zyada. Doosra naam: **nucleus sampling**.
```python
chance = {"chai": .6, "doodh": .25, "paani": .1, "petrol": .05}
jod, bache = 0, []
for shabd, c in chance.items():       # bade se chhota
    bache.append(shabd); jod += c
    if jod >= 0.9: break
print(bache)          # ['chai', 'doodh', 'paani']
```
G: Top-p aur top-k ko ek samajhna. Top-k ginti dekhta hai, top-p chance ka jod.
Y: Top-p = chance ke jod ki had.
P: Shuru mein default chhod do. Jaanch (eval) dekh kar hi badlo.

## Min-p | 3 | 64
K: "Topper ke number ka kam se kam 10% laao, tabhi team mein." Topper kamzor ho to had bhi neeche aati hai.
M: Sabse upar wale token ki chance x **min_p** se kam wale sab hata do. Yeh model ke bharose ke hisaab se apne aap badalta hai. Zyada tar local servers mein milta hai.
G: Teeno filter (top-k, top-p, min-p) ek saath sakht karna. Samajh hi nahi aayega kisne kya hataya.
Y: Min-p = topper ke hisaab se had.
P: Local model ki kahani ajeeb ho rahi ho to ise aazmao.
- article | Min-p sampling (paper) | https://arxiv.org/abs/2407.01082

## Frequency Penalty | 2 | 10
K: Dost har baat mein "matlab" bolta hai. Jitni baar bole, utna jurmana.
M: Token jitni baar aa chuka, utni uski chance kam. Dohraav ghatata hai.
G: Bahut zyada kar dena. Phir model zaroori shabd bhi bolne se darta hai, aur code toot jaata hai.
Y: Jitni baar, utna jurmana.
P: Product description mein ek hi shabd baar-baar aaye to thoda sa badhao.

## Presence Penalty | 2 | 10
K: Ek baar koi topic uthaya to chhota tax. Kitni baar uthaya, usse farak nahi.
M: Token ek baar bhi aaya ho to utna hi jurmana. Model ko naye topic ki taraf dhakelta hai.
G: Frequency aur presence ko ek samajhna. Pehla ginta hai, doosra sirf "aaya ya nahi" dekhta hai.
Y: Frequency = kitni baar. Presence = aaya ya nahi.
P: Naye idea nikalne ke kaam mein halka sa kaam aata hai.

## Stopping Criteria | 2 | 10
K: "Jab ghanti baje, likhna band."
M: Model kab ruke: apna **end token** aaye, tumhara diya **stop sequence** aaye, ya max token khatam ho. Jawab ke saath **stop reason** aata hai.
G: Stop reason na dekhna. `length` se ruka jawab adhoora hai, use poora mat samjho.
Y: Jawab ke saath rukne ka kaaran bhi padho.
P: Agent loop mein stop reason hi batata hai: "tool chalao" ya "kaam khatam".

## Max Length | 1 | 10
K: Copy mein 1 panna diya hai. Baat adhoori ho to bhi panna khatam.
M: Zyada se zyada kitne output token. Yeh **had** hai, target nahi. Chhota jawab chahiye to prompt mein bolo.
G: JSON ke kaam mein had chhoti rakhna. Aadha JSON milega jo khulega hi nahi.
Y: Had kharche ki, lambai prompt mein.
P: Har request par had lagao, taaki ek gadbad se bada bill na bane.

> Model Families and Licences

## Open Weight Models | 1 | 11, 68
K: Recipe ghar le aaye. Ab apni kitchen mein banao, namak apne hisaab se.
M: Weights download karke apne computer/server par chalao. Data ghar mein rehta hai, fine-tune kar sakte ho. "Open weight" hamesha "open source" nahi: training data aur code aksar nahi milte.
G: Licence na padhna. Kuch mein dhandhe ke liye shart hoti hai.
Y: Azaadi zyada, zimmedari bhi zyada (GPU, security, update).
P: Bank ya hospital jahan data bahar nahi ja sakta.

## Closed Weight Models | 1 | 11
K: Hotel ka khana: garam, taiyaar, par recipe nahi milegi.
M: Sirf API se milta hai. Server company sambhalti hai. Shuru karna aasaan, par rate, niyam aur version unke haath mein.
G: Poora app ek hi company ke dhaanche mein likhna. Beech mein apna **adapter** rakho.
Y: Jaldi shuru, par darwaza badalne ka raasta khula rakho.
P: Zyada tar projects yahin se shuru hote hain, phir bada kharcha ho to open weight dekhte hain.

# LLM andar se
> Text se number

## BPE aur dusre tokenizers | 3 | 56
K: SMS mein log "aap" "ka" baar-baar likhte the, to ek chhota nishaan bana liya. BPE bhi baar-baar saath aane wale akshar jodta hai.
M: **BPE** = sabse zyada saath aane wali jodi ko ek token banao, dohrao. **WordPiece** (BERT) aur **Unigram** alag tareeke hain, **SentencePiece** ek library. **Special tokens** = shuru, ant, role ke nishaan.
G: Ek model ka tokenizer doosre par lagana. Model ko ulte-pulte number milenge.
Y: Model aur tokenizer ki jodi kabhi mat todo.
P: Apni bhasha mein kharcha zyada aa raha ho to pehle tokenizer dekho.
- opensource | minbpe (Andrej Karpathy) | https://github.com/karpathy/minbpe

## Embedding Layer | 3 | 57
K: Har bachche ka roll number hai, par roll number se uski pasand pata nahi chalti. Embedding uska poora parichay hai.
M: Token number se ek lambi number list (vector) uthana. Yeh ek badi table hai jo training mein seekhi jaati hai. Milte-julte tokens paas aa jaate hain.
G: Model ke andar ki embedding layer aur search wale **embedding model** ko ek samajhna. Kaam alag hain.
Y: Number se matlab wala vector.
P: Naye special token jodo to is table ko bhi badhana padta hai.

## Positional Encoding aur RoPE | 3 | 57
K: "Kutte ne Aman ko kaata" aur "Aman ne kutte ko kaata": shabd wahi, kram alag, khabar alag!
M: Attention ko khud se kram pata nahi hota, isliye jagah ki jaankari jodi jaati hai. Purana tareeka: sin/cos ya seekhi hui position. **RoPE** = vector ko position ke hisaab se ghumana; aaj ke bahut se LLM yahi use karte hain.
G: Model ko uski seekhi lambai se bahut aage kheenchna. Jawab bigad sakte hain.
Y: Shabd + kram = matlab.
P: "Long context" wale models mein isi hisse par bahut kaam hota hai.
- article | RoFormer: RoPE (paper) | https://arxiv.org/abs/2104.09864

> Attention aur block

## Self-Attention (Q, K, V) | 3 | 58
K: Library mein tumhara sawaal (Query), kitaab ki parchi (Key), kitaab ke andar ki baat (Value). Parchi mile to baat uthao.
M: Har token Query, Key, Value banata hai. Query aur Key ka milaan = score, softmax se percent, phir Values ka mila-jula jawab. Score ko `sqrt(d)` se bhaag dete hain taaki number na phate.
```python
import numpy as np
def attention(Q, K, V):
    s = Q @ K.T / np.sqrt(K.shape[-1])
    w = np.exp(s - s.max(-1, keepdims=True))
    return (w / w.sum(-1, keepdims=True)) @ V
x = np.eye(3)
print(attention(x, x, x).round(2))
```
G: Attention ke percent ko "model ki soch ka saboot" maan lena. Yeh poori wajah nahi batata.
Y: Q poochta hai, K milata hai, V deta hai.
P: Context doguna karo to attention ka kaam lagbhag chaar guna. Isliye lamba prompt dheema aur mehnga.
- article | The Illustrated Transformer | https://jalammar.github.io/illustrated-transformer/

## Multi-Head Attention | 3 | 58
K: Ek match, kai camera: ek ball par, ek batsman par, ek crowd par.
M: Kai attention saath-saath, har **head** alag rishta dekhta hai, phir sab jod dete hain. **GQA/MQA** mein kai heads Key/Value baant lete hain, memory bachti hai.
G: Sochna ki hum tay karte hain kaunsa head kya dekhe. Woh khud seekhta hai.
Y: Kai nazar, ek faisla.
P: Model card mein "GQA" dikhe to samjho: memory bachane ka tareeka.

## Causal Mask | 3 | 58
K: Imtihaan mein agla panna dhak diya, taaki jawab dekh na sako.
M: Likhne wale model mein har token sirf apne se pehle wale tokens dekh sakta hai. Aage ke scores ko minus infinity kar dete hain.
G: Apna model likhte waqt mask bhoolna. Training mein loss bahut kam, par likhne mein bakwaas.
Y: Aage dekhna mana hai.
P: Training phir bhi tez rehti hai: poore vaakya ke saare sawaal ek saath hal hote hain.

## Transformer Block | 3 | 59
K: Factory ka ek station: pehle sabki baat suno (attention), phir akele socho (feed-forward), aur asli maal ki copy saath rakho (residual).
M: Ek block = attention + **feed-forward network** + **normalization** + **residual connection**. LLM = yahi block kai baar, aur ant mein har token ka score (**LM head**).
G: Residual ko chhota mote samajhna. Iske bina gehra network seekh nahi paata.
Y: Suno, socho, purana saath rakho, dohrao.
P: Config file mein `num_layers`, `num_heads`, `hidden_size` isi block ke number hain.
- article | Attention Is All You Need (paper) | https://arxiv.org/abs/1706.03762

## Encoder, Decoder | 2 | 59
K: Ek dost poori kahani sun kar samajhta hai (encoder). Doosra ek-ek shabd kahani sunata hai (decoder).
M: **Encoder-only** (BERT): samajhna, dhoondna, baantna. **Decoder-only** (GPT jaise): likhna. **Encoder-decoder** (T5): ek text se doosra text, jaise anuvaad.
G: Classification ke liye hamesha bada decoder lena. Chhota encoder aksar sasta aur tez hai.
Y: Samajhna = encoder, likhna = decoder.
P: Embedding aur reranker models aksar encoder hote hain, chat models decoder.
- article | BERT (paper) | https://arxiv.org/abs/1810.04805

## Mini GPT khud banao | 3 | 60
K: Asli hawai jahaz se pehle kaagaz ka jahaz. Udne ka tareeka wahi samajh aata hai.
M: Chhota character-level GPT: embedding, do-chaar block, training loop, sampling. Kuch second mein sikh kar toota-phoota text likhta hai.
G: Iske jawab ki tulna ChatGPT se karna. Yahan maqsad andar ka raasta dekhna hai.
Y: Ek baar khud banao, phir LLM jaadu nahi lagega.
P: Interview mein "transformer samjhao" ka sabse achha jawab: "maine banaya hai".
- opensource | nanoGPT (Andrej Karpathy) | https://github.com/karpathy/nanoGPT

> Badi training

## Pre-training | 2 | 61
K: Bachcha school se pehle hazaron baatein sun kar bhasha seekh leta hai. Kisi ne grammar nahi padhayi.
M: Bahut bade text par agla token batane ki practice. Labels nahi chahiye, text khud jawab hai (**self-supervised**). Nikalta hai **base model**. Phir **instruct/chat** banane ki alag training hoti hai.
G: Base model se chat ki umeed. Woh sawaal ka jawab dene ki jagah aur sawaal likh sakta hai.
Y: Pre-training = duniya padhna. Post-training = baat karna seekhna.
P: Tum lagbhag kabhi pre-training nahi karoge. Sahi taiyaar model chunoge.

## Scaling Laws | 3 | 61
K: Khet bada, beej zyada, paani zyada: teeno saath badhao to fasal badhti hai. Sirf ek badhane se nahi.
M: Model ka size, data aur compute badhane par loss ek tay tareeke se ghatta dekha gaya hai. Data aur size ka santulan zaroori hai. "Achanak nayi kshamta" (**emergent**) par abhi behas hai.
G: "Bada hamesha behtar" maanna. Achha data aur achhi post-training se chhote model bhi aage nikalte hain.
Y: Size, data, compute: teeno ka mel.
P: Tumhare kaam par chhota aur bada model, dono naapo. Aksar chhota kaafi hota hai.
- article | Training Compute-Optimal LLMs (paper) | https://arxiv.org/abs/2203.15556

## Base vs Instruct Model | 1 | 61
K: Ek bachche ne bahut padha hai par sawaal ka jawab dena nahi seekha. Doosre ne woh bhi seekha.
M: **Base** = sirf aage likhta hai. **Instruct/Chat** = hukum maanna seekha hua. Naam mein aksar `-Instruct` ya `-it` dikhta hai.
G: Galat **chat template** lagana. Model wahi, par jawab kharab.
Y: Kaam karwana ho to instruct model lo.
P: Fine-tuning shuru karne se pehle tay karo: base par ya instruct par.

## Knowledge Cutoff | 1 | 61
K: Dada ji ka akhbaar pichhle saal ka hai. Kal ka match score usme nahi milega.
M: Training data ek tareekh par ruk jaata hai. Uske baad ki baat model ko pata nahi, jab tak tum context ya tool se na do.
G: Model se poochna "aaj ki tareekh kya hai". Tareekh khud prompt mein do.
Y: Nayi baat = search ya RAG.
P: Library ke naye version par code likhwana ho to docs saath do.

> Naye dhaanche

## Mixture of Experts (MoE) | 3 | 62
K: Hospital mein har mareez sab doctors ke paas nahi jaata. Reception sahi 2 doctor ke paas bhejta hai.
M: Model ke andar kai **experts** (feed-forward hisse) aur ek **router**. Har token par kuch hi experts chalte hain. Kul parameters zyada, par ek baar mein kaam kam.
G: Sirf active parameters dekh kar memory ka andaza lagana. Aam taur par saare experts memory mein chahiye.
Y: Sab maujood, thode kaam par.
P: Model card par "total" aur "active" parameters alag likhe honge. Dono padho.
- article | Mixture of Experts Explained (Hugging Face) | https://huggingface.co/blog/moe

## Small Language Models | 2 | 62
K: Paas ki dukaan ke liye truck nahi, cycle kaafi hai.
M: Kam parameters wale model jo laptop ya phone par chal sakte hain. Tay chhote kaam (baantna, nikalna, chhota jawab) mein achhe, sasta, private.
G: Unse lambi planning ya bahut saare facts ki umeed.
Y: Sabse chhota model jo tumhare test pass kare, wahi sahi model.
P: Router: aasaan sawaal chhote model ko, mushkil bade ko.

## State Space aur Diffusion LLMs | 3 | 62
K: Har shabd par poori kitaab palatne ki jagah, ek chhoti diary saath rakho aur use badalte raho.
M: **State-space models** (jaise Mamba) ek chalti hui yaad rakhte hain, lambe text par kharcha dheere badhta hai. **Hybrid** models inhe attention se milate hain. **Diffusion LLM** poora jawab dhundhla likh kar kai baar saaf karte hain.
G: Naya dhaancha dekh kar turant badalna. Tools aur serving ka support pehle dekho.
Y: Transformer raja hai, par akela nahi.
P: Abhi jaan lo. Project mein tabhi lo jab tumhara eval behtar aaye.
- article | Mamba (paper) | https://arxiv.org/abs/2312.00752

# Zaroori basics
> Roz ke faisle

## Streamed & Unstreamed Responses | 1 | 12
K: Nal se paani tapak kar bhi aata hai aur poori balti bhar kar bhi. Pyaasa bachcha tapakta paani turant peena chahta hai.
M: **Streaming** = token bante hi bhejo. **Unstreamed** = poora jawab ek saath. Kul samay lagbhag wahi, par pehla shabd jaldi dikhta hai. Web par aksar **SSE** se bhejte hain.
G: Aadhe JSON ko turant kholna. Structured jawab poora hone do, phir jaancho.
Y: Insaan dekh raha hai to stream karo. Program padh raha hai to poora lo.
P: Chat screen par "Stop" button bhi do, taaki faaltu token na bane.

## Reasoning vs Standard Models | 1 | 13, 75
K: Ek bachcha turant bolta hai. Doosra pehle kachche page par hisaab karta hai.
M: **Reasoning model** jawab se pehle andar steps sochta hai. Ganit, planning, debugging mein behtar, par zyada token aur samay. Kai APIs mein sochne ki had (**effort/budget**) milti hai.
G: Har chhote kaam par reasoning model. "Namaste" ka jawab dene ke liye 10 second sochna faaltu hai.
Y: Mushkil = socho. Aasaan = seedha bolo.
P: Router lagao: sawaal dekh kar model ya effort chuno.

## Fine-tuning vs Prompt Engineering | 1 | 13, 70
K: Naye cook ko har baar parchi par samjhao (prompt), ya mahine bhar training do (fine-tuning).
M: Pehle **prompt**. Naye facts chahiye to **RAG**. Khaas andaaz ya format hazaron baar pakka chahiye aur achhe examples hain to **fine-tuning**.
G: Facts yaad karane ke liye fine-tune karna. Rate badla to phir training?
Y: Prompt, phir RAG, phir fine-tuning.
P: Is faisle ko eval ke number se karo, andaze se nahi.

## Embeddings and Vector Search | 1 | 14, 78
K: Library mein cricket ki kitaabein paas-paas rakhi hain, chahe naam alag ho. Embedding har text ko aisa hi pata deta hai.
M: Text se number ki list (vector). Milta-julta matlab = paas ke vector. Doori ka naap aksar **cosine similarity**.
```python
import numpy as np
def paas(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
chai, coffee, truck = map(np.array, ([.9, .1], [.8, .2], [.1, .9]))
print(round(paas(chai, coffee), 2), round(paas(chai, truck), 2))
```
G: Do alag embedding model ke vectors ki tulna karna. Dono ke naksha alag hain.
Y: Matlab paas, to vector paas.
P: Search, milte-julte ticket dhoondna, dohraav pakadna, RAG.

## Understand the Basics of RAG | 1 | 15
K: Open-book imtihaan. Yaad se likhne ki jagah pehle sahi panna kholo, phir jawab likho.
M: **Retrieval Augmented Generation**: documents ke tukde karo, vector banao, sawaal ke paas wale tukde dhoondo, unhe prompt mein daal kar jawab likhwao, source bhi do.
G: Galat jawab par turant model badalna. Pehle dekho ki sahi tukda mila bhi tha ya nahi.
Y: Dhoondo, padhao, jawab lo, source dikhao.
P: Company ke niyam, product manual, school ke notes par sawaal-jawab.

## Pricing of Common Models | 1 | 8, 95
K: Sabzi mandi mein rate roz badalta hai. Kal ki parchi le kar mat jao.
M: Har company ke chhote, beech ke aur bade model hote hain, rate mein bahut farak. Hamesha official pricing page dekho: input, output, cache, batch.
G: Blog ki purani table se budget banana.
Y: Rate page se, token apne test se.
P: Code mein rate ek jagah config mein rakho, tareekh ke saath.

## Prompt Caching | 2 | 69
K: Teacher roz wahi 10 niyam padhti hai. Ek baar board par likh diye to dobara padhne ki zaroorat nahi.
M: Prompt ka **shuru ka same hissa** server yaad rakhta hai; agli baar sasta aur tez. Isliye na badalne wali cheez (system prompt, tools, documents) pehle, badalne wali (sawaal, tareekh) ant mein.
G: System prompt ke shuru mein time ya user ka naam likhna. Har baar cache toot jaata hai.
Y: Pakka saamaan upar, naya neeche.
P: Agent loop mein har chakkar wahi lamba shuru bhejta hai, isliye bachat badi hoti hai.
- official | Prompt caching (Claude docs) | https://platform.claude.com/docs/en/build-with-claude/prompt-caching

# Inference: model se jawab
> Jawab kaise banta hai

## Inference kya hai | 1 | 63
K: Padhai saal bhar chali (training). Ab imtihaan mein jawab likhna hai (inference).
M: Seekhe hue model se jawab nikalna. Weights nahi badalte. Training kabhi-kabhi hoti hai, inference har request par, isliye lambe samay mein kharcha yahin hota hai.
G: Sochna ki chat karne se model turant seekh raha hai. Baat context mein hai, weights mein nahi.
Y: Training = seekhna. Inference = istemaal.
P: Tumhare app ki speed aur bill, dono inference ki kahani hain.

## Logits aur Softmax | 2 | 63
K: Har khiladi ko pehle number milte hain (kuch bhi ho sakte hain), phir unhe percent mein badla jaata hai.
M: Model har step par vocabulary ke **har token ka ek score** deta hai: logit. Softmax use chance mein badalta hai. **Logprobs** = chance ka log, kuch APIs dete hain.
G: Zyada chance ko "sach hone ki chance" samajhna. Yeh sirf agle token ki chance hai.
Y: Score, softmax, chance, chunaav.
P: Classification mein logprob se pata chalta hai model kitna pakka tha.

## Greedy aur Beam Search | 2 | 63
K: Greedy: har mod par sabse chaudi sadak lo. Beam: teen raaste saath chal kar dekho, ant mein sabse achha rakho.
M: **Greedy** = har baar sabse upar wala token. **Beam search** = kai adhoore vaakya saath rakhna. Anuvaad mein kaam ka, khuli chat mein aksar feeka.
G: Greedy ko "sabse sahi jawab" samajhna. Har kadam ka sabse achha, poore raaste ka sabse achha nahi hota.
Y: Greedy ek raasta, beam kai raaste, sampling thodi kismat.
P: Data nikalne ke kaam mein greedy jaisa kam temperature lo.

## Seed aur ek jaisa jawab | 2 | 63
K: Patte ek hi tareeke se phente to baazi bhi wahi aayegi. Seed phentne ka tareeka tay karta hai.
M: **Seed** se random chunaav dohraya ja sakta hai. Par server ka hardware, batching ya model version badle to jawab phir bhi badal sakta hai.
G: Test mein LLM ke text ki akshar-dar-akshar tulna. Matlab ya dhaancha jaancho.
Y: Seed madad karta hai, guarantee nahi.
P: Bug report mein model ka version, prompt, settings aur seed, chaaron likho.

> Tezi

## Prefill aur Decode | 3 | 65
K: Pehle poora sawaal padhna (prefill), phir ek-ek shabd likhna (decode).
M: **Prefill** poora prompt ek saath padhta hai: hisaab ka kaam. **Decode** ek-ek token likhta hai: memory laane-le jaane ka kaam. Lamba prompt pehla token dheema karta hai, lamba jawab poora samay badhata hai.
G: "Model dheema hai" bol kar ruk jaana. Pehle naapo: prefill dheema hai ya decode?
Y: Padhna ek saath, likhna ek-ek karke.
P: Lamba system prompt = zyada TTFT. Prompt caching yahin bachata hai.

## KV Cache | 3 | 65
K: Har naye shabd par poori kahani dobara padhne ki jagah, tum notes rakhte ho.
M: Purane tokens ke Key aur Value dobara nahi nikalte, sambhal kar rakhte hain. Tezi bahut, par memory lagti hai: layers x heads x lambai ke hisaab se badhti hai.
G: Sirf weights ki memory ginna. Lambi chat aur bahut users par KV cache bhi bada ho jaata hai.
Y: Memory do, tezi lo.
P: "Out of memory" sirf lambi chat par aa raha hai? Yahi wajah ho sakti hai.
- article | KV caching explained (Hugging Face) | https://huggingface.co/blog/not-lain/kv-caching

## TTFT, TPOT, Throughput | 2 | 65
K: Hotel mein: pehli roti kab aayi (TTFT), har agli roti kitni der mein (TPOT), aur kitchen ghante mein kitni roti banati hai (throughput).
M: **TTFT** = pehla token aane ka samay. **TPOT/ITL** = do token ke beech ka samay. **Latency** = ek user ka intezaar. **Throughput** = kul kaam.
G: Sirf average dekhna. **p95** dekho: 100 mein se 5 log kitna ruke.
Y: Ek user ke liye latency, server ke liye throughput.
P: Chat ka target TTFT par rakho, raat wale kaam ka throughput par.

## Batching | 3 | 66
K: Bus ek sawari ke liye nahi chalti. Aur achhi bus mein log beech mein utarte-chadhte rehte hain.
M: Kai requests saath chalana. **Static batching** mein sab ek saath khatam hone ka intezaar. **Continuous batching** mein jo khatam ho woh utre, naya turant chadhe. **Paged attention** KV cache ko chhote panno mein rakhta hai.
G: Apna GPU server ek-ek request par chalana. GPU khaali baitha rehta hai, paisa jaata hai.
Y: Bus bhar kar chalao, par rasta mat roko.
P: vLLM jaise server yeh khud karte hain. Isliye apna loop mat likho.
- article | PagedAttention / vLLM (paper) | https://arxiv.org/abs/2309.06180

## Speculative Decoding | 3 | 66
K: Chhota bhai jaldi se 4 shabd likh deta hai, bada bhai ek nazar mein "sahi, sahi, galat" kar deta hai.
M: Chhota **draft model** kuch tokens ka andaza lagata hai, bada model ek saath jaanchta hai. Sahi wale rakho, pehle galat se aage dobara. Sahi tareeke se karo to jawab bade model jaisa hi rehta hai.
G: Har jagah fayda maanna. Andaze zyada galat hon to ulta kharcha badhta hai.
Y: Chhota likhe, bada jaanche.
P: Code jaise andaza lagane layak text mein aksar achha fayda.
- article | Speculative decoding (paper) | https://arxiv.org/abs/2211.17192

> Memory aur hardware

## Quantization | 2 | 67
K: 7.8364921 rupaye ki jagah "lagbhag 7.8" likho. Jagah bachi, matlab lagbhag wahi.
M: Weights ko kam bits mein rakhna: 16-bit se 8 ya 4-bit. Model chhota aur aksar tez. Naam jo dikhenge: **GPTQ**, **AWQ**, **GGUF** (file ka dhaancha).
G: Bina jaanche sabse chhota version lena. 2-3 bit par quality saaf gir sakti hai.
Y: Kam bits = kam jagah, thoda nuksaan.
P: Laptop par model chalana ho to 4-bit se shuru karo, phir apne test par naapo.
- official | Quantization (Transformers docs) | https://huggingface.co/docs/transformers/main/en/quantization/overview

## GPU, VRAM aur andaza | 2 | 67
K: Bada almirah chhote kamre mein nahi aayega. Pehle naap lo.
M: Mota hisaab: **weights ki memory = parameters x bytes**. 7 billion x 2 byte (16-bit) = lagbhag 14 GB; 4-bit mein lagbhag 3.5 GB. Iske upar KV cache aur thodi aur jagah.
```python
def gb(billion, bits):
    return billion * bits / 8
for bits in (16, 8, 4):
    print(f"7B, {bits}-bit: {gb(7, bits):.1f} GB + KV cache")
```
G: Sirf weights jitna GPU lena. KV cache ke liye jagah nahi bachegi.
Y: Weights + KV cache + thodi khaali jagah.
P: Cloud par GPU kiraye se pehle yahi hisaab lagao.

## Ollama, llama.cpp, LM Studio | 1 | 68
K: Ghar ka chulha: chhota, apna, bina internet ke.
M: Apne laptop par open model chalane ke aasaan tareeke. Ollama ek local server bhi deta hai jise tumhara code HTTP se bula sakta hai.
```bash
ollama pull <model-ka-naam>
ollama run <model-ka-naam> "Namaste, ek kahani sunao"
```
G: Local server ko bina password internet par khol dena.
Y: Seekhne aur private kaam ke liye badhiya.
P: Offline demo, private notes, aur bina kharche prompt aazmana.
- official | Ollama docs | https://docs.ollama.com/
- opensource | llama.cpp | https://github.com/ggml-org/llama.cpp

## Transformers.js: browser mein model | 2 | 68
K: Khaana bahar se nahi mangaya, user ki apni rasoi mein bana.
M: Chhota model user ke browser mein chalta hai, ONNX Runtime par. Server ka kharcha nahi, data bahar nahi jata.
G: Bada model daalna. Pehla download hi user ko bhaga dega.
Y: Chhota kaam, chhota model, user ka computer.
P: Bhaav pehchanna, embedding, awaaz se text.
- official | Transformers.js | https://huggingface.co/docs/transformers.js/index

## vLLM, SGLang: production server | 3 | 68
K: Ghar ka chulha 4 logon ke liye. Shaadi ke liye badi kitchen chahiye.
M: Bahut saare users ke liye GPU server: continuous batching, prefix caching, kai GPU. Zyada tar **OpenAI jaisi API** dete hain, to client code kam badalta hai.
G: Bina hisaab ke self-host. GPU din bhar khaali rahe to API se mehnga padega.
Y: Ollama ghar ke liye, vLLM jaisa server bheed ke liye.
P: Faisla: data ka niyam, roz ke tokens, aur server sambhalne wali team.
- official | vLLM docs | https://docs.vllm.ai/

## Hugging Face Hub | 1 | 68
K: Bada mela jahan log apne banaye model aur data muft mein rakhte hain.
M: Models, datasets aur demos ka ghar. Har model ka **model card**: kaam, had, licence. Library: `transformers`.
G: Anjaan model ka code aankh band karke chalana (`trust_remote_code=True`).
Y: Card padho, licence padho, phir download.
P: Embedding, reranker, chhote classifier: sab yahan mil jaate hain.
- official | Hub docs | https://huggingface.co/docs/hub/index

## Batch API | 2 | 69
K: Tatkal ticket mehnga, aaram wala sasta.
M: Hazaron requests ek file mein do, jawab baad mein lo. Kai companies iske liye kam rate deti hain.
G: Chat ke liye batch use karna. User ghante bhar nahi rukega.
Y: Jaldi nahi hai? Batch.
P: 50,000 purane tickets ko tag karna, eval chalana.
- official | Batch processing (Claude docs) | https://platform.claude.com/docs/en/build-with-claude/batch-processing

# Prompt Engineering
> Shuruaat

## What is Prompt Engineering | 1 | 16
K: Chhote bhai ko "saaman lao" bologe to woh kuch bhi le aayega. "Do litre doodh, neela packet" bologe to sahi aayega.
M: Model ko kaam aise batana ki jawab baar-baar sahi aaye: role, kaam, jaankari, niyam, jawab ka dhaancha. Aur phir **test**.
G: Internet se "jaadui prompt" copy karna. Tumhara kaam tumhare example se hi theek hoga.
Y: Saaf bolo, example do, naapo, sudharo.
P: Har AI feature ka pehla version yahin banta hai.

## System, User, Assistant roles | 1 | 16
K: School mein principal ke niyam, bachche ke sawaal, teacher ke jawab. Teeno ki jagah alag.
M: **System** = pakke niyam. **User** = sawaal. **Assistant** = model ke purane jawab. **Tool** = tool ka nateeja.
G: User ka text system prompt mein chipkana. Koi bhi niyam badal dega (prompt injection).
Y: Niyam upar, bahar ka text alag dabbe mein.
P: Code mein roles kabhi jod-jod kar ek string mat banao.

> Writing Good Prompts

## Be specific in what you want | 1 | 17
K: "Kuch achha banao" aur "do log ke liye kam mirch wala pulao": doosre se hi sahi khana banega.
M: Kya, kiske liye, kitna, kaise, aur kya **nahi**. Dhundhle shabd ("achha", "thoda") hatao.
G: Sirf "mat karo" ki list. Batao ki uski jagah kya kare.
Y: Aisa likho ki naya insaan bhi samajh jaye.
P: Team ke kisi doosre ko prompt padhao. Woh atka to model bhi atkega.

## Provide additional context | 1 | 17
K: Doctor ko sirf "dard hai" bologe? Kahan, kab se, kya khaya, sab batana padta hai.
M: Model ko woh jaankari do jo use pata nahi: user kaun hai, kyun chahiye, zaroori document. "Kyun" batane se model aage ke case bhi sambhalta hai.
G: Sab kuch thoos dena. Bekaar jaankari bhi dhyan bhatkati hai.
Y: Zaroori sab, bekaar kuch nahi.
P: Lambe document upar rakho, sawaal neeche, aur unhe saaf tags mein band karo.

## Use relevant technical terms | 1 | 17
K: Mistri ko "woh gol cheez" mat bolo, "washer" bolo.
M: Sahi shabd se model sahi ilaake mein jaata hai: "debounce", "idempotent", "left join".
G: Aise shabd likhna jinka matlab tumhe khud nahi pata.
Y: Sahi naam = chhota aur saaf prompt.
P: Apne kaam ke khaas shabdon ki chhoti dictionary prompt mein do.

## Use Examples in your Prompt | 1 | 18
K: Rangoli samjhane se achha ek bana kar dikha do.
M: **Zero-shot** = bina example. **Few-shot** = 2-5 example. Alag-alag tarah ke do, mushkil wale bhi, aur dhaancha bilkul ek jaisa.
G: Saare example ek jaise dena. Model wahi nakal karega.
Y: Example sabse saaf bhasha hai.
P: Tickets ko tag karna: har tag ka ek example, ek "samajh nahi aaya" wala bhi.

## Iterate and Test your Prompts | 1 | 19
K: Pehli roti gol nahi banti. Dekho, sudharo, phir belo.
M: 20-50 asli sawaal aur sahi jawab rakho. Prompt badlo, sab par chalao, number dekho, **ek baar mein ek cheez** badlo.
G: Ek example theek dekh kar "ho gaya" bolna.
Y: Badla to naapo.
P: Prompt ko Git mein rakho. Har badlaav par eval apne aap chale.

## Specify Length, format etc | 1 | 18, 94
K: "Ek panne mein, bullet mein" bolna teacher ka haq hai.
M: Lambai, bhasha, dhaancha (table, JSON), kram batao. Program ke liye **structured output** use karo, sirf vinti nahi.
G: "Exactly 100 words" par bharosa. Model shabd theek se nahi ginta.
Y: Dhaancha dikhao, sirf batao mat.
P: JSON hamesha code se validate karo.

> Reasoning Techniques

## Chain of Thought (CoT) | 1 | 20
K: Ganit mein sirf jawab nahi, steps bhi likho. Galti beech mein hi pakdi jaati hai.
M: Model se kadam-kadam sochwana. Aam model mein mushkil sawaal par madad. Reasoning model yeh khud karta hai, wahan bas saaf goal do.
G: Likhe hue steps ko model ki asli soch ka pakka saboot maanna.
Y: Mushkil kaam = pehle steps, phir jawab.
P: Steps alag hisse mein lo, user ko sirf aakhri jawab dikhao.

## Tree-of-Thought | 2 | 20
K: Bhool-bhulaiya mein har mod par 3 raaste dekho, bekaar wale chhodo.
M: Kai raaste socho, har ek ko number do, achhe aage badhao, zaroorat ho to wapas aao.
G: Aasaan kaam par lagana. Kharcha kai guna.
Y: CoT ek raasta, ToT kai raaste.
P: Kam kaam aata hai. Pehle reasoning model aazmao.

## Self-Consistency | 2 | 20, 98
K: Paanch doston se alag-alag poocho. Jo jawab zyada log dein, woh lo.
M: Ek sawaal kai baar chalao, sabse aam jawab chuno. Alag-alag jawab aana = model pakka nahi.
G: Lambe text par vote karna. Yeh tay jawab (number, tag) par chalta hai.
Y: Kai baar poocho, zyada wala lo.
P: Zaroori faislon mein "agree nahi to insaan ko bhejo".
- article | Self-Consistency (paper) | https://arxiv.org/abs/2203.11171

## Prompt Chaining | 2 | 87
K: Pakode: pehle kaato, phir gholo, phir talo. Ek saath sab nahi.
M: Bade kaam ko chhote prompts mein todo, ek ka jawab doosre ko do, beech mein code se jaancho.
G: Beech ki galti ko aage jaane dena. Har kadam par gate lagao.
Y: Ek prompt, ek kaam.
P: Contract padho, zaroori shartein nikalo, jaancho, phir saar likho.

# Fine-tuning
> Faisla

## Kab fine-tune karein | 2 | 70
K: Har dard par operation nahi karte. Pehle aaraam, phir dawai, phir operation.
M: Pehle prompt, example, RAG. Fine-tune tab jab: tay andaaz ya format chahiye, bahut achhe examples hain, ya chhote model se bade model jaisa kaam sasta karwana hai.
G: "Hamara data hai to fine-tune karein". Data hona wajah nahi hai, naapa hua kaaran wajah hai.
Y: Sabse aakhri dawai.
P: Shuru se pehle eval bana lo. Warna pata hi nahi chalega ki sudhra ya bigda.

## Transfer Learning | 2 | 70
K: Cycle aati hai to scooty jaldi aa jaati hai.
M: Ek kaam mein sikha model doosre kaam par thodi training se lagana. Fine-tuning isi ka roop hai. **Catastrophic forgetting** = naya seekhte hue purana bhoolna.
G: Sirf naye kaam par test karna. Purane kaam bhi jaancho.
Y: Zero se nahi, seekhe hue se shuru karo.
P: Photo classifier ho ya LLM, lagbhag sab yahin se shuru hota hai.

## Fine-tuning Dataset | 2 | 71
K: Kachre ka khaad daaloge to phasal bhi waisi.
M: Sau achhe example hazaar kharab se behtar. Sahi **chat template**, saaf jawab, dohraav hatao, train/validation alag, private data nikaalo.
```json
{"messages": [
  {"role": "user", "content": "Order kab aayega?"},
  {"role": "assistant", "content": "Namaste! Order number batayein."}
]}
```
G: Test ke sawaal training mein aa jaana (**leakage**).
Y: Data hi asli fine-tuning hai.
P: 50 example khud haath se padho. Galtiyan wahin dikh jaayengi.

## Synthetic Data | 2 | 71
K: Asli mareez kam hain to doctor students putle par practice karte hain.
M: Bade model se example banwana, phir **chhaant kar** rakhna. Company ke niyam dekho: kai providers apne model ke jawab se muqabla karne wala model banane se rokte hain.
G: Bina padhe sab daal dena. Ek hi galti hazaar baar sikh jaayegi.
Y: Banao, chhaanto, mila kar use karo.
P: Kam milne wale case (gussa customer, ajeeb sawaal) badhane mein kaam ka.

> Tareeke

## SFT (Supervised Fine-tuning) | 2 | 72
K: Teacher sahi jawab likh kar deti hai, bachcha waisa likhna seekhta hai.
M: Sawaal-jawab ki jodi par training. Loss aam taur par sirf **jawab ke tokens** par lagta hai (sawaal ke hisse ko mask karte hain).
G: Mask na lagana. Model user ki tarah sawaal likhna bhi seekhne lagta hai.
Y: Sahi jawab dikhao, nakal karwao.
P: Zyada tar company fine-tuning yahi hoti hai.
- official | TRL: SFT Trainer | https://huggingface.co/docs/trl/sft_trainer

## LoRA | 2 | 73
K: Poori kitaab dobara chhaapne ki jagah upar chhoti sticky notes laga do.
M: Asli weights jam (freeze), saath mein do **chhoti matrix** seekhti hain. Adapter ki file chhoti hoti hai. **Rank** = notes kitne mote. **PEFT** = aise saare tareekon ka naam.
```python
from peft import LoraConfig
niyam = LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05,
                   target_modules=["q_proj", "v_proj"],
                   task_type="CAUSAL_LM")
```
G: Bada rank = behtar maanna. Chhote data par ratta lag jaayega.
Y: Bada model jama hua, chhota hissa seekhta hai.
P: Ek base model, har client ka alag chhota adapter.
- article | LoRA (paper) | https://arxiv.org/abs/2106.09685
- official | PEFT docs | https://huggingface.co/docs/peft/index

## QLoRA | 3 | 73
K: Moti kitaab ka chhota pocket edition, upar wahi sticky notes.
M: Base model 4-bit mein, upar LoRA training. Kam GPU memory mein bade model ko sikha sakte ho.
G: Sochna ki quality hamesha same rahegi. Apne eval se dekho.
Y: Quantization + LoRA.
P: Ek hi GPU hai? Yahin se shuru karo.
- article | QLoRA (paper) | https://arxiv.org/abs/2305.14314

## RLHF aur Reward Model | 3 | 74
K: Do drawing dikhao, dadi batati hain kaunsi achhi. Dheere-dheere tum unki pasand samajh jaate ho.
M: Insaan do jawab mein se achha chunte hain. Usse **reward model** banta hai. Phir model ko (jaise **PPO** se) zyada inaam wale jawab sikhate hain. **RLAIF** mein pasand ka kaam AI karta hai.
G: Sirf inaam badhana. Model chaalaki seekhta hai (**reward hacking**) ya haan mein haan milata hai (**sycophancy**).
Y: Pasand se seekhna.
P: Bade chat models isi tarah ki training se madadgar bante hain.
- article | Illustrating RLHF (Hugging Face) | https://huggingface.co/blog/rlhf

## DPO | 3 | 74
K: Alag se judge rakhne ki jagah seedha bata do: "yeh wala haan, yeh wala na".
M: **Direct Preference Optimization**: achhe-bure jawab ki jodi se seedha training, alag reward model nahi chahiye. RLHF se aasaan.
G: Achhe aur bure jawab mein sirf lambai ka farak. Model bas lamba likhna seekhega.
Y: Jodi do, seedha seekho.
P: SFT ke baad andaaz sudharne ke liye.
- article | DPO (paper) | https://arxiv.org/abs/2305.18290

## RL aur Reasoning (GRPO) | 3 | 75
K: Paheli ka jawab sahi hua to toffee. Kaise socha, khud dhoondo.
M: Jahan jawab **code se jaancha** ja sake (ganit, test pass), wahan sahi hone par inaam. **GRPO** ek tareeka jisme kai jawab bana kar aapas mein tulna hoti hai.
G: Kamzor jaanch. Model test ko dhokha dena seekh leta hai.
Y: Jaanch sakte ho to inaam de sakte ho.
P: Pehle grader banao. Grader hi asli kaam hai.
- official | TRL: GRPO Trainer | https://huggingface.co/docs/trl/grpo_trainer

## Distillation | 3 | 75
K: Bade pandit ki class sun kar chhota bachcha bhi achha bolne lagta hai.
M: Bada **teacher** model jawab ya chance deta hai, chhota **student** seekhta hai. Nateeja: sasta, tez model.
G: Teacher ki galtiyan bhi saath aati hain. Aur provider ke niyam padhna na bhoolo.
Y: Bade ki samajh, chhote ka kharcha.
P: Ek hi kaam lakhon baar ho raha ho tab.
- article | Distilling the Knowledge in a Neural Network (paper) | https://arxiv.org/abs/1503.02531

## Pruning aur Model Merging | 3 | 75
K: Pruning: ped ki sookhi daali kaatna. Merging: do recipe mila kar ek banana.
M: **Pruning** = kam zaroori weights hatana. **Merging** = ek hi base se bane do models ke weights milana, bina nayi training.
G: Alag base ke models milana. Kachra banega.
Y: Kaato ya milao, phir dobara jaancho.
P: Khaas zaroorat mein. Pehle quantization aazmao.

## Fine-tuned Model ki Jaanch | 2 | 76
K: Coaching ke baad naya mock test, purane sawaal nahi.
M: Pehle aur baad ka number, ek hi test par. Purane kaam bhi jaancho (**regression**). Version, data aur settings likh kar rakho.
G: Sirf training loss dekh kar live karna.
Y: Pehle/baad ka number nahi, to live nahi.
P: Naya model pehle 5% users ko do, purana taiyaar rakho.

# RAG Pro
> Taiyaari

## Documents padhna (Parsing) | 2 | 77
K: Geeli, mudi hui kitaab se pehle panne seedhe karo, tab padho.
M: PDF, Word, web page se saaf text nikalna: heading, table, page number bacha kar. Scan wali PDF mein OCR ya vision model chahiye.
G: Table ko tedha-medha text bana dena. "Rate" aur "naam" alag ho jaate hain.
Y: Kachra andar, kachra bahar.
P: Shuru mein 20 documents ka nikla hua text khud padho. Aadhi RAG ki dikkat yahin milti hai.

## Chunking | 2 | 77
K: Poora tarbooz muh mein nahi aata, aur bahut chhote tukde mein swaad nahi aata.
M: Text ke tukde: **fixed** size, **recursive** (heading, para, vaakya), **semantic** (matlab badle to todo), **parent-child** (chhota dhoondo, bada padhao). **Overlap** se kinare ki baat nahi kat-ti.
G: Sabke liye ek size ratna. Apne sawaalon par naapo.
Y: Ek tukda = ek poori baat.
P: Har chunk ke saath source, page, tareekh, aur kaun dekh sakta hai, yeh **metadata** rakho.
- official | Text splitters (LangChain docs) | https://docs.langchain.com/oss/python/integrations/splitters

## Vector Database | 2 | 78
K: Aisi library jo kehti hai: "is kitaab jaisi 5 kitaabein yeh rahi".
M: Vectors rakhna, paas wale jaldi dhoondna, metadata par filter. Options: **pgvector** (Postgres ke andar), Qdrant, Milvus, Weaviate, Pinecone, Chroma; library: **FAISS**.
G: 5,000 chunks ke liye naya bada database lagana. Numpy ya pgvector kaafi hai.
Y: Pehle jo database hai, usi mein dekho.
P: Postgres pehle se hai to pgvector se shuru karo.
- opensource | pgvector | https://github.com/pgvector/pgvector

## HNSW, IVF aur ANN | 3 | 78
K: Naye shehar mein har ghar nahi dekhte. Pehle highway, phir mohalla, phir gali.
M: **ANN** = lagbhag sabse paas, par bahut tez. **HNSW** = kai manzil ka rasta-jaal. **IVF** = pehle sahi mohalla, phir andar dhoondo. **PQ** = vector ko chhota karna. Naap: **recall** (asli paas walon mein se kitne mile).
G: Filter ke saath recall na jaanchna. Kabhi-kabhi nateeje bahut kam aate hain.
Y: Thodi sateekta do, bahut tezi lo.
P: `ef_search` badhao: recall upar, speed neeche. Apna santulan naapo.
- article | HNSW (paper) | https://arxiv.org/abs/1603.09320

> Dhoondna behtar karo

## BM25 aur Hybrid Search | 2 | 79
K: Ek dost matlab samajhta hai, doosra sahi shabd yaad rakhta hai. Dono se poocho.
M: **BM25** = shabd ka milaan (order number, naam, code mein pakka). **Dense** = matlab ka milaan. **Hybrid** = dono, phir **RRF** se rank milao.
```python
def rrf(*lists, k=60):
    score = {}
    for l in lists:
        for rank, doc in enumerate(l, 1):
            score[doc] = score.get(doc, 0) + 1 / (k + rank)
    return sorted(score, key=score.get, reverse=True)
print(rrf(["a", "b", "c"], ["b", "d", "a"]))
```
G: Sirf vector search. "Error E-4021" jaisi cheez usme aksar chhoot jaati hai.
Y: Shabd + matlab.
P: Zyada tar asli RAG mein pehla bada sudhaar yahin se aata hai.

## Reranking | 2 | 79
K: Pehle 50 bachche race mein, phir final mein 5 ko dhyan se dekho.
M: Pehli search jaldi 50 laati hai. **Reranker (cross-encoder)** sawaal aur chunk ko saath padh kar behtar score deta hai, top 5 rakho. **ColBERT** beech ka raasta (late interaction).
G: Reranker se jo pehli search mein aaya hi nahi, woh bhi nahi aayega.
Y: Pehle jaal bada, phir chhaanto.
P: Thodi der badhti hai. TTFT ke budget mein rakho.
- official | Cross-Encoders (Sentence Transformers) | https://sbert.net/examples/cross_encoder/applications/README.html

## Query Rewriting, HyDE, Multi-query | 2 | 80
K: "Woh wala do na" ka matlab dukaandaar poochh kar samajhta hai.
M: **Rewriting** = "uska rate?" ko "iPhone cover ka rate?" banana. **Multi-query** = ek sawaal ke kai roop. **HyDE** = nakli jawab likh kar usse dhoondna. **Decomposition** = bade sawaal ke chhote tukde.
G: Har sawaal par sab lagana. Time aur kharcha badhega.
Y: Kharab sawaal = kharab search.
P: Chat wale RAG mein rewriting lagbhag zaroori hai, kyunki users "woh", "iska" bolte hain.
- article | HyDE (paper) | https://arxiv.org/abs/2212.10496

## Contextual Retrieval | 3 | 80
K: Kaagaz ke tukde par likha "3% badha". Kiska? Kab? Upar chhoti parchi laga do.
M: Har chunk ke aage ek-do line ka parichay (kaunsa document, kis baare mein), phir index karo. Vector aur BM25 dono sudharte hain.
G: Parichay mein galat baat jud jaaye to search bhi galat. Namoona jaancho.
Y: Tukde ko uska ghar yaad dilao.
P: Lambe reports aur contracts mein kaam ka.
- article | Contextual Retrieval (Anthropic) | https://www.anthropic.com/engineering/contextual-retrieval

> Aage ke RAG

## GraphRAG | 3 | 81
K: Riya ka bhai Aman, Aman ka coach Verma sir. "Riya ke bhai ka coach kaun?" Rishton ka naksha chahiye.
M: Documents se **entities** aur rishte nikal kar knowledge graph banana, phir kai kadam ke ya "poore data ka saar" wale sawaal hal karna.
G: Seedhe sawaalon ke liye graph banana. Banana aur taaza rakhna mehnga hai.
Y: Rishte ke sawaal = graph.
P: Pehle hybrid + rerank. Kai-kadam wale sawaal fail hon tab graph.
- opensource | GraphRAG (Microsoft) | https://microsoft.github.io/graphrag/

## Agentic RAG | 2 | 81
K: Achha student ek kitaab mein na mile to doosri kholta hai, phir sawaal badal kar dhoondta hai.
M: Search ko **tool** bana do. Agent tay kare kab, kya, kitni baar dhoondna hai, aur nateeja kaafi hai ya nahi. **Text-to-SQL** se table wala data bhi.
G: Bina had ke dhoondne dena. Chakkar aur kharche ki had lagao.
Y: Ek baar ki search se, sochi hui search.
P: Mushkil sawaal agentic, aasaan sawaal seedha RAG.

## RAG ya Long Context? | 2 | 81
K: Do panne hain to dono padh lo. Poori library hai to pehle dhoondo.
M: Document chhote aur kam hain to seedha context mein do (caching ke saath). Bahut hain, badalte hain, ya har user ka haq alag hai to RAG.
G: "Bada context aa gaya, RAG khatam" sochna.
Y: Chhota = padha do. Bada = dhoondo.
P: Pehle seedha context wala version banao. Aksar wahi pehla launch hota hai.

## RAG ki Jaanch | 2 | 82
K: Khana kharab bana: sabzi kharab thi ya pakana? Dono alag chakho.
M: **Search ka naap**: recall@k, MRR, nDCG. **Jawab ka naap**: faithfulness (source se hi bola?), relevance (sawaal ka jawab?), citation sahi?
G: Sirf aakhri jawab dekhna. Pata hi nahi chalega gadbad kahan hai.
Y: Dhoondna alag naapo, likhna alag.
P: 50 sawaal + sahi chunk ka number. Yeh list tumhari sabse keemti file hai.
- official | Ragas metrics | https://docs.ragas.io/en/stable/concepts/metrics/

## RAG mein Ijaazat aur Taazgi | 2 | 82
K: Staff room ki file bachche ki search mein nahi aani chahiye. Aur purana timetable bhi nahi.
M: Search ke **waqt** user ke haq se filter karo. Document badle to dobara index, hataya to index se bhi hatao.
G: Model ko bolna "yeh secret mat batana". Jo context mein gaya, woh nikal sakta hai.
Y: Haq search mein, prompt mein nahi.
P: Har chunk mein `tenant_id`, `roles`, `updated_at` rakho.

# Photo, Awaaz, Video
> Multimodal

## Multimodal Models | 2 | 83
K: Dost ko photo dikha kar poocho "yeh kya hai?" Woh dekh kar bol deta hai.
M: Text ke saath photo, awaaz, video samajhne wale model. Photo bhi andar **image tokens** banti hai, isliye uska bhi bill aur context lagta hai. **CLIP** ne photo aur text ko ek hi naksha par rakhna sikhaya.
G: Chhota likha hua ya sahi ginti par poora bharosa. Zaroori number jaancho.
Y: Photo bhi token hai.
P: Bill ki photo se data, screenshot se bug samajhna.
- article | CLIP (paper) | https://arxiv.org/abs/2103.00020

## Document AI aur OCR | 2 | 83
K: Dukaan ke hazaron bill: naam, tareekh, rakam alag-alag khaane mein bharni hai.
M: **OCR** photo se akshar nikalta hai. **Vision LLM** layout bhi samajhta hai. Aksar dono milate hain, phir **schema** mein bhar kar code se jaancho (jod sahi hai?).
G: Rakam ko bina jaanche database mein daalna.
Y: Padho, khaane mein bharo, jaancho, shak ho to insaan.
P: Invoice, KYC form, prescription.

## Diffusion Models | 2 | 84
K: Barish mein dhundhla sheesha. Thoda-thoda saaf karte jao, photo dikhne lagti hai.
M: Training mein photo par shor daalte hain aur model shor hatana seekhta hai. Banate waqt poore shor se shuru karke kai kadam mein saaf karta hai. **Latent diffusion** yeh kaam chhoti jagah mein karta hai. **Guidance** = prompt ko kitna maano.
G: Photo mein likhe text aur haath ki ungliyan bina dekhe chhaap dena.
Y: Shor se shuru, photo par khatam.
P: Design ka draft, product background. Haq aur licence dekho.
- course | Diffusion Models Course (Hugging Face) | https://huggingface.co/learn/diffusion-course/unit0/1

## Video Generation | 3 | 84
K: Flip-book: har panna thoda alag, tez palto to chalta hua dikhe.
M: Photo jaisa hi, par har frame ka agle se mel (**temporal consistency**) zaroori. Text ya photo se chhoti clip banti hai.
G: Bina bataye asli insaan jaisa video banana. Ijaazat aur label zaroori.
Y: Mehnga aur dheema, chhote tukdon mein kaam karo.
P: Ad ka draft, padhai ki chhoti clip.

## Voice Agents | 2 | 84
K: Phone par dost: sunta hai, sochta hai, bolta hai, aur tum beech mein bolo to ruk jaata hai.
M: Do tareeke: **STT + LLM + TTS** ki line, ya seedha **speech-to-speech** model. **VAD** = kab bol raha hai. **Barge-in** = beech mein tokna.
G: Lambe jawab. Kaan se sunne mein do vaakya bahut hain.
Y: Voice mein sabse bada dushman der hai.
P: Appointment, order ka status. Paise wale kaam par confirm karwao.
- opensource | Pipecat | https://github.com/pipecat-ai/pipecat

## Deepfake, Watermark, Content Labels | 2 | 84
K: Nakli note pakadne ke liye asli note mein nishaan hota hai.
M: AI se nakli chehra ya awaaz ban sakti hai. **Watermark** chhupa nishaan hai, **C2PA** content ka itihaas likhne ka standard. Dono madad karte hain, pakki guarantee nahi.
G: "AI detector" ke jawab par kisi ko dosh dena. Woh galat ho sakta hai.
Y: Banao to batao.
P: Apne app mein AI se bani cheez par saaf label do.
- official | C2PA | https://c2pa.org/

# AI Agents 101
> Agent kya hai

## What are AI Agents? | 1 | 21
K: Chatbot raasta batata hai. Agent gaadi nikaal kar saaman le bhi aata hai.
M: Agent = LLM + **tools** + **loop** + ek **goal**. Woh khud tay karta hai agla kadam kya ho, karta hai, nateeja dekhta hai, phir aage.
G: Har cheez ko agent bana dena. Raasta pehle se pata hai to seedha code behtar.
Y: Socho, karo, dekho, dohrao.
P: Ticket hal karna, code theek karna, research karna.

## What are Tools? | 1 | 22
K: Dimaag tez hai par haath nahi. Tools agent ke haath hain.
M: Tool = tumhara function jise model **maang** sakta hai. Model sirf naam aur arguments likhta hai; chalata tumhara code hai.
G: Sochna ki model ne khud database badla. Chalaya tumhare code ne, isliye zimmedari bhi wahin.
Y: Model maangta hai, code karta hai.
P: Search, database, email, calculator.

## What is Harness Engineering? | 2 | 24, 89
K: Taakatwar ghoda bina lagaam ke gaadi nahi kheenchta.
M: Model ke aas-paas ka sab kuch: loop, tools, ijaazat, context, yaaddasht, jaanch, had. Wahi model, achha harness, kaafi behtar kaam.
G: Agent fail hua to turant bada model. Pehle harness dekho.
Y: Model dimaag, harness shareer.
P: Coding agents ka asli farak aksar harness mein hota hai.

## AI Agent vs Agentic AI vs Workflow | 1 | 85
K: Workflow = train ki patri. Agent = taxi driver jo raasta khud chunta hai. Agentic AI = poori transport company.
M: **Workflow**: kadam code mein tay. **AI agent**: ek LLM khud kadam chunta hai. **Agentic AI**: bada naam un systems ka jo khud plan karke, tools aur kabhi kai agents se, lamba kaam karte hain. Log in shabdon ko alag-alag tarah se bolte hain, isliye matlab pooch lo.
G: Naam par behas. Zaroori sawaal: kaun tay karta hai agla kadam, code ya model?
Y: Tay raasta = workflow. Badalta raasta = agent.
P: Sabse aasaan se shuru: ek prompt, phir workflow, phir agent.
- article | Building effective agents (Anthropic) | https://www.anthropic.com/engineering/building-effective-agents

## Autonomy ke Level | 2 | 85
K: Cycle seekhna: pehle papa pakadte hain, phir ek haath, phir akele.
M: Salaah do, poochh kar karo, karke batao, khud karo. Khatra jitna bada, azaadi utni kam.
G: Pehle din se poori azaadi.
Y: Bharosa kamaya jaata hai, naap kar.
P: Refund: Rs 200 tak khud, usse upar insaan.

> The Agent Loop

## Agent Loop | 1 | 23
K: Khana banate waqt: chakho, socho, namak daalo, phir chakho.
M: Dekho, socho, karo, nateeja samjho, dohrao, jab tak kaam ho jaye **ya had aa jaye**.
```python
for kadam in range(10):               # had zaroori
    jawab = model(messages, tools)
    messages.append(jawab)
    if not jawab.tool_calls:
        break                         # kaam khatam
    for call in jawab.tool_calls:
        messages.append(chalao(call)) # nateeja wapas
```
G: Had na lagana. Agent raat bhar ghoomega, bill subah milega.
Y: Loop + tools + had = agent.
P: Kadam, token, paisa, samay: chaaron ki had.

## Perception / User Input | 1 | 23
K: Pehle kaan khol kar suno, phir bhaago.
M: Agent ko kya mila: user ka message, file, photo, event, tool ka jawab. Saaf karo, zaroori hissa rakho.
G: Bahar ke text ko hukum maan lena. Web page data hai, malik nahi.
Y: Suno, chhaanto, phir socho.
P: Adhoora sawaal ho to ek chhota sawaal poochna sasta padta hai.

## Reason and Plan | 1 | 23
K: Mele jaane se pehle: ticket, paani, kaun saath jaayega.
M: Goal ko chhote kadam mein todna, agla kadam chunna. Lambe kaam mein **task list** likhwao.
G: Plan ko patthar ki lakeer maanna. Nayi baat mile to plan badle.
Y: Chhota plan, baar-baar taaza.
P: Khatarnak kaam mein pehle plan dikhao, haan mile to karo.

## Acting / Tool Invocation | 1 | 23
K: Soch liya "darwaza band karna hai". Ab haath badha kar band karo.
M: Model tool ka naam aur JSON arguments deta hai. Code jaanchta hai, chalata hai, nateeja deta hai. Kai tool saath bhi maang sakta hai (**parallel calls**).
G: Arguments bina jaanche chala dena.
Y: Maang, jaanch, chalao, wapas batao.
P: Likhne wale kaam **idempotent** banao, taaki do baar chalne par do baar paisa na kate.

## Observation & Reflection | 1 | 23
K: Teer chalaya, dekho kahan laga. Agla teer usi hisaab se.
M: Tool ka nateeja padhna, poochna "kya kaam hua?", galti ho to raasta badalna.
G: "Ho gaya" bolne par maan lena. Test chalao, file dekho.
Y: Nateeja dekho, bharosa mat karo.
P: Coding agent test chala kar khud ko jaanchta hai.

> Agent ki kism

## Simple Reflex Agent | 1 | 86
K: Garam tawa chhua, haath hata. Socha nahi.
M: "Agar yeh dikhe to yeh karo". Na yaaddasht, na plan.
G: Aisi jagah lagana jahan poori duniya dikhti nahi. Gol-gol ghoomega.
Y: Abhi jo dikha, bas wahi.
P: Thermostat, "password reset" wala auto-reply.

## Model-based Reflex Agent | 2 | 86
K: Andhere kamre mein tumhe yaad hai kursi kahan thi.
M: Andar duniya ka ek chhota naksha (**state**) rakhta hai, taaki jo abhi nahi dikh raha woh bhi yaad rahe.
G: Naksha purana ho jaana. Taaza karte raho.
Y: Reflex + yaad.
P: Robot vacuum jo saaf kiye kamre yaad rakhta hai.

## Goal-based Agent | 2 | 86
K: Kho-kho mein har kadam ek hi maqsad ke liye: us khiladi ko chhoona.
M: Goal diya hai, aage ke kadam soch kar chunta hai (search/planning).
G: Goal dhundhla dena. "Achha karo" goal nahi hai.
Y: Kahan pahunchna hai, pehle woh.
P: Zyada tar LLM agents yahi hain: "yeh bug theek karo".

## Utility-based Agent | 2 | 86
K: Ghar jaane ke teen raaste hain. Sabse sasta, tez, ya aaram wala? Number do, phir chuno.
M: Har nateeje ko ek **score** deta hai: samay, paisa, khatra mila kar. Sabse zyada score wala chunta hai.
G: Score mein zaroori cheez bhoolna. Sirf tezi ginoge to suraksha jaayegi.
Y: Sirf pahunchna nahi, achhe se pahunchna.
P: Model router: quality, kharcha aur der ka mila-jula score.

## Learning Agent | 2 | 86
K: Har match ke baad video dekh kar agla match behtar khelna.
M: Anubhav se khud ko badalta hai: **reinforcement learning**, ya LLM agents mein yaaddasht aur feedback se.
G: Live mein bina nazar ke seekhne dena. Galat aadat bhi seekhega.
Y: Karo, nateeja dekho, sudhro.
P: Pichhli galtiyon ke notes agle kaam mein dena.
- article | Intelligent agent (Wikipedia) | https://en.wikipedia.org/wiki/Intelligent_agent

> Example Use Cases

## Personal assistant | 1 | 30
K: Ghar ka samajhdaar bada bhai: yaad dilata hai, dhoond kar deta hai.
M: Calendar, email, notes, reminder. Yaaddasht aur ijaazat sabse zaroori.
G: Bina poochhe email bhej dena.
Y: Padhna aazaad, bhejna poochh kar.
P: Pehla version sirf padhe aur draft banaye.

## Code generation | 1 | 30, 93
K: Mistri jo naap leta hai, banata hai, phir hila kar dekhta hai ki majboot hai.
M: Code padho, badlo, test chalao, dohrao. Test hi agent ki aankh hai.
G: Bina padhe merge karna. Zimmedari tumhari hi hai.
Y: Achhe test = achha coding agent.
P: Chhote saaf task, alag branch, review zaroori.

## Data analysis | 1 | 30
K: Munshi ji: khaata kholo, jodo, batao kahan nuksaan hua.
M: Data dekho, SQL/Python likho, chalao, chart banao, samjhao.
G: Model se seedha jod karwana. Hisaab code se karwao.
Y: Model likhe, code gine.
P: Database par sirf padhne wala user do, aur query ki had.

## Web Scraping / Crawling | 1 | 30
K: Kai dukaanon ke board padh kar rate ki list banana.
M: Page kholo, zaroori data nikaalo, schema mein bharo. API ho to API pehle.
G: Site ke niyam, `robots.txt` aur privacy na dekhna.
Y: Ijaazat, dheere, saaf data.
P: Page ke text mein chhupe hukum se bacho (indirect prompt injection).

## NPC / Game AI | 1 | 30
K: Game ka chaiwala jo tumhe kal wali baat yaad dilata hai.
M: Kirdaar + yaaddasht + tay kaam (action list). Kahani model se, game ke niyam code se.
G: Model ko score ya paisa badalne dena.
Y: Baatein model ki, niyam game ke.
P: Chhota model aur chhota jawab, taaki game na atke.

# Tools / Actions
> Tool banana

## Tool Definition | 1 | 25, 26
K: Naye naukar ko auzaar ke saath parchi do: naam, kis kaam ka, kaise pakdo.
M: **Naam**, **kab use karna hai**, **input schema**, nateeja kaisa, galti kaisi. Model yahi padh kar chunta hai.
```json
{
  "name": "order_dekho",
  "description": "Order number se status laao. Rate ke liye nahi.",
  "input_schema": {
    "type": "object",
    "properties": {"order_id": {"type": "string"}},
    "required": ["order_id"]
  }
}
```
G: Do milte-julte tools. Model confuse hoga.
Y: Kam tools, saaf naam, saaf parchi.
P: Galti ka message aisa ho jise padh kar model khud sudhre: "tareekh YYYY-MM-DD mein do".

> Examples of Tools

## Web Search | 1 | 27
K: Purana akhbaar chhodo, aaj ka akhbaar lao.
M: Taazi jaankari ke liye. Search, kuch pages kholo, source ke saath jawab. Kai model companies apna search tool bhi deti hain.
G: Pehle nateeje ko sach maanna.
Y: Do source, link ke saath.
P: Tareekh wale sawaal: "aaj ki tareekh" context mein do.

## Code Execution / REPL | 2 | 28
K: Bachche ko chaaku dena hai to plastic wala, aur saamne baith kar.
M: Model ka likha code **sandbox** mein chalao: alag container, network band, samay aur memory ki had.
G: Apne server par seedha `exec()`.
Y: Band dabba, phir code.
P: Data analysis, ganit, file badalna.

## Database Queries | 2 | 28
K: Register padhne do, phaadne nahi.
M: Read-only user, tay tables, `LIMIT`, timeout. Ho sake to khula SQL nahi, tay function do.
G: Malik (admin) wala connection agent ko dena.
Y: Padhna alag, likhna alag.
P: Likhna ho to alag tool, jaanch aur ijaazat ke saath.

## API Requests | 1 | 27
K: Har dukaan ka apna darwaza, apni parchi.
M: Baahar ki service bulana: timeout, retry, key code mein (prompt mein kabhi nahi), nateeja chhota karke do.
G: Poora 5,000 line JSON model ko dena.
Y: Zaroori khaane chhaant kar do.
P: `429` aaye to ruk kar dobara, har baar thoda zyada ruk kar.

## Email / Slack / SMS | 1 | 29
K: Chitthi daak mein daal di to wapas nahi aati.
M: Bahar jaane wala sandesh wapas nahi hota. Pehle **draft**, phir insaan ki haan, phir bhejo.
G: "To" address model ke bharose. Allowed list rakho.
Y: Draft pehle, bhejna baad mein.
P: Ek hi sandesh do baar na jaye: message id yaad rakho.

## File System Access | 2 | 29
K: Bachche ko apna kamra do, poora ghar nahi.
M: Sirf ek folder. Path ko poora karke jaancho ki andar hi hai (`../` ki chaalaki). Mitaane par poochho.
G: `startswith` se path jaanchna. `/data-secret` bhi `/data` se shuru hota hai.
Y: Ek kamra, pehredaar ke saath.
P: Coding agents ko alag git worktree do.

# MCP, Skills, A2A
> MCP

## Model Context Protocol (MCP) | 1 | 31
K: Pehle har phone ka alag charger tha. Ab ek hi USB-C.
M: AI app aur tools ke beech ek saanjhi bhasha. Ek baar MCP server banao, kai apps use kar sakti hain. Server de sakta hai: **tools**, **resources** (padhne ka data), **prompts**.
G: Anjaan MCP server jod lena. Woh tumhare agent ko padh aur bahka sakta hai.
Y: Ek plug, kai auzaar.
P: Company ke andar ke systems ko ek hi tareeke se sab AI apps mein dena.

> Core Components

## MCP Hosts | 1 | 31
K: Ghar jisme saare plug point lage hain.
M: Host = woh AI app jise user kholta hai (chat app, IDE, tumhara agent). Kaunsa server judega, yeh host tay karta hai.
G: Host ko sirf screen samajhna. Ijaazat ka pehra bhi wahi deta hai.
Y: Host = app.
P: Host mein har tool ke liye allow/ask/deny rakho.

## MCP Client | 2 | 31, 33
K: Har auzaar ke liye ek taar.
M: Host ke andar ka hissa jo ek server se juda rehta hai: tools ki list laata hai, call bhejta hai.
G: Saare servers ke tools ek saath context mein thoosna. Zaroorat wale hi do.
Y: Ek client, ek server.
P: Naam takraaye to aage server ka naam lagao.

## MCP Servers | 1 | 31, 32
K: Dukaan jo apna kaam ek tay parchi par karti hai.
M: Tools, resources, prompts dene wala program. Database, Git, calendar, kuch bhi.
G: Server ko sab haq dena. Sirf zaroorat jitna.
Y: Server = auzaar dene wala.
P: Pehle official server dhoondo, phir apna banao.

> Creating MCP Servers

## Creating MCP Servers | 2 | 32
K: Apni dukaan kholo: board par saaf likho kya milta hai.
M: SDK se function likho, parchi (docstring, types) se schema ban jaata hai.
```python
from mcp.server import MCPServer
mcp = MCPServer("Dukaan")

@mcp.tool()
def rate(cheez: str) -> int:
    """Ek cheez ka rate rupaye mein."""
    return {"seb": 120, "kela": 50}[cheez]
```
G: `print()` karna jab server stdio par ho. Baatcheet hi kharab ho jaati hai; log stderr par bhejo.
Y: Chhote, saaf tools.
P: MCP Inspector se haath se jaancho, phir agent ko do.

## Local Desktop | 1 | 34
K: Ghar ka naukar: bahar koi nahi jaanta.
M: Server tumhare computer par, host use khud chalata hai, **stdio** se baat.
G: Bhoolna ki woh tumhare saare haq ke saath chal raha hai.
Y: Aasaan aur private.
P: Files, local git, apne scripts.

## Remote / Cloud | 2 | 34
K: Badi dukaan jahan sab aate hain, isliye guard aur ID card chahiye.
M: Server internet par, **Streamable HTTP** se, login **OAuth** se. Kai users, isliye har ek ka data alag.
G: Bina login ke khola hua server.
Y: Door ka server = pehchaan + had + log.
P: Har user ke token se hi database dekho, server ke apne bade token se nahi.

> Aur saanjhe tareeke

## Agent Skills | 2 | 91
K: Recipe ki almirah. Biryani banani ho tabhi biryani wali kitaab kholo.
M: Folder mein `SKILL.md`: naam, kab kaam aaye, aur kaam ka tareeka; saath mein scripts. Agent pehle sirf naam-parichay dekhta hai, zaroorat par poora kholta hai (**progressive disclosure**).
G: Dhundhla parichay. Agent ko pata hi nahi chalega kab kholna hai.
Y: Tool = haath, skill = tareeka.
P: "Hamari company mein report aise banti hai" ko skill bana do.
- official | Agent Skills | https://agentskills.io/

## AGENTS.md / CLAUDE.md | 1 | 91
K: Naye teacher ke liye class ke darwaze par chipki parchi.
M: Project ke niyam wali file jo coding agent shuru mein padhta hai: kaise chalana, test, style, kya mat chhuo.
G: Bahut lambi file. Zaroori baat dab jaati hai.
Y: Chhoti, sachchi, taazi.
P: Agent ek galti do baar kare to ek line jodo.
- official | AGENTS.md | https://agents.md/

## A2A: Agent se Agent | 3 | 91
K: Do company ke manager ek tay tareeke se chitthi likhte hain.
M: **Agent2Agent protocol**: alag companies ya frameworks ke agents ek doosre ko dhoondein (**agent card**) aur kaam dein. MCP agent ko **tools** se jodta hai, A2A agent ko **agent** se.
G: Ek hi app ke andar do function ke beech A2A lagana.
Y: MCP = auzaar, A2A = saathi.
P: Zaroorat tab jab doosra agent sach mein kisi aur team ka ho.
- official | A2A Protocol | https://a2a-protocol.org/

# Agent Memory
> Yaaddasht

## What is Agent Memory? | 1 | 35
K: Fish jaisi yaaddasht wala dost har baar naam poochta hai. Diary wala dost yaad rakhta hai.
M: Model khud kuch yaad nahi rakhta. Yaaddasht tumhara code banata hai: kya rakhna, kahan rakhna, kab wapas laana.
G: Sab kuch yaad rakhna. Kachra bhi wapas aayega.
Y: Rakho kam, laao sahi.
P: "Kal wali baat aage badhao" isi se chalta hai.

> Types of Memory

## Short Term Memory | 1 | 35
K: Abhi haath mein pakdi parchi.
M: Isi baatcheet ke messages aur tool ke jawab, jo context mein hain. Bhar jaye to purana hatao ya saar banao.
G: Niyam (system prompt) bhi kaat dena.
Y: Context hi chhoti yaaddasht hai.
P: Bade tool nateeje pehle hatao, baatcheet baad mein.

## Long Term Memory | 2 | 36
K: Diary jo agle saal bhi khulegi.
M: Database ya file mein rakhi baatein, jo nayi chat mein bhi mil jaati hain. Likhna, dhoondna, badalna, mitana: chaaron chahiye.
G: Do ulti baatein saath rakhna ("Pune mein rehta", "Delhi mein rehta"). Purani ko badlo.
Y: Diary bhi saaf karni padti hai.
P: Har yaad ke saath: kiski, kab, kahan se pata chali.

## Episodic vs Semantic Memory | 2 | 37
K: "Pichhle Sunday mela gaye the" = kahani. "Riya ko jalebi pasand hai" = baat.
M: **Episodic** = kya hua, kab. **Semantic** = pakki baatein. **Procedural** = kaam kaise karte hain.
G: Ek din ki baat ko hamesha ka sach bana dena.
Y: Kahani, baat, tareeka.
P: Kai kahaniyon se ek pakki baat nikalo, phir kahaniyan chhoti karo.

> Maintaining Memory

## RAG and Vector Databases | 2 | 37
K: Diary mein sahi panna jaldi kaise mile? Matlab se dhoondo.
M: Yaadon ke vector bana kar paas wali yaad laana. Saath mein tareekh aur zaroorat ka bhi wazan do.
G: Dusre user ki yaad aa jaana. `user_id` filter pakka.
Y: Matlab + taazgi + zaroorat.
P: 3-5 yaadein kaafi, 50 nahi.

## User Profile Storage | 1 | 36
K: Darzi ke paas tumhara naap likha hai.
M: Naam, bhasha, pasand, had, ek chhoti table ya JSON mein. Har chat mein thoda sa jodo.
G: Bina bataye private baatein rakhna. User dekh aur mita sake.
Y: Thoda, sahi, ijaazat se.
P: Tay khaane (schema) rakho, khula text nahi.

## Summarization / Compression | 2 | 38
K: Poori film ki jagah do minute ki kahani.
M: Purani baatcheet ka saar bana kar jagah khaali karna. Faisle, adhoore kaam, zaroori number bacha kar.
G: Saar ka saar ka saar. Har baar kuch kho jaata hai.
Y: Faisle rakho, gapshap chhodo.
P: Poora itihaas file mein rakho, context mein sirf saar.

## Forgetting / Aging Strategies | 2 | 38
K: Purane akhbaar raddi mein jaate hain.
M: Purani, kam kaam aayi yaadon ka wazan ghatao, mita do. **TTL** = expiry ki tareekh.
G: Allergy jaisi zaroori baat bhi mita dena. Kuch baatein kabhi purani nahi hoti.
Y: Bhoolna bhi ek hunar hai.
P: User bole "bhool jao" to sach mein mitao: database, vector aur backup ke niyam ke saath.

# Agent Architectures
> Common Architectures

## RAG Agent | 2 | 39
K: Librarian jo khud tay karta hai kaunsi almirah kholni hai.
M: Agent jiska mukhya tool search hai. Zaroorat ho to dobara, alag shabdon mein dhoondta hai.
G: Source na dikhana.
Y: Dhoondo, dekho kaafi hai ya nahi, phir bolo.
P: Company ka help desk.

## ReAct (Reason + Act) | 1 | 39
K: Jasoos: socho, suraag dhoondo, dekho kya mila, phir socho.
M: **Thought, Action, Observation** ka chakkar. Aaj ke tool-calling agents ka mool dhaancha yahi hai.
G: Purane tareeke se text mein se "Action:" kaatna. Ab native tool calling use karo.
Y: Socho, karo, dekho.
P: Sabse pehla agent hamesha yahi banao.

## Planner Executor | 2 | 40
K: Shaadi mein ek mama plan banate hain, baaki kaam karte hain.
M: Ek hissa plan banata hai, doosra chalata hai, gadbad ho to plan dobara banta hai.
G: Pehla plan hi aakhri maanna.
Y: Plan, karo, plan sudharo.
P: Lambe research ya migration ke kaam.

## DAG Agents | 3 | 40
K: Sabzi kaatna aur chawal dhona saath ho sakta hai. Pulao dono ke baad.
M: Kaam ka naksha jisme teer batate hain kaun kiske baad. Jo ek doosre par nahi tike, woh saath chalte hain.
G: Chakkar (A ke liye B, B ke liye A) bana dena.
Y: Jo saath ho sake, saath karo.
P: Report: 4 source saath padho, phir ek saar.

## Multi-Agents | 2 | 41
K: Cricket team: bowler, batsman, keeper. Par ek hi batsman chahiye to team mat bulao.
M: Kai agents, alag kaam aur alag context. Ek **supervisor** baantta hai ya ek doosre ko **handoff** dete hain.
G: Shuru se 6 agents. Token kai guna aur galtiyan jodon par.
Y: Pehle ek agent. Tootne lage tab do.
P: Fayda tab jab kaam sach mein alag aur saath-saath ho sake, jaise kai topic par research.

## Self-critique Agents | 2 | 41
K: Nibandh likh kar khud laal pen se jaancho.
M: Banao, jaancho, sudharo. Jaanch ke liye saaf list do. Asli jaanch (test, code) ho to aur achha.
G: Bina had sudharte rehna. 2-3 chakkar bahut.
Y: Likhne wala aur jaanchne wala alag rakho.
P: Kisi email ya report ko bhejne se pehle.

> Workflow Patterns

## Routing | 1 | 87
K: Hospital ka counter: "dard kahan hai? Us kamre mein jao."
M: Pehle pehchano kis tarah ka kaam hai, phir sahi prompt, model ya insaan ke paas bhejo.
G: "Pata nahi" wala raasta na rakhna.
Y: Pehchano, phir bhejo.
P: Aasaan sawaal chhote model ko: bada bachat ka raasta.
- article | Building effective agents (Anthropic) | https://www.anthropic.com/engineering/building-effective-agents

## Parallelization | 2 | 87
K: Teen dost teen dukaan dekhein, phir milein.
M: **Sectioning** = kaam ke hisse saath-saath. **Voting** = ek hi kaam kai baar, phir faisla.
G: Rate limit bhoolna. Ek saath 200 call = `429`.
Y: Alag kaam, saath karo.
P: Ek call jawab likhe, doosri suraksha jaanche.

## Orchestrator-Workers | 3 | 87
K: Head cook order dekh kar tay karta hai aaj kitne helper chahiye.
M: Ek LLM kaam dekh kar tukde banata hai (pehle se tay nahi), workers karte hain, phir jodta hai.
G: Workers ko adhoora kaam batana. Har ek ko goal, had aur jawab ka dhaancha do.
Y: Tukde chalte-chalte bante hain.
P: Kai files wala code badlaav.

## Evaluator-Optimizer | 2 | 87
K: Drawing teacher: "aankh thodi upar". Tum sudharte ho, phir dikhate ho.
M: Ek banata hai, doosra tay kasauti par number aur salaah deta hai, jab tak pass na ho.
G: Kasauti dhundhli rakhna.
Y: Banao, naapo, sudharo.
P: Anuvaad, SQL jo sach mein chalna chahiye.

## Handoff aur Human-in-the-loop | 2 | 87, 90
K: Bank clerk badi rakam par manager ko bulata hai.
M: **Handoff** = poori baatcheet kisi aur agent/insaan ko dena. **Approval** = ruk kar haan ka intezaar, aur wahin se aage.
G: Insaan ko bina saar ke chat thama dena.
Y: Bada khatra = insaan ki haan.
P: Refund, email, production deploy.

# Harness aur Context Engineering
> Context

## Context Engineering | 2 | 88
K: Picnic ka bag: sab nahi, sahi cheez.
M: Har kadam par tay karna ki model ki mez par **kya ho**: niyam, tools, zaroori data, saar. Chaar kaam: **bahar likho, chuno, chhota karo, alag karo**.
G: Prompt chamkate rehna jab asli dikkat 40,000 token ka kachra hai.
Y: Kam token, zyada matlab.
P: Har agent run mein dekho: context ka kitna hissa kis cheez ne khaya?
- article | Effective context engineering for AI agents (Anthropic) | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

## Context Rot, Lost in the Middle | 2 | 88
K: Lambe bhashan mein shuru aur ant yaad rehta hai, beech bhool jaata hai.
M: Context lamba hone par dhyan kamzor padta hai. Beech ki baat chhoot sakti hai.
G: Zaroori niyam beech mein daba dena.
Y: Zaroori baat upar ya bilkul neeche.
P: Lambe kaam mein goal aur task list ko beech-beech mein dobara saamne laao.
- article | Lost in the Middle (paper) | https://arxiv.org/abs/2307.03172

## Just-in-time Context | 2 | 88
K: Poori almirah mat uthao. Chaabi rakho, zaroorat par kholo.
M: Pehle se sab bharne ki jagah file ke naam, link, id do. Agent zaroorat par tool se khole.
G: Itna kam dena ki agent andhere mein ghoome.
Y: Naksha do, khazana wahin rehne do.
P: Coding agents poora code nahi padhte, `grep` karke zaroori file kholte hain.

## Compaction | 3 | 90
K: Diary bhar gayi. Zaroori baatein nayi diary ke pehle panne par likho, aage chalo.
M: Context bharne se pehle saar bana kar naya shuru: goal, faisle, badli hui files, aage kya.
G: Kaam ke beech galat jagah par karna.
Y: Bhar jaane se pehle saaf karo.
P: Saath mein progress file rakho, taaki saar se chhooti baat wahan mil jaye.

> Harness ke hisse

## Permissions | 2 | 89
K: Ghar mein: fridge kholo haan, gas jalao poochh kar, dawai ki almirah kabhi nahi.
M: Har tool ke liye **allow, ask, deny**. Deny sabse upar. Niyam **code** mein, prompt mein nahi.
G: Har baat par poochna. User bina padhe "haan" dabane lagta hai.
Y: Khatra dekh kar poochho.
P: Padhna allow, likhna ask, mitana deny.
- official | Permissions (Claude Code docs) | https://code.claude.com/docs/en/permissions

## Hooks | 3 | 89
K: School gate par guard har aane-jaane wale ka register likhta hai, chahe koi bhi ho.
M: Tay jagah par chalne wala tumhara code: tool se pehle, baad mein, kaam khatam hone par. Model bhool sakta hai, hook nahi.
G: Hook mein dheema kaam. Har kadam ruk jaayega.
Y: "Hamesha hona chahiye" = hook.
P: File badli to formatter chalao, secret dikhe to roko.
- official | Hooks (Claude Code docs) | https://code.claude.com/docs/en/hooks

## Subagents | 2 | 90
K: Bade bhai ne chhote ko library bheja. Woh 10 kitaab padh kar 5 line batata hai.
M: Alag context wala chhota agent. Bada kaam khud karta hai, sirf **nateeja** wapas deta hai. Main context saaf rehta hai.
G: Chhote kaam ke liye subagent. Samjhane mein hi zyada token lagenge.
Y: Zyada padhna, kam batana = subagent.
P: Kaam, had, aur jawab ka dhaancha saaf likh kar do.
- official | Subagents (Claude Code docs) | https://code.claude.com/docs/en/sub-agents

## Durable Execution | 3 | 90
K: Game mein bijli gayi. Save tha to wahin se chalu.
M: Har kadam ka nateeja save karo. Server gira to pehle se nahi, wahin se. Do baar na ho, isliye **idempotency key**. Auzaar: LangGraph checkpointer, Temporal jaise.
G: Dobara chalne par email do baar jaana.
Y: Karo, likho, aage badho.
P: Ghanton ya dinon wale kaam, jisme insaan ki haan ka intezaar hai.
- official | Temporal docs | https://docs.temporal.io/

## Ralph Loop | 3 | 90
K: Bhulakkad mistri jise roz subah wahi parchi do: "list dekho, ek kaam karo, tick lagao".
M: Ek bash loop jo har baar nayi, khaali yaaddasht ke saath wahi prompt chalata hai. Yaad files aur git mein.
G: Bina had ke chalana. Raat bhar mein paisa khatam.
Y: Ek chakkar, ek kaam, test hara, commit.
P: Bilkul naya project, sandbox mein, chakkar aur paise ki had ke saath.
- article | Ralph (Geoffrey Huntley) | https://ghuntley.com/ralph/

## Stop Conditions aur Budget | 1 | 89
K: Mele mein 200 rupaye aur 2 ghante. Khatam to ghar.
M: Had: kadam, token, paisa, samay. **Loop detection**: wahi tool, wahi arguments teesri baar? Ruko.
G: Had par chup-chaap marna. Batao kya hua, kya bacha.
Y: Har agent ki ghanti.
P: User-wise roz ki had bhi rakho.

## Verification Loop | 2 | 90
K: Sawaal hal karke ulta karke dekhte ho: 12 / 3 = 4, to 4 x 3 = 12.
M: "Ho gaya" ka saboot: test, lint, screenshot, ginti. Fail to wapas agent ko.
G: Agent se hi poochna "sahi hai na?"
Y: Saboot do, tab maanenge.
P: Yeh ek cheez agent ki quality sabse zyada badhati hai.
- article | Effective harnesses for long-running agents (Anthropic) | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents

## Computer aur Browser Use | 3 | 92
K: Chashma lagaya robot: screen dekhta hai, mouse chalata hai, phir dekhta hai.
M: Screenshot ya page ka dhaancha dekho, click/type karo, dobara dekho. API na ho tab kaam ka.
G: Apne asli bank login ke saath chhod dena.
Y: API hai to API. Nahi hai to screen.
P: Alag browser profile, tay sites, paise wale click par insaan.
- official | Computer use tool (Claude docs) | https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool

# Building Agents
> Khud se

## Manual (from scratch) | 1 | 42
K: Pehle khud cycle ka puncture banao. Phir dukaan par jao to samajh aayega.
M: SDK se model bulao, loop likho, jawab padho, galti aur rate limit sambhalo. Bahut baar bas 100-200 line.
G: `429` par turant dobara. Ruk kar, har baar zyada, thoda random (**backoff + jitter**).
Y: Ek baar khud banao, phir framework chuno.
P: Kai production agents sirf seedha SDK aur saaf loop hain.

> LLM Native Function Calling

## LLM Native "Function Calling" | 1 | 43
K: Pehle parchi par kaam ulta-pulta likha aata tha. Ab chhapa hua form aata hai.
M: Model text ki jagah saaf JSON deta hai: tool ka naam aur arguments. Tum chala kar nateeja usi **id** ke saath dete ho.
G: Ek jawab mein do tool calls hon aur ek hi ka nateeja dena.
Y: Maang ki id = jawab ki id.
P: Teeno badi companies mein idea wahi, naam alag. Beech mein adapter rakho.

## OpenAI Functions Calling | 1 | 43
K: Ek company ka form.
M: Naye kaam ke liye **Responses API**. Tool maang `function_call` item mein, `arguments` ek JSON **string**; nateeja `function_call_output` mein `call_id` ke saath.
G: `arguments` ko dict samajhna. Pehle `json.loads`.
Y: String kholo, jaancho, chalao.
P: `strict` schema se galat khaane kam aate hain.

## OpenAI Assistant API | 1 | 43
K: Purani dukaan jo band ho gayi. Board par naya pata likha hai.
M: OpenAI ne Assistants API ko 26 August 2026 ko band kar diya. Uski jagah **Responses API** aur **Conversations API** hain.
G: Purane tutorial se copy karna.
Y: Purana naam, naya ghar: Responses API.
P: Purana project mile to migration guide se badlo.

## Gemini Function Calling | 1 | 43
K: Doosri company ka form, khaane wahi.
M: Google ka SDK `google-genai`. Tools mein function declarations do; jawab mein `function_call` naam aur `args` (object) ke saath. Nateeja `function_response` mein.
G: Purana `google-generativeai` package lagana.
Y: `args` pehle se khula hua.
P: Adapter mein bas naam badlo, agent wahi.

## Anthropic Tool Use | 1 | 43
K: Teesri company ka form.
M: Tool mein `input_schema`. Jawab mein `tool_use` block, `input` pehle se dict. `stop_reason` `tool_use` ho to chalao aur `tool_result` ko `tool_use_id` ke saath **user** message mein do.
G: Nateeje alag-alag message mein. Saare ek hi user message mein do.
Y: `tool_use` aaya, `tool_result` do.
P: Assistant ka poora message (saare blocks) history mein waisa hi rakho.

> Building Using Frameworks

## Framework kab lein? | 1 | 44, 93
K: Do log ke liye khana hai to catering mat bulao.
M: Lo jab chahiye: state save, insaan ki haan, kai agents, tracing. Mat lo jab ek loop kaafi hai.
G: Framework ke andar kya prompt ja raha hai, yeh na dekhna.
Y: Pehle samajh, phir suvidha.
P: Apne tools aur eval framework se alag rakho, taaki badalna aasaan ho.

## LangChain | 2 | 44
K: Bada LEGO dabba.
M: Models, tools, retrievers ke taiyaar tukde aur ek jaisa interface. `create_agent` se jaldi agent.
G: Purane "chains" wale tutorial. Library bahut badli hai.
Y: Tukde taiyaar, samajh tumhari.
P: Kai model aur kai database jaldi aazmane ke liye.

## LangGraph | 2 | 44
K: Metro ka naksha: station, patri, aur beech mein utar kar wapas chadhna.
M: Agent ko **graph** ki tarah: nodes, edges, state. **Checkpointer** se save, ruk kar insaan se poochna, wahin se chalu.
G: Seedhe kaam ke liye graph.
Y: State + raasta + save.
P: Lambe, rukne wale, approval wale agents.

## LlamaIndex | 2 | 45
K: Library ka visheshagya.
M: Documents laana, index karna, dhoondna, aur un par agent. RAG par zor.
G: Default settings par ruk jaana.
Y: Data wale agents ke liye.
P: Kai tarah ke documents wala search.

## Haystack | 2 | 45
K: Pipe jodte jao, paani behta jaye.
M: **Pipeline** jisme components jude hote hain: search, rerank, LLM. Saaf aur jaanchne mein aasaan.
G: Components ke input-output ke naam na milana.
Y: Pipe saaf, to dikkat jaldi dikhe.
P: Production search aur RAG.

## AutoGen | 2 | 45
K: Dost jo aapas mein baat karke hal nikalte hain.
M: Kai agents ki baatcheet wala Microsoft ka project. Iska GitHub 20 November 2026 ko archive ho gaya. Naya kaam **Microsoft Agent Framework** mein.
G: Naya bada project purane AutoGen par shuru karna.
Y: Idea seekho, naye ghar mein banao.
P: Purana code mile to migration guide dekho.

## CrewAI | 2 | 45
K: Natak ki team: lekhak, director, actor.
M: Agents ko **role, goal, kahani** do, kaam baanto. Jaldi demo ban jaata hai.
G: Role likhne se quality aa jaayegi, yeh sochna. Tools aur jaanch se aati hai.
Y: Role + task + crew.
P: Content aur research ke multi-agent demo.

## Smol Depot | 2 | 45
K: Chhoti jeb wali machine.
M: Is naam ka koi official agent framework humein nahi mila (yeh purane roadmap ka naam hai). Chhota framework chahiye to Hugging Face ka **smolagents** dekho. Khaas baat: agent JSON ki jagah **Python code** likh kar kaam karta hai.
G: Us code ko bina sandbox chalana.
Y: Chhoti library, code wala agent.
P: Seekhne aur open models ke saath.

## Agno | 2 | 45
K: Halka school bag.
M: Python framework: agent, yaaddasht, knowledge, team, aur chalane ka server.
G: Sirf "tez" sun kar chunna. Tumhari der LLM mein hai, framework mein nahi.
Y: Halka aur seedha.
P: Jaldi API wala agent khada karna.

## Company ke Agent SDKs | 2 | 93
K: Gaadi company ka apna service center.
M: **Claude Agent SDK**, **OpenAI Agents SDK**, **Google ADK**, **Microsoft Agent Framework**. Loop, tools, sessions, tracing saath milta hai. Bahar se: **Pydantic AI**, **Vercel AI SDK** (TypeScript).
G: Bina soche ek company se bandh jaana.
Y: Jis model par ho, uska SDK pehle dekho.
P: Ek hi chhota kaam do SDK mein banao, phir chuno.
- official | Claude Agent SDK | https://code.claude.com/docs/en/agent-sdk/overview
- official | OpenAI Agents SDK | https://openai.github.io/openai-agents-python/
- official | Google ADK | https://google.github.io/adk-docs/

## Coding Agents | 2 | 93
K: Naya developer jo tez hai, par project ko nahi jaanta.
M: Tools: file padho, badlo, terminal, search. Achha kaam tab jab: saaf task, chhota hissa, chalne wale test, project ke niyam likhe hon.
G: "Poora app bana do" ek line mein.
Y: Task + test + review.
P: Plan maango, chhote PR, har line samajh kar merge.

# Evaluation and Testing
> Kya naapein

## Metrics to Track | 1 | 46
K: Report card mein sirf total nahi, har subject ka number hota hai.
M: **Kaam pura hua?** Kitne kadam, kitna paisa, kitni der, kitni baar insaan ko bulaya, kitni galat harkat.
G: Sirf "user ne thumbs up diya" par chalna. Bahut kam log dabate hain.
Y: Safalta + kharcha + der + suraksha.
P: Ek dashboard: "hal hue kaam ka kharcha".

## Golden Dataset | 1 | 46, 97
K: Teacher ke paas sawaal aur sahi jawab ki copy hoti hai.
M: Asli users ke 30-100 sawaal, sahi jawab ya kasauti ke saath. Aasaan, mushkil, ajeeb aur "mana karna hai" wale bhi.
G: Khud sab sawaal ghadna. Asli log alag tarah se poochte hain.
Y: Har naya bug = ek naya test.
P: 20 se shuru karo. Zero se bahut behtar.

## Unit Testing for Individual Tools | 1 | 46
K: Gaadi banane se pehle har brake alag se jaancho.
M: Tool ek aam function hai: sahi input, galat input, khaali, timeout. LLM ki zaroorat nahi.
G: Sirf sahi wala raasta jaanchna.
Y: Tool pakka, to agent aadha pakka.
P: Galti ka message bhi test karo, model use padhega.

## Integration Testing for Flows | 2 | 46
K: Natak ki poori rehearsal, sirf apni line nahi.
M: Poora agent chalao. **Nakli model** (pehle se likhe jawab) se loop jaancho, asli model se kabhi-kabhi eval.
G: Har commit par asli model chala kar bill aur ulte-pulte test pana.
Y: Loop nakli model se, akal eval se.
P: Test: tool fail ho, had aa jaye, user mana kare.

## Human in the Loop Evaluation | 2 | 47
K: Khana machine nahi, dadi chakh kar batati hain.
M: Insaan kuch namoone dekh kar number de: tay kasauti ke saath. Do log alag bolein to kasauti sudharo.
G: "Kaisa laga?" poochna.
Y: Saaf sawaal, haan/na jawab.
P: Hafte mein 30 asli baatcheet khud padho. Koi dashboard iski jagah nahi le sakta.

## LLM-as-Judge | 2 | 97
K: Ek teacher copy jaanche, par kabhi-kabhi principal bhi dekh le.
M: Model se jawab ko kasauti par naapna. Usme jhukaav hote hain: lamba jawab pasand, pehla wala pasand, apna andaaz pasand.
G: Judge ko kabhi insaan ke number se na milana.
Y: Judge ko bhi test karo.
P: 1-10 ki jagah pass/fail, wajah ke saath.

## Agent Trajectory Eval | 3 | 97
K: Sirf manzil nahi, raasta bhi: kya laal batti todi?
M: Agent ke kadam dekhna: sahi tool, sahi kram, faaltu chakkar, mana kiya kaam. **pass@k** = k mein se ek baar bhi sahi; **pass^k** = har baar sahi.
G: Ek hi tay raaste ki zid. Kai raaste sahi ho sakte hain; nateeja jaancho.
Y: Ek baar sahi nahi, har baar sahi.
P: Customer wale agent ke liye pass^k dekho.
- article | Demystifying evals for AI agents (Anthropic) | https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents

## Benchmarks | 2 | 97
K: Board exam ke number madad karte hain, par naukri ka interview alag hai.
M: **MMLU** (gyaan), **GPQA** (mushkil science), **HumanEval / SWE-bench** (code), **Arena** (logon ki pasand). Sawaal training mein aa gaye hon to number jhootha (**contamination**).
G: Leaderboard dekh kar model chunna.
Y: Duniya ka test ishaara, tumhara test faisla.
P: Top 3 model lo, apne 50 sawaal par daudao.
- opensource | SWE-bench | https://www.swebench.com/

## A/B Test aur Online Eval | 2 | 97, 99
K: Aadhi class ko naya tareeka, aadhi ko purana, phir number milao.
M: Asli users par tulna. **Shadow** = naya chup-chaap chale, dikhe nahi. **Canary** = pehle thode users.
G: Do din mein faisla. Kaafi log aane do.
Y: Ghar par eval, bazaar mein A/B.
P: Pehle hi likh lo: kaunsa number sudhre to jeet.

> Frameworks

## LangSmith | 2 | 47 | SS8mGqf9wfrNqenIWvN8Z
K: Copy jaanchne wala register.
M: LangChain team ka platform: dataset rakho, eval chalao, versions ki tulna karo. LangChain ke bina bhi chalta hai.
G: Private data bina soche bahar bhejna.
Y: Dataset + eval + tulna.
P: Prompt ke do version saath-saath dekhna.

## DeepEval | 2 | 47
K: pytest ka LLM wala bhai.
M: Python test ki tarah LLM ke test: relevance, faithfulness, apni kasauti.
G: Bhoolna ki kai metric andar se LLM bulate hain: paisa aur thoda utaar-chadhaav.
Y: Test likho, CI mein chalao.
P: Merge se pehle chhota eval gate.

## Ragas | 2 | 47
K: RAG ka khaas doctor.
M: RAG ke naap: faithfulness, answer relevancy, context precision, context recall.
G: Number ka matlab samjhe bina had lagana. Pehle 20 example khud padho.
Y: Search aur jawab, dono alag naapo.
P: Chunking badalne se pehle aur baad ka number.

# Debugging and Monitoring
> Nazar

## Structured logging & tracing | 1 | 48
K: Hawai jahaz ka black box.
M: **Log** = ek ghatna, JSON mein. **Trace** = ek request ki poori kahani. **Span** = us kahani ka ek kadam (LLM call, tool call), samay aur token ke saath.
```json
{"trace": "a1f", "span": "tool", "name": "order_dekho",
 "ms": 84, "ok": true}
```
G: Password, phone number log mein likhna.
Y: Har kadam ka saboot, bina raaz ke.
P: "Agent ne aisa kyun kiya?" ka jawab sirf trace se milega.

> Observability Tools

## LangSmith | 2 | 48 | xp7TCTRE9HP60_rGzTUF6
K: Agent ka CCTV.
M: Har run ka ped: kaunsa prompt gaya, kya aaya, kitna laga. Kharab run ko seedha test dataset mein daal sakte ho.
G: Sirf error dekhna. Chup-chaap galat jawab bhi dhoondo.
Y: Dekho, chuno, test banao.
P: Roz ke 10 sabse mehnge run dekho.

## Helicone | 2 | 48
K: Toll naka: har gaadi yahan se guzarti hai, isliye ginti aasaan.
M: LLM ki request iske raaste (**proxy**) se jaati hai, kharcha aur log mil jaate hain. Lene se pehle project ki taaza haalat official site par dekho.
G: Raaste ka naka band hua to tum bhi band. Uska upaay socho.
Y: Ek line badlo, ginti pao.
P: Jaldi kharcha dekhna ho tab.

## LangFuse | 2 | 48
K: Apne ghar mein lagaya CCTV.
M: Open source: tracing, prompt versions, eval. Apne server par chala sakte ho.
G: Self-host kiya par backup nahi.
Y: Data ghar mein, nazar poori.
P: Jahan data bahar nahi ja sakta.

## openllmetry | 3 | 48
K: Har brand ke TV par chalne wala ek plug.
M: **OpenTelemetry** par bana: traces kisi bhi monitoring tool mein bhejo. Company badlo, code wahi.
G: Prompt ka poora text default mein jaane dena. Setting dekho.
Y: Ek standard, kai jagah.
P: Company mein pehle se Grafana/Datadog ho to.

# AI Production mein
> Pakka banao

## Structured Output | 1 | 94
K: Khula nibandh nahi, chhapa hua form bharwao.
M: Jawab tay **JSON schema** mein. **Constrained decoding** galat token chunne hi nahi deta. Phir bhi matlab ki jaanch code se.
```python
from pydantic import BaseModel, Field
class Bill(BaseModel):
    dukaan: str
    rakam: float = Field(gt=0)
print(Bill.model_validate_json('{"dukaan": "Verma", "rakam": 250}'))
```
G: Dhaancha sahi = baat sahi maanna.
Y: Form sahi, phir baat jaancho.
P: Fail ho to galti wapas do, 1-2 baar dobara, phir insaan.
- official | Pydantic docs | https://docs.pydantic.dev/latest/

## LLM Gateway, Retry, Fallback | 2 | 95
K: Ek raasta band to doosra. Aur band darwaze ko sau baar mat khatkhatao.
M: Sab LLM call ek jagah se: key, had, log, **retry**, **circuit breaker**, **fallback** doosre model par.
G: Fallback model ko kabhi test na karna.
Y: Ek darwaza, kai raaste.
P: Har model ke liye wahi eval chalao, tab fallback banao.
- opensource | LiteLLM | https://docs.litellm.ai/

## OpenRouter | 1 | 95
K: Ek remote se saare TV.
M: Hosted gateway: ek key aur ek API se sainkdon model, fallback ke saath.
G: Private data bhejna bina soche. Ab do company ke haath se guzarta hai.
Y: Aazmane ke liye badhiya, private data se pehle niyam padho.
P: Kai model ki tulna jaldi karni ho.
- official | OpenRouter Quickstart | https://openrouter.ai/docs/quickstart

## Model Routing | 2 | 95
K: Chhoti chot nurse dekhe, badi doctor.
M: Sawaal ke hisaab se model: niyam se, chhote classifier se, ya chhota pehle aur shak ho to bada.
G: Router ki galti na naapna.
Y: Sahi kaam, sahi size.
P: Pehle sirf niyam wala router. Aksar kaafi.

## Semantic Cache | 3 | 96
K: "Dukaan kab khulti?" aur "Kitne baje kholte ho?" ka jawab ek hi hai.
M: Milte-julte sawaal ka purana jawab de do. **Exact cache** surakshit, **semantic** mein galat milaan ka khatra.
G: Ek user ka private jawab doosre ko mil jaana.
Y: Sabke liye same jawab ho, tabhi.
P: FAQ par haan, "mera balance" par kabhi nahi.

## Kharcha aur Latency kam karo | 2 | 96
K: Chhote thaile, seedha raasta, ek chakkar mein do kaam.
M: Kram: faaltu token hatao, prompt cache, chhota model, output chhota, calls saath-saath, stream, batch.
G: Naape bina sudharna.
Y: Pehle naapo, phir sabse bada kharcha kaato.
P: p95 der aur "ek safal kaam ka kharcha" likho.

## Hallucination ka ilaaj | 1 | 98
K: Dost jo "pata nahi" bolne se sharmaata hai aur kahani bana deta hai.
M: Source do, usi se bolne ko kaho, **citation** lo aur code se jaancho, "pata nahi" ki ijaazat do, number tool se lao.
G: "Jhooth mat bolna" likh kar chain se so jaana.
Y: Kam hoti hai, zero nahi. Jaanch rakho.
P: Dawai, paisa, kanoon: insaan ki jaanch zaroori.

## LLMOps | 2 | 99
K: Recipe badli to register mein likho, chakho, phir grahak ko do.
M: Prompt, model, tools, data sabka **version**. Badlaav, eval gate, canary, nazar, zaroorat ho to **rollback**.
G: Dashboard se seedha live prompt badalna.
Y: Prompt bhi code hai.
P: Har jawab ke log mein prompt version aur model ka naam.

## AI System Design | 3 | 102
K: Ghar banane se pehle naksha: kitne log, kitne kamre, bijli jaaye to?
M: Zaroorat, kitne users, data kahan, model, RAG/tools, jaanch, suraksha, kharcha, fail hone par kya.
G: Seedha model ke naam se shuru karna.
Y: Problem pehle, model baad mein.
P: Interview aur asli design doc, dono ka yahi kram.

# Security & Ethics
> Suraksha

## Prompt Injection / Jailbreaks | 1 | 49, 100
K: Kisi ne chitthi mein likh diya "chaukidaar, darwaza khol do" aur chaukidaar ne khol diya.
M: **Direct**: user khud bahkaye. **Indirect**: web page, email ya file mein chhupa hukum. Abhi koi 100% ilaaj nahi, isliye **nuksaan ki had** baandho.
G: "Aise hukum mat maanna" likh kar surakshit maanna.
Y: Bahar ka text data hai, hukum nahi.
P: Teen cheezein ek saath mat do: private data, bahar ka text, bahar bhejne ka raasta.

## OWASP LLM Top 10 | 2 | 100
K: Ghar ki suraksha ki 10 baaton wali list.
M: LLM apps ke aam khatre: prompt injection, private data nikalna, supply chain, zaroorat se zyada haq, output par andha bharosa, bekaabu kharcha aur aur bhi. Taaza list official site par.
G: List ko sirf ek baar dekhna.
Y: Har feature par yeh list chalao.
P: Model ka output SQL, HTML ya shell mein jaane se pehle jaancho.
- official | OWASP GenAI Security Project | https://genai.owasp.org/llm-top-10/

## Lethal Trifecta (khatarnak tikdi) | 2 | 100
K: Chor ko teen cheez chahiye: ghar ki chaabi, tumhe behlane ka mauka, aur bhaagne ka raasta. Ek bhi na mile to chori nahi.
M: Agent mein teen baatein ek saath: private data padhna, anjaan ka text padhna, bahar kuch bhej paana.
G: Sochna ki prompt mein "chori mat karna" likhna kaafi hai.
Y: Teen mein se ek hatao.
P: Har naya tool jodte waqt yeh teen sawaal poocho.
- article | The lethal trifecta (Simon Willison) | https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/

## Tool sandboxing / Permissioning | 2 | 49, 89
K: Chidiyaghar ka sher: pinjra pehle, darshan baad mein.
M: Kam se kam haq, sandbox, network band, chhoti umar wale token, khatarnak kaam par haan.
G: Agent ko apna admin token dena.
Y: Jitna kaam, utna haq.
P: Socho: agent poori tarah bahak jaye to sabse bura kya hoga? Use rok do.

## Data Privacy + PII Redaction | 1 | 50
K: Doosre ki diary mat dikhao.
M: Naam, phone, Aadhaar, card jaisi cheez model aur log mein jaane se pehle hatao/dhako. Kitne din rakhoge, tay karo. Provider data ka kya karta hai, padho.
G: Sirf regex par bharosa. Naam aur pate chhoot jaate hain.
Y: Jo zaroori nahi, woh bhejo hi mat.
P: India mein DPDP Act, Europe mein GDPR.

## Bias & Toxicity Guardrails | 2 | 50, 101
K: Tarazu tedha ho to har tol galat.
M: Data ka jhukaav model mein aata hai. Input/output par **guardrails**, aur alag-alag logon ke naam/bhasha se same sawaal ka test.
G: Itna sakht filter ki aam sawaal bhi ruk jaye.
Y: Barabar naapo, zyada mat roko.
P: Naukri, loan, school admission: AI akela faisla na le.

## Safety + Red Team Testing | 2 | 50, 100
K: Chor ban kar apna hi taala tod kar dekho.
M: Khud hamla karo: injection, private data nikalwana, tool ka galat istemaal, gaali. Jo toota use test bana do.
G: Sirf launch se pehle ek baar.
Y: Todo, theek karo, test jodo.
P: Naya tool juda = naya red team.

> Zimmedari

## Explainability aur Transparency | 2 | 101
K: Teacher number kaate to wajah bhi bataye.
M: User ko batao: yeh AI hai, jawab kahan se aaya, galat ho to kise bolein. Model apni soch ki jo wajah likhta hai, woh hamesha asli wajah nahi hoti.
G: AI ko insaan bata kar pesh karna.
Y: Batao, dikhao, raasta do.
P: Source link + "insaan se baat karein" button.

## AI Kanoon aur Governance | 2 | 101
K: Sadak par gaadi hai to traffic ke niyam bhi.
M: **EU AI Act**: khatre ke level ke hisaab se niyam. **India DPDP Act**: personal data. **NIST AI RMF**: khatra sambhalne ka dhaancha. Tareekhein badalti hain, official page dekho.
G: "Hum chhoti company hain, hum par lagu nahi" maan lena.
Y: Kaam, data, desh: teeno dekh kar niyam.
P: Har AI feature ki ek panne ki file: kaam, data, khatra, malik. Kanooni sawaal vakeel se.
- official | EU AI Act (European Commission) | https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai
- official | NIST AI RMF | https://www.nist.gov/itl/ai-risk-management-framework

## Copyright aur Licence | 2 | 101
K: Dost ki drawing par apna naam mat likho.
M: Training data, model ki licence, aur bani hui cheez: teeno ke alag niyam, aur desh ke hisaab se alag.
G: Open model = kuch bhi kar lo, yeh maanna.
Y: Licence padho, likh kar rakho.
P: Dhandhe wale project mein model aur data ki licence ki list.

# Project Ready
> Banate-banate seekho

## Project: Notes se Poochho | 1 | 15, 77
K: Apni hi copy ko bolna sikhao.
M: 5 PDF do, sawaal poochho, source ke saath jawab. Hybrid search, "pata nahi" bolna, 30 sawaal ka eval.
G: Screen sundar banane mein hafta lagana aur eval chhod dena.
Y: Chhota, naapa hua, poora.
P: README mein likho: recall kitna tha, kya badla, kitna hua.

## Project: Tool wala Agent | 2 | 26, 42
K: Pehla robot jo sach mein kaam karta hai.
M: Bina framework: loop, 3-4 tools, had, ijaazat, trace, nakli model se test.
G: 15 tools se shuru.
Y: Teen tools, sab pakke.
P: Loop samjha sakte ho, to interview aadha jeet gaye.

## Project: MCP Server | 2 | 32, 34
K: Apni dukaan ka plug banao.
M: Apne kisi asli data (kharcha, notes) ka MCP server: 3 tools, saaf parchi, test, login.
G: Database ka khula SQL tool.
Y: Chhota aur surakshit.
P: Roz khud use karo. Asli dikkatein tabhi dikhengi.

## Project: Chhota Fine-tune | 3 | 73, 76
K: Tote ko apni bhasha ki 10 baatein sikhana.
M: Chhota model + LoRA + tumhara tay kaam, pehle/baad ka number, model card.
G: Pehle ka number na lena.
Y: Sikhao, naapo, sach likho.
P: "Fine-tuning se fayda nahi hua" bhi achha nateeja hai, agar naapa ho.

## Final Project: Customer Support Agent | 3 | 102
K: Ab tak ke saare auzaar ek dukaan mein.
M: RAG + tools + insaan ki haan + eval + trace + cache + API + Docker + CI. Book ke Part 16 mein poora code hai.
G: Sab ek saath likhna. Ek-ek hissa jodo, har baar test.
Y: Yahi woh project hai jo tumhe "ready" banata hai.
P: Deploy karo, 5 logon se use karwao, unki galtiyon se 10 naye test banao.
