# Second-hand dealing: used car sale, scrap metal, exchanged phone, old books.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_usedcar(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        price=S.lakh_amount(rng, 2, 6)[0],
        advance=rupees(rng.choice([20000, 35000, 50000])),
        reg=S.vehicle_reg(rng, st),
        ref=S.numeric_code(rng, 7, [3, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        km=num(rng.choice([48000, 62000, 75000])),
        days=small(rng.choice([5, 7, 10])), **g)


sc_usedcar = Scenario(
    "used_car_sale", "A sold car still registered in the seller name",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_usedcar,
    [
        L(
            V("{greet}, {name} {g_bol}, बेची हुई गाड़ी अब तक मेरे नाम है।",
              "{greet}, {name} {g_bol}, bechi hui gaadi ab tak mere naam hai.",
              "{greet}, this is {name}; the car I sold is still in my name."),
            V("{greet}, मैं {name} {g_bol} {city} से, गाड़ी {reg} की बात है।",
              "{greet}, main {name} {g_bol} {city} se, gaadi {reg} ki baat hai.",
              "{greet}, this is {name} from {city}; this is about vehicle {reg}."),
            V("{d1} को {shop} के ज़रिए {price} में बेची थी।",
              "{d1} ko {shop} ke zariye {price} mein bechi thi.",
              "On {d1} I sold it through {shop} for {price}."),
            V("{name} {g_bol}, काग़ज़ और चाबी दोनों सौंप दिए थे।",
              "{name} {g_bol}, kaagaz aur chaabi donon saunp diye the.",
              "This is {name}; I handed over both the papers and the keys."),
        ),
        L(
            V("सौदे की संख्या {ref} है और गाड़ी {reg} है।",
              "Saude ki sankhya {ref} hai aur gaadi {reg} hai.",
              "The deal number is {ref} and the vehicle is {reg}."),
            V("उस समय {km} किलोमीटर चली थी।",
              "Us samay {km} kilometre chali thi.",
              "At that time it had run {km} kilometres."),
        ),
        L(
            V("नाम बदलवाने का काम आपका था।",
              "Naam badalvaane ka kaam aapka tha.",
              "Getting the name transferred was your job."),
            V("अब मेरे पते पर चालान आ रहे हैं।",
              "Ab mere pate par chaalaan aa rahe hain.",
              "Now challans are coming to my address."),
        ),
        OPT(
            V("एक चालान तो दूसरे शहर का है।",
              "Ek chaalaan to doosre shahar ka hai.",
              "One challan is even from another city."),
            V("वहाँ मैं कभी गया ही नहीं।",
              "Wahaan main kabhi gaya hi nahin.",
              "I have never been there."),
        ),
        L(
            V("न मैंने गाड़ी वापस ली, न कोई पैसा बाक़ी रखा।",
              "Na maine gaadi waapas li, na koi paisa baaki rakha.",
              "I neither took the car back nor kept any money pending."),
            V("{advance} के बाद पूरा भुगतान हो चुका था।",
              "{advance} ke baad poora bhugtaan ho chuka tha.",
              "After {advance} the full payment had been made."),
        ),
        OPT(
            V("बीमा भी मेरे नाम ही चल रहा है।",
              "Beema bhi mere naam hi chal raha hai.",
              "The insurance is also running in my name."),
            V("कोई दुर्घटना हो जाए, तो मुसीबत मेरी होगी।",
              "Koi durghatna ho jaaye, to museebat meri hogi.",
              "If there is an accident, the trouble will be mine."),
        ),
        OPT(
            V("अगर मुझे काग़ज़ पर दस्तख़त करने हों, तो बता दीजिए।",
              "Agar mujhe kaagaz par dastakhat karne hon, to bata dijiye.",
              "If I have to sign any paper, do tell me."),
            V("मैं {d2} को आ {g_jaunga}।",
              "Main {d2} ko aa {g_jaunga}.",
              "I will come on {d2}."),
        ),
        OPT(
            V("ख़रीदार का नंबर भी दे दीजिए।",
              "Khareedaar ka number bhi de dijiye.",
              "Please also give me the buyer number."),
            V("मैं ख़ुद बात कर {g_lunga}।",
              "Main khud baat kar {g_lunga}.",
              "I will speak to them myself."),
        ),
        L(
            V("अगर {days} दिन में नाम नहीं बदला, तो मैं परिवहन दफ़्तर में सूचना दे {g_dunga}।",
              "Agar {days} din mein naam nahin badla, to main parivahan daftar mein soochna de {g_dunga}.",
              "If the name is not changed within {days} days, I will report it at the transport office."),
            V("अगर {reg} दूसरे नाम चढ़ जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {reg} doosre naam chadh jaaye, to mujhe koi shikaayat nahin.",
              "If {reg} is transferred to the other name, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what has happened with {ref}."),
            V("काम हो जाए तो {phone} पर काग़ज़ भेज दीजिए।",
              "Kaam ho jaaye to {phone} par kaagaz bhej dijiye.",
              "Once it is done, send the paper to {phone}."),
        ),
    ])


def b_scrap(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([24, 32, 40])),
        paid=rupees(rng.choice([1600, 2400, 3200])),
        due=rupees(rng.choice([400, 700, 1000])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        kg=num(rng.choice([80, 110, 140])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_scrap = Scenario(
    "scrap_sale", "Scrap weighed short and paid below the agreed rate",
    ["amounts", "numbers", "digits", "measurements", "negation", "condition"],
    b_scrap,
    [
        L(
            V("{greet}, {name} {g_bol}, कबाड़ का तोल कम लगाया गया।",
              "{greet}, {name} {g_bol}, kabaad ka tol kam lagaaya gaya.",
              "{greet}, this is {name}; the scrap was weighed short."),
            V("{greet}, मैं {name} {g_bol} {locality} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {locality} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {locality}; slip {ref} is mine."),
            V("{d1} को आपका आदमी घर से सामान ले गया था।",
              "{d1} ko aapka aadmi ghar se saamaan le gaya tha.",
              "On {d1} your man took the material from my house."),
            V("{name} {g_bol}, {kg} किलो था, कम लिखा गया।",
              "{name} {g_bol}, {kg} kilo tha, kam likha gaya.",
              "This is {name}; it was {kg} kilos and less was written down."),
        ),
        L(
            V("पर्ची संख्या {ref} है और भाव {rate} प्रति किलो तय था।",
              "Parchi sankhya {ref} hai aur bhaav {rate} prati kilo tay tha.",
              "The slip number is {ref} and the rate agreed was {rate} a kilo."),
            V("घर {locality} में है, वहीं तोला गया था।",
              "Ghar {locality} mein hai, wahin tola gaya tha.",
              "The house is in {locality} and it was weighed right there."),
        ),
        L(
            V("{paid} दिए गए, जबकि {due} और बनते हैं।",
              "{paid} diye gaye, jabki {due} aur bante hain.",
              "{paid} was given, whereas {due} more is due."),
            V("हिसाब वहीं लगाकर दिखा {g_sakta}।",
              "Hisaab wahin lagaakar dikha {g_sakta}.",
              "I can work out the figures and show them."),
        ),
        OPT(
            V("तराज़ू का काँटा ठीक नहीं बैठ रहा था।",
              "Taraazoo ka kaanta theek nahin baith raha tha.",
              "The needle on the scale was not settling properly."),
            V("मैंने वहीं कहा भी था।",
              "Maine wahin kaha bhi tha.",
              "I had said so right there."),
        ),
        L(
            V("न मैंने सामान में कुछ गीला मिलाया, न कुछ छिपाया।",
              "Na maine saamaan mein kuch geela milaaya, na kuch chhipaaya.",
              "I neither mixed anything wet into the material nor hid anything."),
            V("{kg} किलो पूरा लोहा ही था।",
              "{kg} kilo poora loha hi tha.",
              "All {kg} kilos were iron."),
        ),
        OPT(
            V("पहले भी दो बार आपके यहाँ बेचा था।",
              "Pehle bhi do baar aapke yahaan becha tha.",
              "I have sold to you twice before as well."),
            V("तब हिसाब ठीक रहा था।",
              "Tab hisaab theek raha tha.",
              "Then the accounting was correct."),
        ),
        OPT(
            V("अगर मेरा हिसाब ग़लत है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar mera hisaab galat hai, to kaagaz par dikha dijiye.",
              "If my figures are wrong, show it on paper."),
            V("दिख जाए तो मैं कुछ नहीं कहूँगा।",
              "Dikh jaaye to main kuch nahin kahoonga.",
              "If it is shown, I will say nothing more."),
        ),
        OPT(
            V("{due} छोटी रक़म है, पर बात ईमानदारी की है।",
              "{due} chhoti rakam hai, par baat imaandaari ki hai.",
              "{due} is a small sum, but it is a matter of honesty."),
            V("इसलिए फ़ोन किया।",
              "Isliye phone kiya.",
              "That is why I rang."),
        ),
        L(
            V("अगर {days} दिन में {due} नहीं मिला, तो मैं किसी और को बेच {g_lunga}।",
              "Agar {days} din mein {due} nahin mila, to main kisi aur ko bech {g_lunga}.",
              "If {due} does not come within {days} days, I will sell to someone else."),
            V("अगर {ref} पर हिसाब ठीक हो जाए, तो आगे भी आपसे ही करूँगा।",
              "Agar {ref} par hisaab theek ho jaaye, to aage bhi aapse hi karoonga.",
              "If the account on {ref} is set right, I will keep dealing with you."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब भेज देंगे।",
              "Kripya {phone} par bata dijiye ki kab bhej denge.",
              "Please tell me on {phone} when you will send it."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_exchphone(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        gadget=S.pick(rng, E.GADGET),
        quoted=rupees(rng.choice([7000, 9500, 12000])),
        given=rupees(rng.choice([3500, 5000, 6500])),
        price=rupees(rng.choice([18000, 24000, 32000])),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([2, 3, 5])), **g)


sc_exchphone = Scenario(
    "phone_exchange", "An exchange value cut down at the counter",
    ["amounts", "organisations", "digits", "negation", "self-correction", "condition"],
    b_exchphone,
    [
        L(
            V("{greet}, {name} {g_bol}, पुराने फ़ोन का दाम घटा दिया गया।",
              "{greet}, {name} {g_bol}, puraane phone ka daam ghata diya gaya.",
              "{greet}, this is {name}; the value of my old phone was cut down."),
            V("{greet}, मैं {name} {g_bol} {city} से, बिल {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, bill {ref} mera hai.",
              "{greet}, this is {name} from {city}; bill {ref} is mine."),
            V("{d1} को {shop} पर {gadget} बदलने गया था।",
              "{d1} ko {shop} par {gadget} badalne gaya tha.",
              "On {d1} I went to {shop} to exchange my {gadget}."),
            V("{name} {g_bol}, ऐप पर {quoted} दिखा था, {given} दिए गए।",
              "{name} {g_bol}, app par {quoted} dikha tha, {given} diye gaye.",
              "This is {name}; the app showed {quoted} and {given} was given."),
        ),
        L(
            V("बिल संख्या {ref} है और नया दाम {price} था।",
              "Bill sankhya {ref} hai aur naya daam {price} tha.",
              "The bill number is {ref} and the new one cost {price}."),
            V("पुराना {gadget} ठीक चल रहा था।",
              "Puraana {gadget} theek chal raha tha.",
              "The old {gadget} was working fine."),
        ),
        L(
            V("दुकान वाले ने कहा कि परदे पर खरोंच है।",
              "Dukaan waale ne kaha ki parde par kharonch hai.",
              "The shopkeeper said there was a scratch on the screen."),
            V("नहीं, सॉरी, उसने पहले बैटरी की बात कही थी।",
              "Nahin, sorry, usne pehle battery ki baat kahi thi.",
              "No, sorry, he had first spoken about the battery."),
        ),
        OPT(
            V("ऐप पर मैंने सब सवालों के जवाब सही दिए थे।",
              "App par maine sab sawaalon ke jawaab sahi diye the.",
              "On the app I had answered all the questions correctly."),
            V("उसी हिसाब से {quoted} निकला था।",
              "Usi hisaab se {quoted} nikla tha.",
              "{quoted} came out on that basis."),
        ),
        L(
            V("न परदा टूटा है, न पानी लगा है।",
              "Na parda toota hai, na paani laga hai.",
              "The screen is not cracked and it has not got wet."),
            V("{ref} पर पुराने फ़ोन का ब्योरा लिखा है।",
              "{ref} par puraane phone ka byora likha hai.",
              "The details of the old phone are written on {ref}."),
        ),
        OPT(
            V("वहीं खड़े होकर बहस करने का मन नहीं था।",
              "Wahin khade hokar behas karne ka man nahin tha.",
              "I did not feel like arguing standing there."),
            V("इसलिए सौदा कर लिया।",
              "Isliye sauda kar liya.",
              "So I went through with the deal."),
        ),
        OPT(
            V("अगर पूरा अंतर न दे सकें, तो आधा दे दीजिए।",
              "Agar poora antar na de saken, to aadha de dijiye.",
              "If you cannot give the whole difference, give half."),
            V("इतना भी ठीक रहेगा।",
              "Itna bhi theek rahega.",
              "Even that will be all right."),
        ),
        OPT(
            V("पुराना फ़ोन वापस भी ले {g_lunga}।",
              "Puraana phone waapas bhi le {g_lunga}.",
              "I will even take the old phone back."),
            V("नया लौटा {g_dunga}, अगर वह चल जाए।",
              "Naya lautaa {g_dunga}, agar wah chal jaaye.",
              "I will return the new one, if that works."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं आया, तो मैं कंपनी को लिख {g_dunga}।",
              "Agar {days} din mein jawaab nahin aaya, to main company ko likh {g_dunga}.",
              "If no reply comes within {days} days, I will write to the company."),
            V("अगर {quoted} के हिसाब से हो जाए, तो मामला ख़त्म।",
              "Agar {quoted} ke hisaab se ho jaaye, to maamla khatm.",
              "If it is settled at {quoted}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या तय हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya tay hua.",
              "Please tell me on {phone} what was decided on {ref}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_oldbooks(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        school=S.pick(rng, E.SCHOOL),
        price=rupees(rng.choice([900, 1400, 2000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        books=small(rng.choice([6, 8, 10])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_oldbooks = Scenario(
    "old_textbooks", "A set of second-hand school books arriving incomplete",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_oldbooks,
    [
        L(
            V("{greet}, {name} {g_bol}, पुरानी किताबों का सेट अधूरा आया।",
              "{greet}, {name} {g_bol}, puraani kitaabon ka set adhoora aaya.",
              "{greet}, this is {name}; the set of old books came incomplete."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {shop} से {books} किताबें लीं थीं।",
              "{d1} ko {shop} se {books} kitaaben leen theen.",
              "On {d1} I bought {books} books from {shop}."),
            V("{name} {g_bol}, {price} दिए, दो किताबें कम हैं।",
              "{name} {g_bol}, {price} diye, do kitaaben kam hain.",
              "This is {name}; I paid {price} and two books are missing."),
        ),
        L(
            V("पर्ची संख्या {ref} है और {books} किताबों का हिसाब लिखा है।",
              "Parchi sankhya {ref} hai aur {books} kitaabon ka hisaab likha hai.",
              "The slip number is {ref} and it accounts for {books} books."),
            V("{school} की सूची के हिसाब से लीं थीं।",
              "{school} ki soochi ke hisaab se leen theen.",
              "I bought them according to the {school} list."),
        ),
        L(
            V("गिनकर देखा, थैले में कम ही निकलीं।",
              "Ginkar dekha, thaile mein kam hi nikleen.",
              "I counted them and the bag had fewer."),
            V("गणित और विज्ञान वाली नहीं मिलीं।",
              "Ganit aur vigyaan waali nahin mileen.",
              "The mathematics and science ones were not there."),
        ),
        OPT(
            V("कुछ किताबों के पन्ने भी फटे हैं।",
              "Kuch kitaabon ke panne bhi phate hain.",
              "Some books have torn pages too."),
            V("उसकी शिकायत नहीं है, पुरानी ही लीं थीं।",
              "Uski shikaayat nahin hai, puraani hi leen theen.",
              "I am not complaining about that; I bought them used."),
        ),
        L(
            V("न मैंने थैला रास्ते में खोला, न किसी को दिया।",
              "Na maine thaila raaste mein khola, na kisi ko diya.",
              "I neither opened the bag on the way nor gave it to anyone."),
            V("{ref} पर {books} ही लिखा है।",
              "{ref} par {books} hi likha hai.",
              "{books} is what is written on {ref}."),
        ),
        OPT(
            V("स्कूल में {d2} से कक्षा शुरू हो रही है।",
              "School mein {d2} se kaksha shuru ho rahi hai.",
              "Classes start at the school from {d2}."),
            V("उससे पहले किताबें चाहिए।",
              "Usse pehle kitaaben chaahiye.",
              "The books are needed before that."),
        ),
        OPT(
            V("अगर वे दो किताबें न हों, तो पैसा लौटा दीजिए।",
              "Agar ve do kitaaben na hon, to paisa lautaa dijiye.",
              "If those two books are not available, refund the money."),
            V("मैं कहीं और से ले {g_lunga}।",
              "Main kahin aur se le {g_lunga}.",
              "I will get them somewhere else."),
        ),
        OPT(
            V("दुकान पर भीड़ बहुत थी।",
              "Dukaan par bheed bahut thi.",
              "There was a big crowd at the shop."),
            V("इसीलिए वहीं गिनती नहीं कर {g_paunga}।",
              "Isiliye wahin ginti nahin kar {g_paunga}.",
              "That is why I could not count them there."),
        ),
        L(
            V("अगर {days} दिन में किताबें नहीं मिलीं, तो पढ़ाई पिछड़ जाएगी।",
              "Agar {days} din mein kitaaben nahin mileen, to padhaai pichhad jaayegi.",
              "If the books do not come within {days} days, the studies will fall behind."),
            V("अगर {ref} पर दोनों किताबें मिल जाएँ, तो मामला ख़त्म।",
              "Agar {ref} par donon kitaaben mil jaayen, to maamla khatm.",
              "If both books are given against {ref}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब आ {g_sakta}।",
              "Kripya {phone} par bata dijiye ki kab aa {g_sakta}.",
              "Please tell me on {phone} when I can come."),
            V("किताबें आ जाएँ तो {phone} पर ख़बर कर दीजिए।",
              "Kitaaben aa jaayen to {phone} par khabar kar dijiye.",
              "When the books come in, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_usedcar, sc_scrap, sc_exchphone, sc_oldbooks]
