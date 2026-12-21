# Identity papers, second set: passports, ration cards, pensions, caste papers.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_passport(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 40)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        company=S.pick(rng, E.COMPANY),
        fee=rupees(rng.choice([1500, 2000, 3500])),
        file=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([9, 10, 11]), rng.choice([0, 30]), "subah"),
        weeks=small(rng.randrange(2, 10)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_passport = Scenario(
    "passport_renewal", "A passport renewal stuck after the appointment",
    ["documents", "amounts", "times", "digits", "negation", "condition"],
    b_passport,
    [
        L(
            V("{greet}, {name} {g_bol}, पासपोर्ट का नवीनीकरण अटका है।",
              "{greet}, {name} {g_bol}, passport ka naveeneekaran atka hai.",
              "{greet}, this is {name}; a passport renewal is stuck."),
            V("{greet}, मैं {name} {g_bol} {locality} से, फ़ाइल {file} है।",
              "{greet}, main {name} {g_bol} {locality} se, file {file} hai.",
              "{greet}, this is {name} from {locality}; the file is {file}."),
            V("{d1} को {time} की अपॉइंटमेंट पर गया था।",
              "{d1} ko {time} ki appointment par gaya tha.",
              "I went for the {time} appointment on {d1}."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, कुछ नहीं हुआ।",
              "{name} {g_bol}, {weeks} hafte ho gaye, kuch nahin hua.",
              "This is {name}; {weeks} weeks have passed and nothing has happened."),
        ),
        L(
            V("फ़ाइल संख्या {file} है और {fee} जमा हो चुके हैं।",
              "File sankhya {file} hai aur {fee} jama ho chuke hain.",
              "The file number is {file} and {fee} has been paid."),
            V("सारे काग़ज़ {d1} को ही जमा कर दिए थे।",
              "Saare kaagaz {d1} ko hi jama kar diye the.",
              "All the papers were submitted on {d1} itself."),
        ),
        L(
            V("{company} के काम से {d2} को बाहर जाना है।",
              "{company} ke kaam se {d2} ko baahar jaana hai.",
              "I have to travel abroad on {d2} for work for {company}."),
            V("टिकट भी उसी हिसाब से करवा ली है।",
              "Ticket bhi usi hisaab se karva li hai.",
              "The ticket has been booked on that basis too."),
        ),
        OPT(
            V("पुलिस जाँच भी हो चुकी है, वे घर आ चुकी हैं।",
              "Police jaanch bhi ho chuki hai, we ghar aa chuke hain.",
              "The police verification is done; they came to the house."),
            V("उसके बाद से स्थिति एक जैसी दिख रही है।",
              "Uske baad se sthiti ek jaisi dikh rahi hai.",
              "Since then the status has looked the same."),
        ),
        L(
            V("{file} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत है।",
              "{file} mein na koi kaagaz kam hai, na koi jaankaari galat hai.",
              "On {file} no paper is missing and no information is wrong."),
            V("न मेरे ऊपर कोई मामला है, न कोई रोक लगी है।",
              "Na mere oopar koi maamla hai, na koi rok lagi hai.",
              "There is no case against me, and no hold placed."),
        ),
        OPT(
            V("{city} के केंद्र पर फ़ोन किया, कोई नहीं उठाता।",
              "{city} ke kendra par phone kiya, koi nahin uthaata.",
              "I rang the centre in {city} and nobody picks up."),
            V("पोर्टल पर भी वही संदेश दिख रहा है।",
              "Portal par bhi wahi sandesh dikh raha hai.",
              "The portal shows the same message too."),
        ),
        OPT(
            V("अगर कोई काग़ज़ चाहिए, तो {phone} पर बता दीजिए।",
              "Agar koi kaagaz chaahiye, to {phone} par bata dijiye.",
              "If any paper is needed, tell me on {phone}."),
            V("मैं उसी दिन लेकर आ {g_jaunga}।",
              "Main usi din lekar aa {g_jaunga}.",
              "I will bring it the same day."),
        ),
        OPT(
            V("{fee} और लगे तो भी ठीक है, बस काम हो जाए।",
              "{fee} aur lage to bhi theek hai, bas kaam ho jaaye.",
              "Even if {fee} more is payable that is fine, so long as it gets done."),
            V("तेज़ सेवा का विकल्प हो, तो वह भी बता दीजिए।",
              "Tez seva ka vikalp ho, to wah bhi bata dijiye.",
              "If there is a fast-track option, do tell me about it."),
        ),
        L(
            V("अगर {days} दिन में पासपोर्ट नहीं आया, तो यात्रा रद्द करनी पड़ेगी।",
              "Agar {days} din mein passport nahin aaya, to yaatra radd karni padegi.",
              "If the passport does not come within {days} days, the trip will have to be cancelled."),
            V("अगर {d2} से पहले मिल जाए, तो सब ठीक हो जाएगा।",
              "Agar {d2} se pehle mil jaaye, to sab theek ho jaayega.",
              "If it comes before {d2}, everything will be fine."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {file} कहाँ अटकी है।",
              "Kripya {phone} par bata dijiye ki {file} kahaan atki hai.",
              "Please tell me on {phone} where {file} is held up."),
            V("भेजते ही {phone} पर ख़बर कर दीजिए।",
              "Bhejte hi {phone} par khabar kar dijiye.",
              "As soon as it is despatched, let me know on {phone}."),
        ),
    ])


def b_ration(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_F),
        card=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        members=small(rng.choice([4, 5, 6, 7])),
        kilos=small(rng.choice([15, 25, 35])),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_ration = Scenario(
    "ration_card_add", "A name missing from a ration card after a marriage",
    ["documents", "numbers", "places", "digits", "negation", "condition"],
    b_ration,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, राशन कार्ड में नाम जुड़वाना है।",
              "{greet}, {name} {g_bol} {village} se, raashan card mein naam judvaana hai.",
              "{greet}, this is {name} from {village}; I need a name added to a ration card."),
            V("{greet}, मैं {name} {g_bol}, कार्ड संख्या {card} है।",
              "{greet}, main {name} {g_bol}, card sankhya {card} hai.",
              "{greet}, this is {name}; the card number is {card}."),
            V("{d1} को आवेदन दिया था, अब तक नाम नहीं चढ़ा।",
              "{d1} ko aavedan diya tha, ab tak naam nahin chadha.",
              "I applied on {d1} and the name has still not gone on."),
            V("{name} {g_bol}, घर में अब {members} लोग हैं।",
              "{name} {g_bol}, ghar mein ab {members} log hain.",
              "This is {name}; there are now {members} people in the house."),
        ),
        L(
            V("कार्ड संख्या {card} है और उस पर {members} नाम होने चाहिए।",
              "Card sankhya {card} hai aur us par {members} naam hone chaahiye.",
              "The card number is {card} and it should carry {members} names."),
            V("महीने का {kilos} किलो मिलना चाहिए, कम मिल रहा है।",
              "Maheene ka {kilos} kilo milna chaahiye, kam mil raha hai.",
              "{kilos} kilos should come monthly, and less is coming."),
        ),
        L(
            V("मेरी {relation} का नाम जुड़वाना है, शादी के बाद से लंबित है।",
              "Meri {relation} ka naam judvaana hai, shaadi ke baad se lambit hai.",
              "My {relation}'s name has to be added; it has been pending since the marriage."),
            V("उनका आधार और पुराना कार्ड, दोनों लगा {g_chuka} हूँ।",
              "Unka aadhaar aur puraana card, donon laga {g_chuka} hoon.",
              "I have attached both her Aadhaar and the old card."),
        ),
        OPT(
            V("{months} महीने से कम राशन पर घर चला {g_raha} हूँ।",
              "{months} mahine se kam raashan par ghar chala {g_raha} hoon.",
              "For {months} months I have been running the house on short rations."),
            V("बाक़ी बाज़ार से लेना पड़ता है, वह महँगा पड़ता है।",
              "Baaki baazaar se lena padta hai, wah mehnga padta hai.",
              "The rest has to be bought at market rates, which is dear."),
        ),
        L(
            V("{card} पर न कोई नाम दो बार है, न कोई बाहर का है।",
              "{card} par na koi naam do baar hai, na koi baahar ka hai.",
              "On {card} no name appears twice, and nobody from outside is on it."),
            V("न हमने कहीं और कार्ड बनवाया है।",
              "Na humne kahin aur card banvaaya hai.",
              "Nor have we had a card made anywhere else."),
        ),
        OPT(
            V("{village} के दफ़्तर में तीन बार जा {g_chuka} हूँ।",
              "{village} ke daftar mein teen baar ja {g_chuka} hoon.",
              "I have been to the office in {village} three times."),
            V("हर बार कहा जाता है कि {city} से मंज़ूरी आएगी।",
              "Har baar kaha jaata hai ki {city} se manzoori aayegi.",
              "Every time I am told approval will come from {city}."),
        ),
        OPT(
            V("पुराने कार्ड से नाम कट चुका है, वह काग़ज़ भी है।",
              "Puraane card se naam kat chuka hai, wah kaagaz bhi hai.",
              "The name has been removed from the old card, and I have that paper too."),
            V("दोनों तरफ़ का रिकॉर्ड साफ़ है।",
              "Donon taraf ka record saaf hai.",
              "The record on both sides is clear."),
        ),
        OPT(
            V("अगर कोई और काग़ज़ चाहिए, तो {phone} पर बता दीजिए।",
              "Agar koi aur kaagaz chaahiye, to {phone} par bata dijiye.",
              "If any other paper is needed, tell me on {phone}."),
            V("मैं {d2} तक ले आ {g_jaunga}।",
              "Main {d2} tak le aa {g_jaunga}.",
              "I will bring it by {d2}."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं चढ़ा, तो राशन कम ही मिलता रहेगा।",
              "Agar {days} din mein naam nahin chadha, to raashan kam hi milta rahega.",
              "If the name is not added within {days} days, the ration will stay short."),
            V("अगर {members} नाम चढ़ जाएँ, तो {kilos} किलो पूरा मिलने लगेगा।",
              "Agar {members} naam chadh jaayen, to {kilos} kilo poora milne lagega.",
              "If all {members} names go on, the full {kilos} kilos will start coming."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {card} पर कब होगा।",
              "Kripya {phone} par bata dijiye ki {card} par kab hoga.",
              "Please tell me on {phone} when it will be done on {card}."),
            V("नाम चढ़ते ही {phone} पर ख़बर कर दीजिए।",
              "Naam chadhte hi {phone} par khabar kar dijiye.",
              "As soon as the name goes on, let me know on {phone}."),
        ),
    ])


