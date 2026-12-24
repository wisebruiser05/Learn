# Part 5: MongoDB

## 26. Documents: file wala godaam

### Kahani
SQL = register, har line mein same khaane. MongoDB = **files ka godaam**. Har bachche ki ek file. Kisi mein photo, kisi mein 3 medal, sab apni marzi. File = JSON jaisa **document**.

### Matlab kya hai
- **Database** → **collection** (table jaisa) → **document** (row jaisa).
- `_id` = har document ka roll number, na do to khud banega (`ObjectId`).
- Andar object aur list dono rakh sakte ho.
- `mongosh` = baat karne ki khidki, bhasha JavaScript.
- Collection pehle banane ki zaroorat nahi, pehli `insert` par ban jaati hai.

### Code
```mongo
db.bachche.insertOne({ _id: 1, naam: "Riya", umar: 10,
  pata: { sheher: "Pune", pin: "411001" }, shauk: ["chess", "naach"] })
db.bachche.insertMany([
  { _id: 2, naam: "Om", umar: 12, shauk: ["chess"] },
  { _id: 3, naam: "Zoya", umar: 11, pata: { sheher: "Goa" } },
])
db.bachche.find()
db.bachche.findOne({ "pata.sheher": "Goa" })
```

### Line by line
- Om ki file mein `pata` nahi, Zoya ki mein `shauk` nahi. Chalega.
- `"pata.sheher"` = andar ka khaana, dot ke saath, **quotes mein**.

### Galti mat karna
"Schema nahi hai" ka matlab "soch nahi chahiye" nahi. `umar: 10` aur `umar: "10"` dono daal doge to dhoondhte waqt aadhe gayab. App mein ya database mein jaanch lagao (Chapter 31).

### Yaad rakho
Document = JSON file, collection = almari.

### Practice
Q26.1 `kitaab` collection: 3 kitaab, ek mein 2 lekhak (list).
Q26.2 `find()` mein sirf naam dikhao, `_id` chhupao.
Q26.3 Same `_id` dobara daalo. Kya hua?
Q26.4 Table, row, column, JOIN: MongoDB mein kya kehlate hain?
Q26.5 `10` aur `"10"` wali gadbad karke dekho.

## 27. Dhoondhna aur Badalna

### Kahani
SQL mein `WHERE rs > 50`. MongoDB mein shart bhi ek **object** hai: `{ rs: { $gt: 50 } }`. `$` wale shabd = hukum.

### Matlab kya hai

| Kaam | Hukum |
|---|---|
| milao | `$gt $gte $lt $ne $in` |
| jodo | `$or $and $not` |
| list | `$all`, `$elemMatch`, `$size` |
| hai ya nahi | `$exists` |
| badlo | `$set $unset $inc $push $pull $addToSet` |

- `updateOne(shart, badlav, { upsert: true })`.
- `.sort({ rs: -1 }).limit(2)`. -1 = ulta.

### Code
```mongo lib=dukaan.js
db.saaman.insertMany([
  { _id: 1, naam: "pen", type: "school", rs: 10, tags: ["neela", "sasta"] },
  { _id: 2, naam: "copy", type: "school", rs: 40, tags: ["sasta"] },
  { _id: 3, naam: "bag", type: "school", rs: 500, tags: ["neela"] },
  { _id: 4, naam: "chai", type: "khana", rs: 15 },
  { _id: 5, naam: "samosa", type: "khana", rs: 20, tags: ["garam"] },
])
db.orders.insertMany([
  { _id: 101, grahak: "Riya", kab: ISODate("2027-01-05"),
    items: [{ naam: "pen", rs: 10, kitne: 5 },
            { naam: "copy", rs: 40, kitne: 2 }] },
  { _id: 102, grahak: "Om", kab: ISODate("2027-01-09"),
    items: [{ naam: "bag", rs: 500, kitne: 1 }] },
  { _id: 103, grahak: "Riya", kab: ISODate("2027-02-02"),
    items: [{ naam: "samosa", rs: 20, kitne: 4 },
            { naam: "pen", rs: 10, kitne: 1 }] },
])
```

