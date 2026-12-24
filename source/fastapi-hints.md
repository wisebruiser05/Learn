Q1.1: Restaurant wali table dekho. Poochho: dikhana hai, naya banana hai, badalna hai ya hatana hai?
Q1.2: Tumhare haath mein kya hai? Data kahan rakha hai? Beech mein sandesh kaun le jaata hai?
Q1.3: Naya function banao jo dictionary de, aur uske upar path wala decorator lagao. Register mein naam khud likh jayega.
Q2.1: Home wale endpoint jaisa hi hai. Path badlo, function ka naam badlo, aur dictionary mein apna naam do.
Q2.2: Function dictionary ki jagah list bhi de sakta hai. FastAPI use bhi JSON bana dega.
Q2.3: Pehle terminal mein server chalu hona chahiye. Phir browser mein docs page kholo aur "Try it out" button dhoondo.
Q3.1: Path mein ghunghrale bracket ke andar naam rakho. Function ke parameter ka naam bilkul wahi ho.
Q3.2: Type hint number wala do, nahi to n text rahega aur guna galat hoga.
Q3.3: Ek path mein do badalne wale hisse ho sakte hain, beech mein slash. Function mein bhi do parameters lo.
Q4.1: n path mein nahi hai, isliye query ban jayega. 1 se 10 tak ka comprehension banao.
Q4.2: Parameter ko default do. Phir naam na bhejne par wahi use hoga.
Q4.3: Bool type ka parameter lo jiska default jhooth ho. Pehle ulta karo, phir pagination ka tukda kaato. Order ulta kiya to jawab alag aayega.
Q5.1: Clerk wali class BaseModel se banao, do fields ke saath. Function ke parameter ka type hint wahi class ho.
Q5.2: Do numbers ke liye bhi model banao. Function mein dot laga kar dono nikalo aur jodo.
Q5.3: Model mein list ke andar text wala type do. Ginti ke liye wahi purana lambai wala function.
Q6.1: Dono fields par Field ka niyam lagao. Text ke liye lambai ka, daam ke liye "se bada" ka. "Se bada" aur "bada ya barabar" mein farak dhyan rakho.
Q6.2: Query ki jagah Path wala niyam lagega. Do hadein do: kam se kam aur zyada se zyada.
Q6.3: Lambai ka niyam Field se ho jayega. Digit wala niyam khud likhna padega, validator se. Check fail ho to ValueError uthao, aur end mein value wapas dena mat bhoolna.
Q7.1: Kapde wale example ka dhaancha lo. Model badlo, dictionary ka naam badlo. Ek book dekhne ke liye path mein id chahiye.
Q7.2: Rang query se aayega aur zaroori nahi hai. Na diya ho to sab do. Diya ho to dictionary ko chhaanto, id bhi saath rakho.
Q7.3: Body mein sirf rang wala chhota model lo. Id se kapda dhoondo aur sirf uska rang badlo, naam ko mat chhedo.
Q8.1: Baantne se pehle dekho ki b 0 hai ya nahi. 0 ho to error uthao, wapas mat do. Code "tumne galat maanga" wala.
Q8.2: Pehle socho galti kiski hai: client ki ya server ki? Phir table mein sabse sahi matlab dhoondo.
Q8.3: Dono mein "mila ya nahi" wala check same hai, use ek helper mein rakho. Hatane ke baad dikhane ko kuch nahi hota, to uska code alag hai.
Q9.1: Do models banao: bahar jaane wala chhota, andar aane wala usse bana hua aur ek field zyada. Decorator ko batao ki bahar kaunsa jaye.
Q9.2: Grade user nahi bhejta, isliye woh sirf bahar wale model mein ho. Function mein marks dekh kar grade nikalo.
Q9.3: Dekho function kya wapas de raha hai. Usme kaunsi cheez hai jo kisi ko nahi dikhni chahiye?
R1.1: Teen niyam: path mein naam likha hai to path. BaseModel hai to body. Baaki sab query.
R1.2: FastAPI upar se neeche dekhta hai. "me" pehle kis path se match ho jayega?
R1.3: Marks par do hadein lagao model mein. Result function mein nikalo. 33 ki had yaad rakho.
R1.4: Query par kam se kam lambai ka niyam lagao, FastAPI khud 422 dega. Ginti ke liye text ko shabdon mein todo.
R1.5: Ek mein guard poochhta hai "tum kaun ho?" Doosre mein kehta hai "pata hai kaun ho, par andar nahi ja sakte".
P1: Kapde wale CRUD se shuru karo, phir niyam jodo. Har endpoint ke baad docs page par try karo. || Do models rakho. Andar aane wale mein naam aur marks, bahar jaane wale mein id aur grade bhi. || Grade user se mat lo, marks se khud nikalo. Isse marks badalne par grade bhi sahi rahega. || Dhoondne wala helper dekho, badlo aur hatao teeno mein kaam aayega. Na mile to wahi 404 de. || Topper wala path id wale path se upar likho, nahi to "topper" ko id samajh liya jayega. || Same naam check karte waqt bade-chhote akshar ek jaise maano. Aur apna hi record badalte waqt khud se takkar mat hone do. || Khaali school mein topper kaun? Is haalat ko bhi sambhalo.
Q10.1: Helper function query mein rang le. Teen sahi rangon mein na ho to error uthaye, warna rang wapas de. Endpoint helper se rang maange.
Q10.2: Helper ka parameter bhi id naam ka ho, FastAPI use path se bhar dega. Na mile to 404. Phir dono endpoints usi helper ko maangein.
Q10.3: Socho: header aur query kaun nikaal kar deta hai? Docs page par kaun dikhta hai? Test mein badalna kisme aasaan hai?
Q11.1: Dekhne wale SQL mein "kahan" wali shart id par lagao, value question mark se do. Ek hi row maango. Kuch na mile to 404.
Q11.2: Badalne wale SQL mein bhi "kahan" wali shart zaroori hai, nahi to sab badal jayenge! Phir dekho kitni lines par asar hua. 0 ho to 404.
Q11.3: Min marks query se lo, default 0. Shart SQL mein lagao, saari rows Python mein laakar nahi. Value question mark se hi do.
Q12.1: Pehle dekho naam pehle se hai ya nahi. Phir naya namak banao, password ka keema banao, aur dono save karo. Jawab mein password mat lautana.
Q12.2: Header se token lo. Use tokens ke register se hata do. Register mein tha hi nahi to 401.
Q12.3: Ek naya helper banao jo pehle wale helper se user maange. Phir naam dekhe. Yahan user pata hai par ijazat nahi, to kaunsa code?
Q13.1: Rukne ka async wala tareeka lo, time wala nahi. Aur socho koi 1 lakh second maang le to? Ek had lagao.
Q13.2: Diary ek list hai. Background tasks ko function aur uski value alag-alag do, bracket laga kar chalana nahi hai.
Q13.3: Poochho: andar intezaar wala shabd (await) hai kya? Ya rukne wala purana tool hai?
Q14.1: Books wali file jaisi nayi file banao, prefix aur tag badlo. Main file mein ise jodna mat bhoolna.
Q14.2: Router banate waqt hi dependencies ki list de sakte ho. Phir har endpoint par alag se likhna nahi padta.
Q14.3: Har kaam ka alag kamra socho: database, models, login, todos, tests. Main file sirf jodne ke liye.
Q15.1: Test client banao, request bhejo, phir do cheezein check karo: status code aur JSON jawab.
Q15.2: Body json naam ke parameter se jaati hai. Galat data ke 2-3 namoone banao: daam 0, daam gayab, daam text. Sab par 422 aana chahiye.
Q15.3: Nakli helper laga reh gaya to agla test kise asli samjhega? "Bina login" wale test ka socho.
R2.1: Helper jo khud aa jaye, ghar ke alag kamre, aur bartan baad mein dhona: teeno kahaniyan yaad karo.
R2.2: Koi apne naam ki jagah SQL likh de to kya hoga? Value dene ka safe tareeka kaunsa nishaan hai?
R2.3: Socho database chori ho gaya. Chor ko kya dikhega? Aur do logon ka password same ho to keema bhi same dikhega kya?
R2.4: Students wali app ka dhaancha lo. Table mein sirf id aur text rakho. Khaali note na aaye, iske liye model mein niyam lagao.
R2.5: Ek test: note jodo, phir list mein dhoondo ki woh hai. Doosra: khaali note bhejo aur 422 ki umeed rakho.
P2: Sabse pehle database aur tables. Phir signup, phir login, phir todos. Har hissa docs page par chala kar aage badho. || Token se user ka id nikalne wala ek helper banao. Har todo endpoint usi se poochhe "kaun hai?" || User ka id kabhi body ya query se mat lo, hamesha token se. Nahi to koi bhi khud ko Aman bata dega. || Har SQL mein do shartein rakho: kaam ka id bhi, aur user ka id bhi. Isse doosre ka kaam milega hi nahi, aur 404 apne aap sahi baithega. || Badalne wale model mein dono cheezein marzi ki hon. Jo nahi bheji, uski purani value rakho. "Nahi bheja" aur "jhooth bheja" mein farak dhyan se dekho. || Same naam se signup ho to database ka "sirf ek" wala niyam error dega. Use pakad kar 409 do. || Test ke liye alag khaali database use karo, taaki asli data na bigde. Do users bana kar zaroor dekho ki ek doosre ka kaam nahi dekh sakta.
