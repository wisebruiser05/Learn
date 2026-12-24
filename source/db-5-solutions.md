### Q26.1
```mongo
db.kitaab.insertMany([
  { naam: "Godan", lekhak: ["Premchand"] },
  { naam: "Do Dost", lekhak: ["Riya", "Om"], pages: 40 },
  { naam: "Taare", lekhak: ["Zoya"] },
]).acknowledged
db.kitaab.find({ lekhak: "Om" }, { _id: 0 })
```
### Q26.2
```mongo
load("dukaan.js")
db.saaman.find({}, { naam: 1, _id: 0 })
```
### Q26.3
```mongo fail
db.t.insertOne({ _id: 1 })
db.t.insertOne({ _id: 1 })
```
### Q26.4
Collection, document, field, `$lookup` (ya embed karke JOIN ki zaroorat hi khatam).
### Q26.5
```mongo
db.t.insertMany([{ umar: 10 }, { umar: "10" }]).acknowledged
db.t.countDocuments({ umar: 10 })
db.t.countDocuments({ umar: { $type: "string" } })
```
### Q27.1
```mongo
load("dukaan.js")
db.saaman.find({ $or: [{ type: "khana" }, { rs: { $lt: 30 } }] },
  { naam: 1, rs: 1, _id: 0 }).sort({ rs: 1 })
```
### Q27.2
```mongo
load("dukaan.js")
db.orders.countDocuments({ "items.naam": "pen", "items.kitne": 2 })
db.orders.countDocuments({ items: { $elemMatch: { naam: "pen", kitne: 2 } } })
```
Order 101 mein pen 5 hain aur copy 2. Pehli query dhokha kha gayi.
### Q27.3
```mongo
load("dukaan.js")
db.saaman.updateMany({ type: "school" }, { $mul: { rs: 1.1 } }).modifiedCount
db.saaman.findOne({ naam: "copy" }).rs
```
Paise hamesha poore number (paise mein) ya `Decimal128` mein rakho.
### Q27.4
```mongo
load("dukaan.js")
db.orders.updateOne({ _id: 102 },
  { $push: { items: { naam: "chai", rs: 15, kitne: 1 } } }).modifiedCount
db.orders.updateOne({ _id: 102 },
  { $pull: { items: { naam: "chai" } } }).modifiedCount
db.orders.findOne({ _id: 102 }).items.length
```
### Q27.5
```mongo
for (let i = 0; i < 3; i++)
  db.ginti.updateOne({ _id: "2027-01-01" }, { $inc: { n: 1 } },
    { upsert: true })
db.ginti.find()
```
### Q27.6
```mongo
load("dukaan.js")
db.saaman.find({ naam: /sa/i }, { naam: 1, _id: 0 })
```
`/^sa/` index le sakta hai. Beech mein ya `i` ke saath: sab dekhna padta hai.
### Q28.1
Bachcha alag. Class mein bachchon ki id nahi, bachche mein `class_id`. Marks bachche ke andar (saal ke 20-30, hamesha saath dikhte hain). Alag report chahiye to aggregation.
### Q28.2
Alag collection, `chat_id` + `kab` index. Kabhi na rukne wali list, 16 MB ki had, aur sirf aakhri 50 chahiye.
### Q28.3
```mongo
db.post.insertMany([1, 2, 3].map((i) =>
  ({ _id: i, likhne_wala: { id: i % 2, naam: "Riya" } }))).acknowledged
db.post.updateMany({ "likhne_wala.id": 1 },
  { $set: { "likhne_wala.naam": "Riya S" } }).modifiedCount
```
### Q28.4
Items order ka hissa hain, thode hain, aur us waqt ka naam-daam pakka rehna chahiye. Product ka stock aur description badalta rehta hai aur lakhon orders mein saanjha hai.
### Q28.5
```mongo
for (let m = 0; m < 60; m += 20)
  db.sensor.updateOne({ _id: "s1:2027-01-01T10" },
    { $push: { r: { m, c: 20 + m / 20 } }, $inc: { n: 1 },
      $max: { garam: 20 + m / 20 } }, { upsert: true })
db.sensor.findOne()
```
### Q29.1
```mongo
load("dukaan.js")
db.saaman.aggregate([
  { $group: { _id: "$type", n: { $sum: 1 }, ausat: { $avg: "$rs" } } },
  { $sort: { _id: 1 } },
])
```
### Q29.2
```mongo
load("dukaan.js")
db.orders.aggregate([
  { $unwind: "$items" },
  { $group: { _id: { $dateToString: { date: "$kab", format: "%Y-%m" } },
      rs: { $sum: { $multiply: ["$items.rs", "$items.kitne"] } } } },
  { $sort: { _id: 1 } },
])
```
### Q29.3
```mongo
load("dukaan.js")
db.orders.aggregate([
  { $unwind: "$items" },
  { $group: { _id: "$items.naam", kitne: { $sum: "$items.kitne" } } },
  { $sort: { kitne: -1 } }, { $limit: 1 },
])
```
### Q29.4
```mongo
load("dukaan.js")
db.saaman.aggregate([{ $facet: {
  kul: [{ $count: "n" }],
  pehle: [{ $sort: { _id: 1 } }, { $limit: 2 }, { $project: { naam: 1 } }],
} }])
```
### Q29.5
```mongo
db.b.insertMany([{ din: 1, rs: 10 }, { din: 2, rs: 5 }, { din: 3, rs: 7 }]
).acknowledged
db.b.aggregate([
  { $setWindowFields: { sortBy: { din: 1 }, output: { abtak: {
      $sum: "$rs", window: { documents: ["unbounded", "current"] } } } } },
  { $project: { _id: 0 } },
])
```
### Q29.6
```mongo
load("dukaan.js")
db.orders.aggregate([
  { $group: { _id: "$grahak", n: { $sum: 1 } } }, { $merge: "report" }])
db.report.find().sort({ _id: 1 })
```
Bhaari report raat ko banao, din mein bas padho. Materialized view jaisa.
### Q30.1
`{ sheher: 1, naam: 1, umar: 1 }`: Equality, Sort, Range.
### Q30.2
```mongo fail
db.u.createIndex({ email: 1 }, { unique: true })
db.u.insertOne({ _id: 1, email: "r@x.in" })
db.u.insertOne({ _id: 2, email: "r@x.in" })
```
### Q30.3
```mongo
db.kaam.createIndex({ kab: 1 },
  { partialFilterExpression: { haal: "naya" } })
const p = db.kaam.find({ haal: "naya", kab: { $gt: 5 } }).explain()
p.queryPlanner.winningPlan.inputStage.stage
```
Query mein `haal: "naya"` likhna zaroori, tabhi use hoga.
### Q30.4
OTP, session, purane log. Theek second par nahi: safai wala lagbhag har minute aata hai. Isliye padhte waqt bhi waqt jaancho.
### Q30.5
```mongo
db.d.createIndex({ jagah: "2dsphere" })
const p = (x, y) => ({ type: "Point", coordinates: [x, y] })
db.d.insertMany([{ _id: "paas", jagah: p(73.86, 18.52) },
  { _id: "door", jagah: p(72.87, 19.07) }]).acknowledged
db.d.find({ jagah: { $near: { $geometry: p(73.85, 18.52),
  $maxDistance: 5000 } } }, { _id: 1 })
```
Pehle longitude, phir latitude!
### Q31.1
```mongo fail
db.createCollection("b", { validator: { $jsonSchema: { required: ["naam"],
  properties: { naam: { bsonType: "string" },
    umar: { bsonType: "number", minimum: 3, maximum: 20 } } } } })
db.b.insertOne({ _id: 1, naam: "Riya", umar: 10 })
db.b.insertOne({ _id: 2, naam: "Om", umar: 1 })
```
### Q31.2
Shart ko update mein daalo: `updateOne({ _id: "Riya", rs: { $gte: 100 } }, { $inc: { rs: -100 } })`. Ek document surakshit. Do khaaton ke liye transaction hi chahiye.
### Q31.3
"Om" ki jagah "Omm" likha: 0 document mile, **error nahi**. Riya ke paise kat jayenge. 0 ho to khud `throw` karo, sab wapas.
### Q31.4
`1`: sirf primary ne likha. Woh mara to naye leader ke paas nahi, likha gayab. `"majority"`: zyada-tar ke paas hai, naya leader bhi jaanta hai. (Naye MongoDB mein majority default hai.)
### Q32.1
Nahi. Vote ke liye aadhe se zyada chahiye (2/3). Akela server padhne deta hai, likhne nahi. Warna do leader ban sakte the.
### Q32.2
`chat_id` (hashed) ya `{ chat_id: 1, kab: 1 }`: query hamesha ek chat ki hoti hai. `kab`: sab likhna ek shard par. `_id`: ek chat sab shards mein bikhri.
### Q32.3
Kuch second error aayenge. Driver `retryWrites` se ek baar khud koshish karta hai. App bhi thoda ruk kar retry kare, aur kaam aisa ho ki do baar chale to bhi nuksaan na ho.
### Q32.4
Order aaya to email bhejo; data badla to search index ya cache taaza karo.
### Q32.5
**C** (sahi data): jise pakka nahi pata woh mana kar de. **A** (jawab do): purana ho to bhi. Bank C, like ki ginti A. MongoDB default mein C ki taraf.
### R5.1
Pate: andar (thode). Orders: alag (badhte rahenge). Tags: andar.
### R5.2
Kam documents aage, aur index sirf shuruaat mein lagta hai.
### R5.3
`{ a: 1, c: 1, b: 1 }`.
### R5.4
Andar ke hukum ko session na dena.
### R5.5
16 MB ki had, aur har baar poora bhaari document padhna-likhna.
### R5.6
Replica: sabke paas same copy. Shard: sabke paas alag tukda.
### P5
| Kya | Kahan | Kyun |
|---|---|---|
| likhne wala (id, naam) | post ke andar | hamesha dikhta hai |
| aakhri 3 comments, ginti | andar (copy) | ek read |
| saare comments | alag | badhte rehte hain |
| likes | alag, `_id: {post, kaun}` | do baar mumkin hi nahi |