Yeh `dukaan.js` naam se bacha lo, aage `load` karenge.

```mongo
load("dukaan.js")
db.saaman.find({ type: "school", rs: { $lt: 100 } }, { naam: 1, _id: 0 })
db.saaman.find({ tags: "neela" }, { naam: 1 }).sort({ rs: -1 })
db.saaman.countDocuments({ tags: { $exists: false } })
db.saaman.updateOne({ _id: 4 }, { $inc: { rs: 3 },
  $addToSet: { tags: "garam" } })
db.saaman.findOneAndUpdate({ naam: "chai" }, { $set: { rs: 20 } },
  { returnDocument: "after" })
db.orders.updateOne({ _id: 101, "items.naam": "pen" },
  { $set: { "items.$.kitne": 6 } })
db.orders.findOne({ _id: 101 }).items[0]
```

### Line by line
- `{ tags: "neela" }` = list mein kahin bhi "neela" ho.
- `$inc` andar hi jodta hai, do log saath aayein to bhi sahi.
- `items.$` = "jo item shart se mila, wahi".

### Galti mat karna
`items` mein do shart **ek hi item** par chahiye to `$elemMatch` lo. `{ "items.naam": "pen", "items.kitne": 2 }` ka matlab "kisi item ka naam pen, aur **kisi bhi** item ka kitne 2".

### Yaad rakho
Shart object, hukum `$`.

### Practice
Q27.1 `khana` ya 30 se saste, daam ke kram mein.
Q27.2 `$elemMatch` wali gadbad dikhao: pen aur kitne 2.
Q27.3 Sab `school` cheezon par 10% daam badhao (`$mul`).
Q27.4 Order 102 mein naya item daalo, phir hatao.
Q27.5 Upsert se "aaj kitne log aaye" counter.
Q27.6 Naam mein "sa" ho (regex). Kab dheema?

## 28. Data ka Naksha: andar ya alag?

### Kahani
Tiffin mein roti-sabzi **saath** rakhte ho, kyunki saath khaate ho. Par poori library school bag mein nahi le jaate, sirf **card** rakhte ho. MongoDB ka asli hunar: kya andar (**embed**), kya alag (**reference**).

### Matlab kya hai

| Andar rakho | Alag rakho |
|---|---|
| hamesha saath padhte ho | alag bhi padhte ho |
| thode (10-100) | bahut, badhte rehte hain |
| usi ka hissa | kai jagah saanjha |

- Ek document ki had **16 MB**. Kabhi na rukne wali list andar mat rakho.
- **Extended reference**: id + jo aksar dikhana hai (naam) ki copy.
- **Bucket**: sensor ki 1000 reading ka ek document.
- Sawaal: "**App kaise padhegi?**" Naksha usi se. SQL mein ulta: pehle data, phir sawaal.

### Code
```mongo
db.post.insertOne({
  _id: 1, title: "Mera pehla post",
  likhne_wala: { id: 7, naam: "Riya" },
  tags: ["dosti", "school"],
  aakhri_comments: [{ naam: "Om", text: "Wah!" }],
  kul_comments: 1,
})
db.comment.insertOne({ post: 1, naam: "Om", text: "Wah!" })

function naya(naam, text) {
  db.comment.insertOne({ post: 1, naam, text })
  db.post.updateOne({ _id: 1 }, { $inc: { kul_comments: 1 }, $push: {
    aakhri_comments: { $each: [{ naam, text }], $slice: -2 } } })
}
naya("Zoya", "Badhiya")
naya("Ali", "Aur likho")
db.post.findOne({}, { aakhri_comments: 1, kul_comments: 1 })
db.comment.countDocuments({ post: 1 })
```