def b_pension(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, bank=S.pick(rng, E.BANK), village=S.pick(rng, E.VILLAGE),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_M),
        amount=rupees(rng.choice([1000, 1500, 2500, 3500])),
        ppo=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        acct=S.numeric_code(rng, 11, [4, 3, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        age=small(rng.randrange(62, 82)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_pension = Scenario(
    "pension_stopped", "An old-age pension stopped over a life certificate",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_pension,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, पेंशन आना बंद हो गई है।",
              "{greet}, {name} {g_bol} {village} se, pension aana band ho gayi hai.",
              "{greet}, this is {name} from {village}; the pension has stopped coming."),
            V("{greet}, मैं {name} {g_bol}, पीपीओ संख्या {ppo} है।",
              "{greet}, main {name} {g_bol}, PPO sankhya {ppo} hai.",
              "{greet}, this is {name}; the PPO number is {ppo}."),
            V("{d1} के बाद से एक भी महीने का पैसा नहीं आया।",
              "{d1} ke baad se ek bhi maheene ka paisa nahin aaya.",
              "Since {d1} not one month's money has come."),
            V("{name} {g_bol}, मेरे {relation} की उम्र {age} साल है।",
              "{name} {g_bol}, mere {relation} ki umar {age} saal hai.",
              "This is {name}; my {relation} is {age} years old."),
        ),
        L(
            V("पीपीओ संख्या {ppo} है और खाता {acct} में आती थी।",
              "PPO sankhya {ppo} hai aur khaata {acct} mein aati thi.",
              "The PPO number is {ppo} and it used to come into account {acct}."),
            V("हर महीने {amount} आते थे, {months} महीने से बंद है।",
              "Har mahine {amount} aate the, {months} mahine se band hai.",
              "{amount} used to come each month; it has stopped for {months} months."),
        ),
        L(
            V("कहा जा रहा है कि जीवन प्रमाणपत्र नहीं मिला।",
              "Kaha ja raha hai ki jeevan pramaanpatra nahin mila.",
              "I am told the life certificate was not received."),
            V("पर वह {d1} से पहले ही जमा करवा दिया था।",
              "Par wah {d1} se pehle hi jama karva diya tha.",
              "But it was submitted before {d1} itself."),
        ),
        OPT(
            V("{bank} की शाखा में जाकर ही जमा किया था।",
              "{bank} ki shaakha mein jaakar hi jama kiya tha.",
              "It was submitted at the {bank} branch in person."),
            V("उसकी रसीद भी मेरे पास है, दिखा {g_sakta}।",
              "Uski raseed bhi mere paas hai, dikha {g_sakta}.",
              "I have the receipt for it too and can show it."),
        ),
        L(
            V("{ppo} पर न कोई शिकायत है, न कोई रोक लगी है।",
              "{ppo} par na koi shikaayat hai, na koi rok lagi hai.",
              "There is no complaint on {ppo}, and no hold placed."),
            V("न खाता बंद हुआ, न कोई जानकारी बदली है।",
              "Na khaata band hua, na koi jaankaari badli hai.",
              "The account has not closed, and no details have changed."),
        ),
        OPT(
            V("{village} से {city} तक आना-जाना मुश्किल है।",
              "{village} se {city} tak aana-jaana mushkil hai.",
              "Travelling from {village} to {city} is difficult."),
            V("{age} साल की उम्र में बार-बार चक्कर नहीं लगा सकते।",
              "{age} saal ki umar mein baar-baar chakkar nahin laga sakte.",
              "At {age} one cannot keep making trips."),
        ),
        OPT(
            V("घर का ख़र्च इसी {amount} पर चलता था।",
              "Ghar ka kharch isi {amount} par chalta tha.",
              "The household ran on this {amount}."),
            V("दवा का ख़र्च भी उसी में से निकलता था।",
              "Dawa ka kharch bhi usi mein se nikalta tha.",
              "The cost of medicines also came out of it."),
        ),
        OPT(
            V("अगर प्रमाणपत्र दोबारा देना हो, तो बता दीजिए।",
              "Agar pramaanpatra dobaara dena ho, to bata dijiye.",
              "If the certificate has to be given again, tell me."),
            V("मैं {d2} तक ले आ {g_jaunga}।",
              "Main {d2} tak le aa {g_jaunga}.",
              "I will bring it by {d2}."),
        ),
        L(
            V("अगर {days} दिन में पेंशन शुरू नहीं हुई, तो घर चलाना मुश्किल हो जाएगा।",
              "Agar {days} din mein pension shuru nahin hui, to ghar chalaana mushkil ho jaayega.",
              "If the pension does not restart within {days} days, running the house will be hard."),
            V("अगर {months} महीने का बकाया भी मिल जाए, तो राहत हो जाएगी।",
              "Agar {months} mahine ka bakaaya bhi mil jaaye, to raahat ho jaayegi.",
              "If the {months} months of arrears also come, it will be a relief."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ppo} पर क्या अड़चन है।",
              "Kripya {phone} par bata dijiye ki {ppo} par kya adchan hai.",
              "Please tell me on {phone} what the obstacle on {ppo} is."),
            V("पैसा आते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa aate hi {phone} par khabar kar dijiye.",
              "As soon as the money comes, let me know on {phone}."),
        ),
    ])


