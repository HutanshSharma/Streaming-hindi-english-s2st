# Running a small shop, second set: wholesale credit, weighing scale, food licence, signboard.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_wholesale(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        shop=S.pick(rng, E.SHOP),
        due=rupees(rng.choice([42000, 68000, 95000])),
        paid=rupees(rng.choice([20000, 35000, 50000])),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days_credit=small(rng.choice([15, 21, 30])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_wholesale = Scenario(
    "wholesale_credit", "A wholesaler cutting off credit despite part payment",
    ["amounts", "organisations", "numbers", "digits", "negation", "condition"],
    b_wholesale,
    [
        L(
            V("{greet}, {name} {g_bol}, माल उधार देना बंद कर दिया गया।",
              "{greet}, {name} {g_bol}, maal udhaar dena band kar diya gaya.",
              "{greet}, this is {name}; goods on credit have been stopped for me."),
            V("{greet}, मैं {name} {g_bol} {city} से, खाता {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, khaata {ref} mera hai.",
              "{greet}, this is {name} from {city}; account {ref} is mine."),
            V("{d1} को {paid} जमा कर दिया था।",
              "{d1} ko {paid} jama kar diya tha.",
              "On {d1} I had paid in {paid}."),
            V("{name} {g_bol}, {shop} चलाता हूँ, {days_credit} दिन का उधार तय था।",
              "{name} {g_bol}, {shop} chalaata hoon, {days_credit} din ka udhaar tay tha.",
              "This is {name}; I run {shop} and {days_credit} days credit was agreed."),
        ),
        L(
            V("खाता संख्या {ref} है और {company} के साथ है।",
              "Khaata sankhya {ref} hai aur {company} ke saath hai.",
              "The account number is {ref} and it is with {company}."),
            V("बाक़ी {due} है, यह मैं {g_manta} हूँ।",
              "Baaki {due} hai, yah main {g_manta} hoon.",
              "{due} is outstanding, and I accept that."),
        ),
        L(
            V("पिछले दो साल में एक भी चेक नहीं लौटा।",
              "Pichhle do saal mein ek bhi cheque nahin lauta.",
              "In the last two years not one cheque has bounced."),
            V("फिर अचानक माल रोकने की क्या वजह है?",
              "Phir achaanak maal rokne ki kya wajah hai?",
              "So what is the reason for suddenly stopping the goods?"),
        ),
        OPT(
            V("त्योहार का मौसम है, दुकान ख़ाली नहीं रख {g_sakta}।",
              "Tyohaar ka mausam hai, dukaan khaali nahin rakh {g_sakta}.",
              "It is the festival season and I cannot keep the shop empty."),
            V("ग्राहक दूसरी दुकान चले जाएँगे।",
              "Graahak doosri dukaan chale jaayenge.",
              "Customers will go to another shop."),
        ),
        L(
            V("न मैंने कोई ऑर्डर रद्द किया, न माल लौटाया।",
              "Na maine koi order radd kiya, na maal lautaaya.",
              "I neither cancelled any order nor returned goods."),
            V("{ref} पर सारा हिसाब साफ़ दिख जाएगा।",
              "{ref} par saara hisaab saaf dikh jaayega.",
              "The whole account will show clearly on {ref}."),
        ),
        OPT(
            V("आपके आदमी ने {d1} को रसीद भी दी थी।",
              "Aapke aadmi ne {d1} ko raseed bhi di thi.",
              "Your man had also given a receipt on {d1}."),
            V("उस पर {paid} लिखा है।",
              "Us par {paid} likha hai.",
              "{paid} is written on it."),
        ),
        OPT(
            V("अगर पूरा उधार नहीं दे सकते, तो आधा माल दे दीजिए।",
              "Agar poora udhaar nahin de sakte, to aadha maal de dijiye.",
              "If you cannot give full credit, send half the goods."),
            V("बाक़ी का नक़द दे {g_dunga}।",
              "Baaki ka nakad de {g_dunga}.",
              "I will pay cash for the rest."),
        ),
        OPT(
            V("{due} मैं {d2} तक चुका {g_dunga}।",
              "{due} main {d2} tak chuka {g_dunga}.",
              "I will clear {due} by {d2}."),
            V("इसके लिए लिखकर भी दे {g_sakta}।",
              "Iske liye likhkar bhi de {g_sakta}.",
              "I can even give that in writing."),
        ),
        L(
            V("अगर {days} दिन में माल नहीं आया, तो मुझे दूसरा आपूर्तिकर्ता देखना पड़ेगा।",
              "Agar {days} din mein maal nahin aaya, to mujhe doosra aapoortikarta dekhna padega.",
              "If goods do not come within {days} days, I will have to look for another supplier."),
            V("अगर {ref} पर उधार चालू हो जाए, तो सब ठीक रहेगा।",
              "Agar {ref} par udhaar chaalu ho jaaye, to sab theek rahega.",
              "If credit is restored on {ref}, everything will be fine."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki kya tay hua.",
              "Please tell me on {phone} what has been decided."),
            V("गाड़ी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Gaadi bhejne se pehle {phone} par khabar kar dijiye.",
              "Let me know on {phone} before sending the vehicle."),
        ),
    ])


def b_scale(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), dept=S.pick(rng, E.DEPARTMENT),
        shop=S.pick(rng, E.SHOP),
        fee=rupees(rng.choice([300, 500, 800])),
        fine=rupees(rng.choice([2000, 5000, 10000])),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([11, 13, 14])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_scale = Scenario(
    "weighing_scale", "Getting a shop weighing scale stamped before inspection",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_scale,
    [
        L(
            V("{greet}, {name} {g_bol}, तराज़ू की मोहर लगवानी है।",
              "{greet}, {name} {g_bol}, taraazoo ki mohar lagvaani hai.",
              "{greet}, this is {name}; I need the weighing scale stamped."),
            V("{greet}, मैं {name} {g_bol} {city} से, पंजीकरण {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, panjeekaran {ref} mera hai.",
              "{greet}, this is {name} from {city}; registration {ref} is mine."),
            V("{d1} को पिछली मोहर लगी थी, {months} महीने हो गए।",
              "{d1} ko pichhli mohar lagi thi, {months} maheene ho gaye.",
              "The last stamping was on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, {shop} चलाता हूँ, जाँच आने वाली है।",
              "{name} {g_bol}, {shop} chalaata hoon, jaanch aane waali hai.",
              "This is {name}; I run {shop} and an inspection is due."),
        ),
        L(
            V("पंजीकरण संख्या {ref} है और {dept} से जुड़ा है।",
              "Panjeekaran sankhya {ref} hai aur {dept} se juda hai.",
              "The registration number is {ref} and it is with {dept}."),
            V("दुकान {city} में है, इलेक्ट्रॉनिक तराज़ू है।",
              "Dukaan {city} mein hai, electronic taraazoo hai.",
              "The shop is in {city} and the scale is electronic."),
        ),
        L(
            V("शुल्क {fee} बताया गया था।",
              "Shulk {fee} bataaya gaya tha.",
              "The fee was stated as {fee}."),
            V("बिना मोहर पकड़े जाने पर {fine} तक जुर्माना लगता है।",
              "Bina mohar pakde jaane par {fine} tak jurmaana lagta hai.",
              "If caught without the stamp, a fine of up to {fine} applies."),
        ),
        OPT(
            V("तराज़ू ठीक चल रहा है, तोल सही आता है।",
              "Taraazoo theek chal raha hai, tol sahi aata hai.",
              "The scale works fine and the weight comes out right."),
            V("फिर भी काग़ज़ तो चाहिए।",
              "Phir bhi kaagaz to chaahiye.",
              "Even so, the paper is needed."),
        ),
        L(
            V("न मैंने तराज़ू बदला, न उसमें कुछ छेड़ा।",
              "Na maine taraazoo badla, na usmein kuch chheda.",
              "I neither changed the scale nor tampered with it."),
            V("{ref} पर वही पुराना तराज़ू दर्ज है।",
              "{ref} par wahi puraana taraazoo darj hai.",
              "The same old scale is recorded on {ref}."),
        ),
        OPT(
            V("दफ़्तर में एक बार जा {g_chuka} हूँ।",
              "Daftar mein ek baar ja {g_chuka} hoon.",
              "I have been to the office once."),
            V("वहाँ कहा गया कि निरीक्षक आएँगे।",
              "Wahaan kaha gaya ki nireekshak aayenge.",
              "There I was told the inspector will come."),
        ),
        OPT(
            V("अगर मुझे तराज़ू लाना पड़े, तो ले आ {g_jaunga}।",
              "Agar mujhe taraazoo laana pade, to le aa {g_jaunga}.",
              "If I have to bring the scale in, I will bring it."),
            V("दुकान एक दिन बंद रखनी पड़ेगी।",
              "Dukaan ek din band rakhni padegi.",
              "The shop will have to stay shut for a day."),
        ),
        OPT(
            V("{d2} को दुकान पर भीड़ कम रहती है।",
              "{d2} ko dukaan par bheed kam rehti hai.",
              "The shop is less busy on {d2}."),
            V("उस दिन आना ठीक रहेगा।",
              "Us din aana theek rahega.",
              "Coming that day will suit."),
        ),
        L(
            V("अगर {days} दिन में मोहर नहीं लगी, तो जाँच में दिक़्क़त हो जाएगी।",
              "Agar {days} din mein mohar nahin lagi, to jaanch mein diqqat ho jaayegi.",
              "If the stamp is not put within {days} days, there will be trouble at the inspection."),
            V("अगर {fee} जमा करके काम हो जाए, तो मैं आज ही कर {g_dunga}।",
              "Agar {fee} jama karke kaam ho jaaye, to main aaj hi kar {g_dunga}.",
              "If paying {fee} settles it, I will do it today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि निरीक्षक कब आएँगे।",
              "Kripya {phone} par bata dijiye ki nireekshak kab aayenge.",
              "Please tell me on {phone} when the inspector will come."),
            V("तारीख़ तय हो जाए तो {phone} पर भेज दीजिए।",
              "Taareekh tay ho jaaye to {phone} par bhej dijiye.",
              "Once a date is fixed, send it to {phone}."),
        ),
    ])


def b_foodlic(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, city=S.pick(rng, E.CITY), dept=S.pick(rng, E.DEPARTMENT),
        dish=S.pick(rng, E.DISH),
        fee=rupees(rng.choice([2000, 3000, 5000])),
        ref=S.numeric_code(rng, 14, [4, 4, 6], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        years=small(rng.choice([1, 3, 5])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_foodlic = Scenario(
    "food_licence", "A food licence renewal pending with the portal showing nothing",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_foodlic,
    [
        L(
            V("{greet}, {name} {g_bol}, खाद्य लाइसेंस का नवीनीकरण अटका है।",
              "{greet}, {name} {g_bol}, khaady licence ka naveeneekaran atka hai.",
              "{greet}, this is {name}; the food licence renewal is stuck."),
            V("{greet}, मैं {name} {g_bol} {city} से, लाइसेंस {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, licence {ref} mera hai.",
              "{greet}, this is {name} from {city}; licence {ref} is mine."),
            V("{d1} को {fee} देकर {years} साल का आवेदन भरा था।",
              "{d1} ko {fee} dekar {years} saal ka aavedan bhara tha.",
              "On {d1} I paid {fee} and applied for {years} years."),
            V("{name} {g_bol}, पोर्टल पर कोई स्थिति नहीं दिखती।",
              "{name} {g_bol}, portal par koi sthiti nahin dikhti.",
              "This is {name}; no status shows on the portal."),
        ),
        L(
            V("लाइसेंस संख्या {ref} है और {dept} के अधीन है।",
              "Licence sankhya {ref} hai aur {dept} ke adheen hai.",
              "The licence number is {ref} and it comes under {dept}."),
            V("मैं {dish} बनाकर {g_bechta} हूँ, छोटा काम है।",
              "Main {dish} banaakar {g_bechta} hoon, chhota kaam hai.",
              "I make and sell {dish}; it is a small business."),
        ),
        L(
            V("सफ़ाई का काग़ज़ और पानी की जाँच दोनों लगा दिए थे।",
              "Safaai ka kaagaz aur paani ki jaanch donon laga diye the.",
              "I attached both the hygiene paper and the water test."),
            V("फिर भी कोई जवाब नहीं आया।",
              "Phir bhi koi jawaab nahin aaya.",
              "Still no reply has come."),
        ),
        OPT(
            V("पुराना लाइसेंस निकल चुका है।",
              "Puraana licence nikal chuka hai.",
              "The old licence has already expired."),
            V("बिना काग़ज़ के माल सप्लाई नहीं कर {g_sakta}।",
              "Bina kaagaz ke maal supply nahin kar {g_sakta}.",
              "Without the paper I cannot supply goods."),
        ),
        L(
            V("न मैंने पता बदला, न काम का तरीक़ा बदला।",
              "Na maine pata badla, na kaam ka tareeka badla.",
              "I neither changed the address nor the way of working."),
            V("{ref} पर सब पहले जैसा ही है।",
              "{ref} par sab pehle jaisa hi hai.",
              "On {ref} everything is as before."),
        ),
        OPT(
            V("एक होटल को रोज़ माल {g_deta} हूँ।",
              "Ek hotel ko roz maal {g_deta} hoon.",
              "I supply goods to a hotel every day."),
            V("वे काग़ज़ माँग रहे हैं।",
              "Ve kaagaz maang rahe hain.",
              "They are asking for the paper."),
        ),
        OPT(
            V("अगर निरीक्षण बाक़ी है, तो तारीख़ बता दीजिए।",
              "Agar nireekshan baaki hai, to taareekh bata dijiye.",
              "If an inspection is pending, do tell me the date."),
            V("मैं दुकान पर मौजूद रह {g_jaunga}।",
              "Main dukaan par maujood reh {g_jaunga}.",
              "I will be present at the shop."),
        ),
        OPT(
            V("{fee} की रसीद मेरे पास है।",
              "{fee} ki raseed mere paas hai.",
              "I have the receipt for {fee}."),
            V("उसमें {d1} की तारीख़ है।",
              "Usmein {d1} ki taareekh hai.",
              "It carries the date {d1}."),
        ),
        L(
            V("अगर {days} दिन में लाइसेंस नहीं आया, तो काम रुक जाएगा।",
              "Agar {days} din mein licence nahin aaya, to kaam ruk jaayega.",
              "If the licence does not come within {days} days, the work will stop."),
            V("अगर {d2} तक मंज़ूरी मिल जाए, तो सप्लाई चालू रहेगी।",
              "Agar {d2} tak manzoori mil jaaye, to supply chaalu rahegi.",
              "If approval comes by {d2}, the supply will keep going."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} किसके पास है।",
              "Kripya {phone} par bata dijiye ki {ref} kiske paas hai.",
              "Please tell me on {phone} who is holding {ref}."),
            V("मंज़ूरी मिलते ही {phone} पर ख़बर कर दीजिए।",
              "Manzoori milte hi {phone} par khabar kar dijiye.",
              "As soon as approval comes, let me know on {phone}."),
        ),
    ])


def b_signboard(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        company=S.pick(rng, E.COMPANY),
        quote=rupees(rng.choice([6000, 9500, 14000])),
        advance=rupees(rng.choice([2000, 3000, 5000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        feet=small(rng.choice([6, 8, 10])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_signboard = Scenario(
    "shop_signboard", "A shop signboard made with a spelling mistake",
    ["amounts", "numbers", "organisations", "digits", "negation", "self-correction"],
    b_signboard,
    [
        L(
            V("{greet}, {name} {g_bol}, दुकान के बोर्ड में शब्द ग़लत लिखा है।",
              "{greet}, {name} {g_bol}, dukaan ke board mein shabd galat likha hai.",
              "{greet}, this is {name}; a word is spelt wrong on the shop board."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, order {ref} mera hai.",
              "{greet}, this is {name} from {city}; order {ref} is mine."),
            V("{d1} को {feet} फ़ुट का बोर्ड बनवाने को दिया था।",
              "{d1} ko {feet} foot ka board banvaane ko diya tha.",
              "On {d1} I gave an order for a {feet}-foot board."),
            V("{name} {g_bol}, {shop} का नाम ही ग़लत छप गया।",
              "{name} {g_bol}, {shop} ka naam hi galat chhap gaya.",
              "This is {name}; the very name of {shop} has been printed wrong."),
        ),
        L(
            V("ऑर्डर संख्या {ref} है और रक़म {quote} की है।",
              "Order sankhya {ref} hai aur rakam {quote} ki hai.",
              "The order number is {ref} and the amount is {quote}."),
            V("{advance} अग्रिम भी दे {g_chuka} हूँ।",
              "{advance} agrim bhi de {g_chuka} hoon.",
              "I have also paid {advance} as advance."),
        ),
        L(
            V("नाम लिखकर दिया था, काग़ज़ पर।",
              "Naam likhkar diya tha, kaagaz par.",
              "I had given the name in writing, on paper."),
            V("नहीं, सॉरी, संदेश पर भी भेजा था।",
              "Nahin, sorry, sandesh par bhi bheja tha.",
              "No, sorry, I had sent it on a message as well."),
        ),
        OPT(
            V("फ़ोन नंबर भी एक अंक अलग छपा है।",
              "Phone number bhi ek ank alag chhapa hai.",
              "One digit of the phone number is printed differently too."),
            V("उससे ग्राहक को फ़ोन नहीं लगेगा।",
              "Usse graahak ko phone nahin lagega.",
              "Because of that customers will not get through."),
        ),
        L(
            V("न मैंने नाम बदला, न बाद में कुछ कहा।",
              "Na maine naam badla, na baad mein kuch kaha.",
              "I did not change the name, nor say anything later."),
            V("{ref} पर मेरा लिखा हुआ पड़ा है।",
              "{ref} par mera likha hua pada hai.",
              "What I wrote is on file with {ref}."),
        ),
        OPT(
            V("बोर्ड {company} की तरह का ही चाहिए था।",
              "Board {company} ki tarah ka hi chaahiye tha.",
              "The board was meant to be like {company} one."),
            V("रंग और डिज़ाइन ठीक हैं, बस नाम ग़लत है।",
              "Rang aur design theek hain, bas naam galat hai.",
              "The colour and design are fine, only the name is wrong."),
        ),
        OPT(
            V("अगर पूरा बोर्ड दोबारा बनाना पड़े, तो बना दीजिए।",
              "Agar poora board dobaara banaana pade, to bana dijiye.",
              "If the whole board has to be remade, remake it."),
            V("पर मुझसे पैसा दोबारा मत माँगिए।",
              "Par mujhse paisa dobaara mat maangiye.",
              "But do not ask me for the money again."),
        ),
        OPT(
            V("{d2} को दुकान का उद्घाटन रखा था।",
              "{d2} ko dukaan ka udghaatan rakha tha.",
              "The shop opening had been set for {d2}."),
            V("उससे पहले बोर्ड लग जाना चाहिए।",
              "Usse pehle board lag jaana chaahiye.",
              "The board should be up before that."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं {advance} वापस माँग {g_lunga}।",
              "Agar {days} din mein theek nahin hua, to main {advance} waapas maang {g_lunga}.",
              "If it is not corrected within {days} days, I will ask for {advance} back."),
            V("अगर {quote} में ही नया बन जाए, तो बाक़ी पैसा दे {g_dunga}।",
              "Agar {quote} mein hi naya ban jaaye, to baaki paisa de {g_dunga}.",
              "If a new one is made within {quote}, I will pay the balance."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब तक बन जाएगा।",
              "Kripya {phone} par bata dijiye ki kab tak ban jaayega.",
              "Please tell me on {phone} by when it will be ready."),
            V("छपाई से पहले नमूना {phone} पर भेज दीजिए।",
              "Chhapaai se pehle namoona {phone} par bhej dijiye.",
              "Send the proof to {phone} before printing."),
        ),
    ])


SCENARIOS = [sc_wholesale, sc_scale, sc_foodlic, sc_signboard]