### Line by line
- Post kholte hi sab ek hi baar mein: likhne wala, 2 comments, ginti. **Ek read**.
- `$slice: -2` = sirf aakhri 2 andar. Baaki `comment` collection mein.

### Galti mat karna
SQL ki aadat se har cheez alag collection mein mat todo, phir har page par 5 `$lookup`. Aur copy rakhi (naam) to **badalne ka plan** bhi rakho: Riya ne naam badla to sab post mein kaun badlega?

### Yaad rakho
Jo saath khaate ho, saath rakho.

### Practice
Q28.1 School: bachche, class, marks. Andar ya alag? Wajah ke saath.
Q28.2 Chat app ke messages kahan? Kyun?
Q28.3 Riya ne naam badla. Sab posts mein `updateMany` se badlo.
Q28.4 `order` ke items andar kyun theek, `product` ka poora data kyun nahi?
Q28.5 Bucket pattern: ek ghante ki sensor readings ek document mein.

## 29. Aggregation Pipeline: factory ki belt

### Kahani
Factory ki belt: aam aaye → kharaab hate → ras nikla → bottle bhari. Har kadam ek machine. Aggregation = documents belt par, har **stage** kuch karta hai.

### Matlab kya hai

| Stage | SQL mein |
|---|---|
| `$match` | WHERE |
| `$group` | GROUP BY |
| `$project`, `$set` | SELECT |
| `$sort $limit` | ORDER BY, LIMIT |
| `$unwind` | list ko alag-alag rows |
| `$lookup` | LEFT JOIN |
| `$setWindowFields` | OVER |

- `"$rs"` = field ki value (dollar **andar** quote mein).

### Code
```mongo
load("dukaan.js")
db.orders.aggregate([
  { $unwind: "$items" },
  { $set: { kul: { $multiply: ["$items.rs", "$items.kitne"] } } },
  { $group: { _id: "$grahak", kul: { $sum: "$kul" },
              cheezein: { $addToSet: "$items.naam" } } },
  { $set: { cheezein: { $sortArray: { input: "$cheezein", sortBy: 1 } } } },
  { $sort: { kul: -1 } },
])

db.orders.aggregate([
  { $match: { _id: 101 } },
  { $lookup: { from: "saaman", localField: "items.naam",
               foreignField: "naam", as: "abhi" } },
  { $project: { "abhi.naam": 1, "abhi.type": 1 } },
])
```

### Line by line
- `$unwind`: 1 order, 2 item → 2 document.
- `$group` ka `_id` = kis par dher.
- `$lookup` ne doosri collection se milte document list mein laaye.

### Galti mat karna
`$match` **sabse pehle** rakho, tabhi index lagega aur belt par kam maal. `$unwind` ke baad ginti badal jaati hai, order ginne ho to `$addToSet` ya pehle gino. Khaali list wale documents `$unwind` mein gayab: `preserveNullAndEmptyArrays: true`.

### Yaad rakho
Belt: match → unwind → group → sort.

### Practice
Q29.1 Har `type` ki ginti aur ausat daam.
Q29.2 Har mahine ki bikri (`$dateToString`).
Q29.3 Sabse zyada bikne wali cheez.
Q29.4 `$facet`: ek saath kul ginti aur pehle 2 document.
Q29.5 `$setWindowFields` se chalta jod.
Q29.6 Nateeja nayi collection mein (`$merge`). Kab?

## 30. Indexes aur explain

### Kahani
Godaam mein lakhon files. "Riya" wali dhoondhne ke liye har file khologe? Yahan bhi suchi chahiye, B-tree wali.

### Matlab kya hai
- `createIndex({ grahak: 1, kab: -1 })`.
- Kram ka niyam **ESR**: **E**quality (=), phir **S**ort, phir **R**ange (<, >).
- Khaas: `unique`, `partialFilterExpression`, **TTL** (waqt par khud mite), text, `2dsphere` (naksha).
- List par index = har cheez ki alag entry (**multikey**).
- `explain("executionStats")`: `COLLSCAN` bura, `IXSCAN` achha. `totalDocsExamined` ≈ `nReturned` hona chahiye.