def b_caste(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        school=S.pick(rng, E.SCHOOL), child=S.person(rng),
        fee=rupees(rng.choice([30, 50, 80])),
        app=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_caste = Scenario(
    "caste_certificate", "A certificate needed for a college form",
    ["documents", "amounts", "places", "digits", "negation", "condition"],
    b_caste,
    [
        L(
            V("{greet}, {name} {g_bol} {village} से, जाति प्रमाणपत्र बनवाना है।",
              "{greet}, {name} {g_bol} {village} se, jaati pramaanpatra banvaana hai.",
              "{greet}, this is {name} from {village}; I need a caste certificate made."),
            V("{greet}, मैं {name} {g_bol}, आवेदन {app} की स्थिति पूछनी थी।",
              "{greet}, main {name} {g_bol}, aavedan {app} ki sthiti poochhni thi.",
              "{greet}, this is {name}; I wanted to ask about application {app}."),
            V("{d1} को {fee} भरकर फ़ॉर्म जमा किया था।",
              "{d1} ko {fee} bharkar form jama kiya tha.",
              "I submitted the form on {d1} after paying {fee}."),
            V("{name} {g_bol}, {child} के दाख़िले के लिए चाहिए।",
              "{name} {g_bol}, {child} ke daakhile ke liye chaahiye.",
              "This is {name}; it is needed for {child}'s admission."),
        ),
        L(
            V("आवेदन संख्या {app} है और {fee} उसी दिन जमा हो गए थे।",
              "Aavedan sankhya {app} hai aur {fee} usi din jama ho gaye the.",
              "The application number is {app} and {fee} was paid the same day."),
            V("{weeks} हफ़्ते हो गए, कोई जवाब नहीं आया।",
              "{weeks} hafte ho gaye, koi jawaab nahin aaya.",
              "{weeks} weeks have passed and no answer has come."),
        ),
        L(
            V("{school} में {d2} तक काग़ज़ जमा करने हैं।",
              "{school} mein {d2} tak kaagaz jama karne hain.",
              "The papers have to be submitted at {school} by {d2}."),
            V("उसके बाद सीट किसी और को चली जाएगी।",
              "Uske baad seat kisi aur ko chali jaayegi.",
              "After that the seat will go to somebody else."),
        ),
        OPT(
            V("पिता का प्रमाणपत्र भी लगा {g_chuka} हूँ।",
              "Pita ka pramaanpatra bhi laga {g_chuka} hoon.",
              "I have attached my father's certificate as well."),
            V("उस पर भी यही जाति दर्ज है।",
              "Us par bhi yahi jaati darj hai.",
              "The same caste is recorded on that too."),
        ),
        L(
            V("{app} में न कोई काग़ज़ कम है, न कोई जानकारी ग़लत है।",
              "{app} mein na koi kaagaz kam hai, na koi jaankaari galat hai.",
              "On {app} no paper is missing and no information is wrong."),
            V("हमने कहीं और से कोई प्रमाणपत्र नहीं बनवाया।",
              "Humne kahin aur se koi pramaanpatra nahin banvaaya.",
              "We have not had any certificate made anywhere else."),
        ),
        OPT(
            V("{village} के पटवारी ने रिपोर्ट लगा दी है।",
              "{village} ke patwaari ne report laga di hai.",
              "The patwari of {village} has filed the report."),
            V("तहसील में फ़ाइल कहाँ है, कोई नहीं बताता।",
              "Tehsil mein file kahaan hai, koi nahin bataata.",
              "Where the file is at the tehsil, nobody will say."),
        ),
        OPT(
            V("{city} तक आने-जाने में पूरा दिन लग जाता है।",
              "{city} tak aane-jaane mein poora din lag jaata hai.",
              "Going to {city} and back takes a whole day."),
            V("मज़दूरी का नुक़सान अलग से होता है।",
              "Mazdoori ka nuksaan alag se hota hai.",
              "The loss of a day's wage is on top of that."),
        ),
        OPT(
            V("अगर ऑनलाइन निकल सकता है, तो {phone} पर भेज दीजिए।",
              "Agar online nikal sakta hai, to {phone} par bhej dijiye.",
              "If it can be issued online, send it to {phone}."),
            V("प्रिंट मैं यहीं निकलवा {g_lunga}।",
              "Print main yahin nikalva {g_lunga}.",
              "I will get a print taken here."),
        ),
        L(
            V("अगर {days} दिन में प्रमाणपत्र नहीं बना, तो दाख़िला छूट जाएगा।",
              "Agar {days} din mein pramaanpatra nahin bana, to daakhila chhoot jaayega.",
              "If the certificate is not made within {days} days, the admission will be lost."),
            V("अगर {app} पर कुछ और लगाना है, तो {phone} पर बता दीजिए।",
              "Agar {app} par kuch aur lagaana hai, to {phone} par bata dijiye.",
              "If anything more has to be attached to {app}, tell me on {phone}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {app} कब तक बनेगा।",
              "Kripya {phone} par bata dijiye ki {app} kab tak banega.",
              "Please tell me on {phone} by when {app} will be made."),
            V("बन जाए तो {phone} पर ख़बर कर दीजिए, मैं ले {g_jaunga}।",
              "Ban jaaye to {phone} par khabar kar dijiye, main le {g_jaunga}.",
              "Once it is made, let me know on {phone} and I will collect it."),
        ),
    ])


SCENARIOS = [sc_passport, sc_ration, sc_pension, sc_caste]
