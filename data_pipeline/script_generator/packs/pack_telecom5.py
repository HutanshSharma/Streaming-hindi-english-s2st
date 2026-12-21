# Telecom, fifth set: dongle data, landline shift, caller tune charges, broadband speed.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_dongle(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), telecom=S.pick(rng, E.TELECOM),
        village=S.pick(rng, E.VILLAGE),
        price=rupees(rng.choice([1800, 2400, 3200])),
        plan=rupees(rng.choice([399, 499, 699])),
        number=S.phone(rng, st),
        ref=S.numeric_code(rng, 9, [4, 5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        gb=small(rng.choice([20, 40, 60])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_dongle = Scenario(
    "dongle_data", "A data dongle that barely works where it was sold for",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_dongle,
    [
        L(
            V("{greet}, {name} {g_bol}, डोंगल में इंटरनेट नहीं चल रहा।",
              "{greet}, {name} {g_bol}, dongle mein internet nahin chal raha.",
              "{greet}, this is {name}; the internet on the dongle is not working."),
            V("{greet}, मैं {name} {g_bol} {village} से, नंबर {number} मेरा है।",
              "{greet}, main {name} {g_bol} {village} se, number {number} mera hai.",
              "{greet}, this is {name} from {village}; number {number} is mine."),
            V("{d1} को {price} देकर {telecom} का डोंगल लिया था।",
              "{d1} ko {price} dekar {telecom} ka dongle liya tha.",
              "On {d1} I paid {price} and bought a {telecom} dongle."),
            V("{name} {g_bol}, {plan} का पैक भी डाला, कुछ नहीं चला।",
              "{name} {g_bol}, {plan} ka pack bhi daala, kuch nahin chala.",
              "This is {name}; I also loaded the {plan} pack and nothing worked."),
        ),
        L(
            V("नंबर {number} है और शिकायत {ref} दर्ज है।",
              "Number {number} hai aur shikaayat {ref} darj hai.",
              "The number is {number} and complaint {ref} is registered."),
            V("पैक में {gb} जी बी मिलने चाहिए थे।",
              "Pack mein {gb} jee bee milne chaahiye the.",
              "The pack should have given {gb} GB."),
        ),
        L(
            V("दुकान पर कहा गया था कि {village} में भी चलेगा।",
              "Dukaan par kaha gaya tha ki {village} mein bhi chalega.",
              "At the shop I was told it would work in {village} too."),
            V("वहाँ एक डंडी भी नहीं आती।",
              "Wahaan ek dandi bhi nahin aati.",
              "Not a single bar shows there."),
        ),
        OPT(
            V("बच्चों की ऑनलाइन कक्षा के लिए लिया था।",
              "Bachchon ki online kaksha ke liye liya tha.",
              "I had bought it for the children online classes."),
            V("अब वे कक्षा में बैठ ही नहीं पाते।",
              "Ab ve kaksha mein baith hi nahin paate.",
              "Now they simply cannot attend the class."),
        ),
        L(
            V("न डोंगल गिरा, न पानी लगा।",
              "Na dongle gira, na paani laga.",
              "The dongle was neither dropped nor got wet."),
            V("{number} पर पैक चालू दिख रहा है।",
              "{number} par pack chaalu dikh raha hai.",
              "The pack shows as active on {number}."),
        ),
        OPT(
            V("{city} में ले जाकर देखा, वहाँ थोड़ा चला।",
              "{city} mein le jaakar dekha, wahaan thoda chala.",
              "I took it to {city} and tried it, and there it worked a little."),
            V("इसलिए डोंगल ख़राब नहीं है।",
              "Isliye dongle kharaab nahin hai.",
              "So the dongle itself is not faulty."),
        ),
        OPT(
            V("अगर वहाँ नेटवर्क ही नहीं है, तो साफ़ बता दीजिए।",
              "Agar wahaan network hi nahin hai, to saaf bata dijiye.",
              "If there is simply no network there, say so plainly."),
            V("मैं डोंगल लौटा {g_dunga}।",
              "Main dongle lautaa {g_dunga}.",
              "I will return the dongle."),
        ),
        OPT(
            V("{plan} का पैसा भी बेकार गया।",
              "{plan} ka paisa bhi bekaar gaya.",
              "The {plan} money has also gone to waste."),
            V("एक जी बी भी इस्तेमाल नहीं हुआ।",
              "Ek jee bee bhi istemaal nahin hua.",
              "Not even one GB has been used."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मैं {price} वापस माँग {g_lunga}।",
              "Agar {days} din mein kuch nahin hua, to main {price} waapas maang {g_lunga}.",
              "If nothing happens within {days} days, I will ask for {price} back."),
            V("अगर {ref} पर कोई आदमी देख ले, तो बात साफ़ हो जाएगी।",
              "Agar {ref} par koi aadmi dekh le, to baat saaf ho jaayegi.",
              "If someone looks into {ref}, the matter will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या हुआ।",
              "Kripya {phone} par bata dijiye ki {ref} par kya hua.",
              "Please tell me on {phone} what happened with {ref}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_landshift(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), telecom=S.pick(rng, E.TELECOM),
        locality=S.pick(rng, E.LOCALITY),
        charge=rupees(rng.choice([250, 400, 600])),
        bill=rupees(rng.choice([480, 650, 820])),
        number=S.phone(rng, st),
        ref=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        weeks=small(rng.choice([3, 4, 6])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_landshift = Scenario(
    "landline_shift", "A landline shift to a new address not completed",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_landshift,
    [
        L(
            V("{greet}, {name} {g_bol}, लैंडलाइन नए पते पर नहीं लगी।",
              "{greet}, {name} {g_bol}, landline naye pate par nahin lagi.",
              "{greet}, this is {name}; the landline has not been installed at the new address."),
            V("{greet}, मैं {name} {g_bol} {city} से, नंबर {number} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, number {number} mera hai.",
              "{greet}, this is {name} from {city}; number {number} is mine."),
            V("{d1} को स्थानांतरण के लिए अर्ज़ी दी थी।",
              "{d1} ko sthaanaantaran ke liye arzi di thi.",
              "On {d1} I applied for the shift."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, लाइन चालू नहीं हुई।",
              "{name} {g_bol}, {weeks} hafte ho gaye, line chaalu nahin hui.",
              "This is {name}; {weeks} weeks have passed and the line is not live."),
        ),
        L(
            V("नंबर {number} है और अर्ज़ी {ref} पर लगी है।",
              "Number {number} hai aur arzi {ref} par lagi hai.",
              "The number is {number} and the application is under {ref}."),
            V("नया पता {locality} में है, वहीं लगवाना है।",
              "Naya pata {locality} mein hai, wahin lagvaana hai.",
              "The new address is in {locality} and it has to be installed there."),
        ),
        L(
            V("{charge} का शुल्क भी जमा कर दिया था।",
              "{charge} ka shulk bhi jama kar diya tha.",
              "I had also paid the charge of {charge}."),
            V("फिर भी हर महीने {bill} का बिल आ रहा है।",
              "Phir bhi har maheene {bill} ka bill aa raha hai.",
              "Still a bill of {bill} comes every month."),
        ),
        OPT(
            V("पुराने घर में लाइन काट दी गई है।",
              "Puraane ghar mein line kaat di gayi hai.",
              "The line at the old house has been cut."),
            V("नए में लगी नहीं, बीच में अटक गया।",
              "Naye mein lagi nahin, beech mein atak gaya.",
              "It has not been put in the new one, so it is stuck in between."),
        ),
        L(
            V("न मैंने अर्ज़ी वापस ली, न पता बदला।",
              "Na maine arzi waapas li, na pata badla.",
              "I neither withdrew the application nor changed the address."),
            V("{ref} में वही पता लिखा है।",
              "{ref} mein wahi pata likha hai.",
              "The same address is written in {ref}."),
        ),
        OPT(
            V("घर में बुज़ुर्ग हैं, उन्हें मोबाइल चलाना नहीं आता।",
              "Ghar mein buzurg hain, unhen mobile chalaana nahin aata.",
              "There are elderly people at home who cannot use a mobile."),
            V("लैंडलाइन का ही सहारा था।",
              "Landline ka hi sahaara tha.",
              "The landline was their only support."),
        ),
        OPT(
            V("अगर उस इलाके में लाइन नहीं है, तो बता दीजिए।",
              "Agar us ilaake mein line nahin hai, to bata dijiye.",
              "If there is no line in that area, do tell me."),
            V("मैं कनेक्शन बंद करवा {g_dunga}।",
              "Main connection band karvaa {g_dunga}.",
              "I will have the connection closed."),
        ),
        OPT(
            V("{bill} का बिल बिना सेवा के नहीं बनना चाहिए।",
              "{bill} ka bill bina seva ke nahin banna chaahiye.",
              "A bill of {bill} should not be raised without service."),
            V("वह भी ठीक कर दीजिए।",
              "Wah bhi theek kar dijiye.",
              "Please correct that as well."),
        ),
        L(
            V("अगर {days} दिन में लाइन नहीं लगी, तो मैं शिकायत ऊपर भेज {g_dunga}।",
              "Agar {days} din mein line nahin lagi, to main shikaayat oopar bhej {g_dunga}.",
              "If the line is not installed within {days} days, I will send the complaint higher up."),
            V("अगर {d2} तक चालू हो जाए, तो मैं बिल भर {g_dunga}।",
              "Agar {d2} tak chaalu ho jaaye, to main bill bhar {g_dunga}.",
              "If it goes live by {d2}, I will pay the bill."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि आदमी कब आएगा।",
              "Kripya {phone} par bata dijiye ki aadmi kab aayega.",
              "Please tell me on {phone} when the man will come."),
            V("{ref} की स्थिति {phone} पर भेज दीजिए।",
              "{ref} ki sthiti {phone} par bhej dijiye.",
              "Send the status of {ref} to {phone}."),
        ),
    ])


def b_vas(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), telecom=S.pick(rng, E.TELECOM),
        charge=rupees(rng.choice([35, 49, 99])),
        total=rupees(rng.choice([180, 294, 495])),
        number=S.phone(rng, st),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([3, 5, 6])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_vas = Scenario(
    "extra_service_charge", "A paid service switched on without consent",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_vas,
    [
        L(
            V("{greet}, {name} {g_bol}, बिना पूछे एक सेवा चालू कर दी गई।",
              "{greet}, {name} {g_bol}, bina poochhe ek seva chaalu kar di gayi.",
              "{greet}, this is {name}; a service was switched on without asking me."),
            V("{greet}, मैं {name} {g_bol} {city} से, नंबर {number} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, number {number} mera hai.",
              "{greet}, this is {name} from {city}; number {number} is mine."),
            V("{d1} से हर महीने {charge} कट रहे हैं।",
              "{d1} se har maheene {charge} kat rahe hain.",
              "Since {d1}, {charge} has been deducted every month."),
            V("{name} {g_bol}, {months} महीने में {total} कट चुका है।",
              "{name} {g_bol}, {months} maheene mein {total} kat chuka hai.",
              "This is {name}; {total} has been deducted over {months} months."),
        ),
        L(
            V("नंबर {number} है और शिकायत {ref} दर्ज है।",
              "Number {number} hai aur shikaayat {ref} darj hai.",
              "The number is {number} and complaint {ref} is registered."),
            V("सेवा {telecom} की तरफ़ से चालू हुई है।",
              "Seva {telecom} ki taraf se chaalu hui hai.",
              "The service was switched on by {telecom}."),
        ),
        L(
            V("मैंने कोई संदेश नहीं भेजा, न कोई बटन दबाया।",
              "Maine koi sandesh nahin bheja, na koi button dabaaya.",
              "I sent no message and pressed no button."),
            V("फिर यह सेवा कैसे चालू हुई?",
              "Phir yah seva kaise chaalu hui?",
              "So how did this service get switched on?"),
        ),
        OPT(
            V("बिल में छोटे अक्षरों में लिखा है।",
              "Bill mein chhote aksharon mein likha hai.",
              "It is written in small letters on the bill."),
            V("ध्यान से देखने पर ही पता चला।",
              "Dhyaan se dekhne par hi pata chala.",
              "I noticed it only on looking carefully."),
        ),
        L(
            V("न मुझे पुष्टि का संदेश आया, न फ़ोन।",
              "Na mujhe pushti ka sandesh aaya, na phone.",
              "No confirmation message came to me, nor a call."),
            V("{number} पर कोई अनुमति दर्ज नहीं होगी।",
              "{number} par koi anumati darj nahin hogi.",
              "No consent will be recorded on {number}."),
        ),
        OPT(
            V("पहले भी एक बार ऐसा हुआ था।",
              "Pehle bhi ek baar aisa hua tha.",
              "This had happened once before as well."),
            V("तब सेवा बंद करवा दी थी।",
              "Tab seva band karvaa di thi.",
              "Then I had the service stopped."),
        ),
        OPT(
            V("अगर पूरा {total} न लौटा सकें, तो आधा लौटा दीजिए।",
              "Agar poora {total} na lautaa saken, to aadha lautaa dijiye.",
              "If you cannot return the whole {total}, return half."),
            V("पर सेवा आज ही बंद कर दीजिए।",
              "Par seva aaj hi band kar dijiye.",
              "But stop the service today itself."),
        ),
        OPT(
            V("घर में सब इसी नंबर से बात करते हैं।",
              "Ghar mein sab isi number se baat karte hain.",
              "Everyone at home speaks on this number."),
            V("बैलेंस कम रहने से दिक़्क़त होती है।",
              "Balance kam rehne se diqqat hoti hai.",
              "A low balance causes trouble."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं लौटा, तो मैं नियामक को लिख {g_dunga}।",
              "Agar {days} din mein paisa nahin lauta, to main niyaamak ko likh {g_dunga}.",
              "If the money is not returned within {days} days, I will write to the regulator."),
            V("अगर {ref} पर सेवा बंद हो जाए, तो आधा मामला हल हो जाएगा।",
              "Agar {ref} par seva band ho jaaye, to aadha maamla hal ho jaayega.",
              "If the service is stopped on {ref}, half the matter is solved."),
        ),
        L(
            V("कृपया {phone} पर पुष्टि भेज दीजिए।",
              "Kripya {phone} par pushti bhej dijiye.",
              "Please send the confirmation to {phone}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_speed(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), telecom=S.pick(rng, E.TELECOM),
        apartment=S.pick(rng, E.APARTMENT),
        plan=rupees(rng.choice([799, 999, 1299])),
        number=S.phone(rng, st),
        ref=S.numeric_code(rng, 10, [4, 3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        promised=small(rng.choice([100, 150, 200])),
        actual=small(rng.choice([8, 12, 20])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_speed = Scenario(
    "broadband_speed", "Broadband running at a fraction of the promised speed",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_speed,
    [
        L(
            V("{greet}, {name} {g_bol}, इंटरनेट की रफ़्तार बहुत कम है।",
              "{greet}, {name} {g_bol}, internet ki raftaar bahut kam hai.",
              "{greet}, this is {name}; the internet speed is very low."),
            V("{greet}, मैं {name} {g_bol} {city} से, नंबर {number} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, number {number} mera hai.",
              "{greet}, this is {name} from {city}; number {number} is mine."),
            V("{d1} से लगातार यही हालत है।",
              "{d1} se lagaataar yahi haalat hai.",
              "It has been like this continuously since {d1}."),
            V("{name} {g_bol}, {plan} का पैक है, {promised} मिलना चाहिए।",
              "{name} {g_bol}, {plan} ka pack hai, {promised} milna chaahiye.",
              "This is {name}; the pack is {plan} and {promised} should come."),
        ),
        L(
            V("नंबर {number} है और शिकायत {ref} दर्ज है।",
              "Number {number} hai aur shikaayat {ref} darj hai.",
              "The number is {number} and complaint {ref} is registered."),
            V("कनेक्शन {apartment} में लगा है, {telecom} का है।",
              "Connection {apartment} mein laga hai, {telecom} ka hai.",
              "The connection is in {apartment} and it is from {telecom}."),
        ),
        L(
            V("जाँच करने पर {actual} ही आता है।",
              "Jaanch karne par {actual} hi aata hai.",
              "On testing, only {actual} comes."),
            V("शाम के समय तो वह भी नहीं रहता।",
              "Shaam ke samay to wah bhi nahin rehta.",
              "In the evening even that does not hold."),
        ),
        OPT(
            V("घर से दफ़्तर का काम {g_karta} हूँ।",
              "Ghar se daftar ka kaam {g_karta} hoon.",
              "I do office work from home."),
            V("बैठक के बीच में कट जाता है।",
              "Baithak ke beech mein kat jaata hai.",
              "It drops in the middle of a meeting."),
        ),
        L(
            V("न तार कहीं कटी है, न राउटर पुराना है।",
              "Na taar kahin kati hai, na router puraana hai.",
              "The cable is not cut anywhere and the router is not old."),
            V("{ref} पर आपका आदमी देख {g_chuka} है।",
              "{ref} par aapka aadmi dekh {g_chuka} hai.",
              "Your man has already looked into {ref}."),
        ),
        OPT(
            V("उसने कहा था कि इलाक़े में लोड ज़्यादा है।",
              "Usne kaha tha ki ilaake mein load zyaada hai.",
              "He had said the load in the area is too high."),
            V("यह मेरी ग़लती नहीं है।",
              "Yah meri galti nahin hai.",
              "That is not my fault."),
        ),
        OPT(
            V("अगर {promised} नहीं दे सकते, तो पैक घटा दीजिए।",
              "Agar {promised} nahin de sakte, to pack ghata dijiye.",
              "If you cannot give {promised}, reduce the pack."),
            V("उसी हिसाब से पैसा लीजिए।",
              "Usi hisaab se paisa lijiye.",
              "Charge me accordingly."),
        ),
        OPT(
            V("{plan} पूरा पहले ही दे {g_chuka} हूँ।",
              "{plan} poora pehle hi de {g_chuka} hoon.",
              "I have already paid the full {plan}."),
            V("सेवा उसी के हिसाब से चाहिए।",
              "Seva usi ke hisaab se chaahiye.",
              "I want service to match it."),
        ),
        L(
            V("अगर {days} दिन में रफ़्तार नहीं सुधरी, तो मैं कनेक्शन बदल {g_lunga}।",
              "Agar {days} din mein raftaar nahin sudhri, to main connection badal {g_lunga}.",
              "If the speed does not improve within {days} days, I will change the connection."),
            V("अगर {d2} तक ठीक हो जाए, तो मैं बना रह {g_jaunga}।",
              "Agar {d2} tak theek ho jaaye, to main bana reh {g_jaunga}.",
              "If it is fixed by {d2}, I will stay on."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जा रहा है।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya ja raha hai.",
              "Please tell me on {phone} what is being done on {ref}."),
            V("आदमी भेजने से पहले {phone} पर ख़बर कर दीजिए।",
              "Aadmi bhejne se pehle {phone} par khabar kar dijiye.",
              "Let me know on {phone} before sending a man."),
        ),
    ])


SCENARIOS = [sc_dongle, sc_landshift, sc_vas, sc_speed]