### Code
```mongo
const sab = Array.from({ length: 20000 }, (_, n) =>
  ({ user: n % 500, rs: n % 90, n }))
db.log.insertMany(sab).acknowledged
const dekho = (q) => { const e = q.explain("executionStats").executionStats
  return { mile: e.nReturned, dekhe: e.totalDocsExamined } }

dekho(db.log.find({ user: 7 }))
db.log.createIndex({ user: 1, rs: -1 })
dekho(db.log.find({ user: 7 }))
dekho(db.log.find({ user: 7 }, { _id: 0, user: 1, rs: 1 }))
const plan = db.log.find({ user: 7 }).sort({ rs: -1 }).explain()
plan.queryPlanner.winningPlan.inputStage.stage

db.otp.createIndex({ bana: 1 }, { expireAfterSeconds: 300 })
db.log.getIndexes().map((i) => i.name)
```

### Line by line
- Pehle 40 ke liye 20000 dekhe. Baad mein 40 ke liye 40.
- Teesra: 0 document khole! Jawab suchi mein hi tha (**covered**).
- OTP 5 minute baad khud gayab.

### Galti mat karna
`_id` ke alawa koi index **khud nahi banta**. Aur `{ a: 1, b: 1 }` hone par `{ a: 1 }` alag banana bekaar.

### Yaad rakho
ESR: barabar, sort, range.

### Practice
Q30.1 `find({ sheher: "Pune", umar: { $gt: 10 } }).sort({ naam: 1 })` ka index?
Q30.2 Email unique karo aur dobara daalo.
Q30.3 Partial index: sirf `haal: "naya"`.
Q30.4 TTL index kis kaam ka? 3 example. Kya theek second par mitega?
Q30.5 `2dsphere` se paas ki dukaan.

## 31. Jaanch aur Transactions

### Kahani
Godaam mein kuch bhi rakh sakte ho, par guard bhi rakh sakte ho: "file mein naam to hona hi chahiye". Aur do files ek saath badalni ho? **Transaction** yahan bhi hai.

### Matlab kya hai
- `validator: { $jsonSchema: ... }` = darwaze par jaanch.
- **Ek document** ka badlav hamesha atomic. Isliye achhe naksha mein transaction kam lagti hai.
- Kai document: `session.withTransaction(...)`. **Replica set** zaroori.
- `writeConcern: "majority"` = zyada-tar copies ne likh liya tab "ho gaya".

### Code
```mongo
db.createCollection("khaata", { validator: { $jsonSchema: {
  required: ["rs"], properties: { rs: { bsonType: "number", minimum: 0 } },
} } })
db.khaata.insertMany([{ _id: "Riya", rs: 150 }, { _id: "Om", rs: 0 }])

function bhejo(se, ko, rs) {
  const s = db.getMongo().startSession()
  const k = s.getDatabase(db.getName()).khaata
  try {
    s.withTransaction(() => {
      k.updateOne({ _id: ko }, { $inc: { rs } })
      k.updateOne({ _id: se }, { $inc: { rs: -rs } })
    })
    return "gaya"
  } catch (e) { return "ruka: " + e.message } finally { s.endSession() }
}
bhejo("Riya", "Om", 100)
bhejo("Riya", "Om", 100)
db.khaata.find()
```

### Line by line
- Doosri baar: Om ko +100 mil chuka tha, phir Riya ka -50 guard ne roka. **Dono wapas**.
- Transaction ke andar **session wali** collection `k` use ki, `db.khaata` nahi!

### Galti mat karna
Transaction mein session dena bhoole to woh hukum transaction se **bahar** chala, wapas nahi hoga. Sabse aam aur sabse chhupi galti.

### Yaad rakho
Ek document = muft atomic. Kai = session.