```mongo file=blog.js
function comment(post, kaun, text) {
  db.comments.insertOne({ post, kaun, text, kab: new Date() })
  db.posts.updateOne({ _id: post }, { $inc: { comments: 1, score: 2 },
    $push: { aakhri: { $each: [{ kaun, text }], $slice: -3 } } })
}
function like(post, kaun) {
  try { db.likes.insertOne({ _id: { post, kaun } }) }
  catch (e) { if (e.code === 11000) return 0; throw e }
  return db.posts.updateOne({ _id: post },
    { $inc: { likes: 1, score: 1 } }).modifiedCount
}
```
```mongo
load("blog.js")
db.posts.insertMany([
  { _id: 1, title: "Mera school", tags: ["school"], likes: 0, comments: 0,
    score: 0, likhne_wala: { id: 1, naam: "Om" }, aakhri: [] },
  { _id: 2, title: "Chai ki kahani", tags: ["khana", "school"], likes: 0,
    comments: 0, score: 0, likhne_wala: { id: 2, naam: "Zoya" }, aakhri: [] },
]).acknowledged
db.posts.createIndex({ score: -1 })
db.posts.createIndex({ tags: 1, score: -1 })
db.comments.createIndex({ post: 1, kab: -1 })

comment(1, "Riya", "Mast")
for (const k of ["Riya", "Om", "Ali"]) { like(2, k); }
comment(2, "Riya", "Ek aur!"); comment(2, "Ali", "Wah")
const top = db.posts.aggregate([{ $sort: { score: -1 } }, { $limit: 2 },
  { $project: { _id: 0, title: 1, score: 1 } }]).toArray()
print("trending:", top)
print("Riya ne dobara like kiya:", like(2, "Riya"), "badla")
db.posts.findOne({ _id: 2 })
```
Index use hua? Aur extra:
```mongo
const plan = (q) => JSON.stringify(q.explain().queryPlanner.winningPlan)
plan(db.posts.find().sort({ score: -1 })).includes("COLLSCAN")
plan(db.comments.find({ post: 2 }).sort({ kab: -1 })).includes("COLLSCAN")
db.posts.find({ tags: "school" }, { title: 1, _id: 0 }).sort(
  { score: -1 }).limit(2)
```
Score andar hi rakha, isliye trending turant. Like likhne aur ginti badhane ke beech server mara to ginti 1 peeche reh sakti hai: ya transaction lagao, ya raat ko milaan.