### Practice
Q31.1 Validator: naam text zaroori, umar 3-20.
Q31.2 Same paisa bhejna bina transaction, ek document mein kaise?
Q31.3 `matchedCount` 0 ho to transaction rokna kyun zaroori?
Q31.4 `writeConcern: 1` aur `"majority"`: bijli jaane par farak.

## 32. Replica Set aur Sharding

### Kahani
- **Replica set**: 3 dost ke paas same notes. Leader (primary) likhta hai, do copy karte hain. Leader beemar? Vote karke naya leader, kuch second mein.
- **Sharding**: notes itne ki ek bag mein nahi aate. A-H Riya ke paas, I-P Om ke paas...

### Matlab kya hai
- Replica set = **bharosa**. Kam se kam 3 (vote ke liye odd).
- `readPreference: "secondary"` = copy se padho, thoda purana ho sakta hai.
- **Change streams** = "kuch badla to batao", live.
- Shard = **jagah aur bojh** baantna. **Shard key** = kiske hisaab se baantein.
- Achhi shard key: bahut alag values, barabar bikhri, aur query mein aati ho.

### Code
```mongo
rs.status().members.map((m) => m.stateStr)
rs.conf().members.length

const w = db.saaman.watch()
db.saaman.insertOne({ _id: 1, naam: "pen" })
db.saaman.updateOne({ _id: 1 }, { $set: { rs: 10 } })
let e
while ((e = w.tryNext()))
  print(e.operationType, e.fullDocument ?? e.updateDescription.updatedFields)
```

Sharding (bada cluster chahiye):

```mongo norun
sh.shardCollection("dukaan.orders", { grahak_id: "hashed" })
sh.status()
```

### Line by line
- Hamare yahan 1 hi member hai (seekhne ke liye). Asli mein 3.
- `watch()` ko insert aur update dono ki khabar mili.

### Galti mat karna
Shard key `kab` (taareekh) rakhi to aaj ka **saara** likhna ek hi shard par, baaki so rahe hain. Aur shard jaldi mat karo: pehle index, naksha, badi machine. 100 GB tak aksar zaroorat nahi.

### Yaad rakho
Replica = copy. Shard = tukde.

### Practice
Q32.1 3 mein se 2 server gaye. Likh sakte ho? Kyun?
Q32.2 Shard key chuno: chat messages. `_id`, `chat_id`, `kab`?
Q32.3 Failover ke waqt app ko kya karna chahiye?
Q32.4 Change stream ke 2 asli kaam.
Q32.5 CAP theorem: net toota to do mein se kya chunoge?

## Revision Test 5

R5.1 Embed ya reference: user ke pate, user ke orders, tags?
R5.2 `$match` pehle kyun?
R5.3 ESR se index: `find({a: 1, b: {$gt: 5}}).sort({c: 1})`.
R5.4 Aisi 1 galti jo transaction ko chupke se bekaar kar de.
R5.5 Kabhi na rukne wali list andar rakhne ke 2 nuksaan.
R5.6 Replica aur shard ka farak ek line mein.

## Project 5: Blog ka Database

**Goal:** Blog: posts, comments, likes, "trending". Naksha tum socho.

**Kaise dikhega:**

```text
trending: [
  { title: 'Chai ki kahani', score: 7 },
  { title: 'Mera school', score: 2 }
]
Riya ne dobara like kiya: 0 badla
```

(Score = like + comment x 2.)

**Niyam:**

- Post ka page **ek hi read** mein khule: post, likhne wala, aakhri 3 comments, ginti.
- Ek user ek post ko ek hi baar like kare, do click saath aaye tab bhi.
- Trending ek aggregation.
- Har query ka index, `explain` mein `COLLSCAN` na ho.

**Steps:**

1. Sawaal likho: app kya-kya padhegi?
2. Kya andar, kya alag, table banao.
3. `like(post, kaun)` aur `comment(...)` functions.
4. Trending pipeline. 5. Indexes aur explain.

**Extra challenge:** Tag ke hisaab se "is tag ke top 2 post".
