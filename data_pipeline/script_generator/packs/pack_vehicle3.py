# Vehicles, third set: tyre warranty, battery claim, emission certificate, lapsed cover.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_tyre(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        company=S.pick(rng, E.COMPANY),
        price=rupees(rng.choice([4200, 5600, 7200])),
        reg=S.vehicle_reg(rng, st),
        ref=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        km=num(rng.choice([6000, 9000, 12000])),
        months=small(rng.choice([7, 9, 11])),
        days=small(rng.choice([3, 5, 7])), **g)


sc_tyre = Scenario(
    "tyre_warranty", "A tyre that cracked well inside its warranty",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_tyre,
    [
        L(
            V("{greet}, {name} {g_bol}, नया टायर फट गया, वारंटी में है।",
              "{greet}, {name} {g_bol}, naya tyre phat gaya, warranty mein hai.",
              "{greet}, this is {name}; a new tyre has split and it is under warranty."),
            V("{greet}, मैं {name} {g_bol} {city} से, गाड़ी {reg} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, gaadi {reg} meri hai.",
              "{greet}, this is {name} from {city}; vehicle {reg} is mine."),
            V("{d1} को {shop} से {price} का टायर लिया था।",
              "{d1} ko {shop} se {price} ka tyre liya tha.",
              "On {d1} I bought a tyre for {price} from {shop}."),
            V("{name} {g_bol}, {months} महीने में ही किनारे से फट गया।",
              "{name} {g_bol}, {months} maheene mein hi kinaare se phat gaya.",
              "This is {name}; it split at the edge within just {months} months."),
        ),
        L(
            V("बिल संख्या {ref} है और टायर {company} का है।",
              "Bill sankhya {ref} hai aur tyre {company} ka hai.",
              "The bill number is {ref} and the tyre is a {company} one."),
            V("गाड़ी {reg} है और अब तक {km} किलोमीटर चली है।",
              "Gaadi {reg} hai aur ab tak {km} kilometre chali hai.",
              "The vehicle is {reg} and has run {km} kilometres so far."),
        ),
        L(
            V("हवा हर हफ़्ते {g_janchvata} हूँ, कम कभी नहीं रही।",
              "Hawa har hafte {g_janchvata} hoon, kam kabhi nahin rahi.",
              "I get the air checked every week and it was never low."),
            V("{price} का टायर इतनी जल्दी ख़राब नहीं होना चाहिए था।",
              "{price} ka tyre itni jaldi kharaab nahin hona chaahiye tha.",
              "A tyre costing {price} should not have gone bad this soon."),
        ),
        OPT(
            V("{shop} वाले कहते हैं कि गड्ढे से लगी होगी।",
              "{shop} waale kehte hain ki gaddhe se lagi hogi.",
              "The people at {shop} say it must have hit a pothole."),
            V("पर कहीं कट या चोट का निशान नहीं है।",
              "Par kahin cut ya chot ka nishaan nahin hai.",
              "But there is no cut or impact mark anywhere."),
        ),
        L(
            V("न पहिया कभी बदला, न ज़्यादा वज़न ढोया।",
              "Na pahiya kabhi badla, na zyaada wazan dhoya.",
              "The wheel was never swapped, and no extra load was carried."),
            V("{reg} निजी गाड़ी है, काम पर नहीं लगती।",
              "{reg} niji gaadi hai, kaam par nahin lagti.",
              "{reg} is a private vehicle and is not used commercially."),
        ),
        OPT(
            V("बिल और वारंटी कार्ड दोनों मेरे पास हैं।",
              "Bill aur warranty card donon mere paas hain.",
              "I have both the bill and the warranty card."),
            V("{ref} पर तारीख़ साफ़ लिखी है।",
              "{ref} par taareekh saaf likhi hai.",
              "The date is clearly written on {ref}."),
        ),
        OPT(
            V("अगर पूरा पैसा न मिले, तो आधे में नया दे दीजिए।",
              "Agar poora paisa na mile, to aadhe mein naya de dijiye.",
              "If the full amount cannot be given, give a new one at half price."),
            V("इतना मुझे मंज़ूर रहेगा।",
              "Itna mujhe manzoor rahega.",
              "That much will be acceptable to me."),
        ),
        OPT(
            V("अभी स्टेपनी पर गाड़ी चला {g_raha} हूँ।",
              "Abhi stepney par gaadi chala {g_raha} hoon.",
              "Right now I am running the car on the spare."),
            V("दूर जाना ख़तरे का काम है।",
              "Door jaana khatre ka kaam hai.",
              "Going any distance is risky."),
        ),
        L(
            V("अगर {days} दिन में जवाब नहीं मिला, तो मैं कंपनी को लिख {g_dunga}।",
              "Agar {days} din mein jawaab nahin mila, to main company ko likh {g_dunga}.",
              "If no answer comes within {days} days, I will write to the company."),
            V("अगर {d2} को आदमी टायर देख ले, तो बात साफ़ हो जाएगी।",
              "Agar {d2} ko aadmi tyre dekh le, to baat saaf ho jaayegi.",
              "If someone inspects the tyre on {d2}, the matter will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि दावा कहाँ दर्ज करना है।",
              "Kripya {phone} par bata dijiye ki daava kahaan darj karna hai.",
              "Please tell me on {phone} where the claim has to be lodged."),
            V("काग़ज़ की सूची {phone} पर भेज दीजिए।",
              "Kaagaz ki soochi {phone} par bhej dijiye.",
              "Send the list of papers to {phone}."),
        ),
    ])


def b_battery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        company=S.pick(rng, E.COMPANY),
        price=rupees(rng.choice([5200, 6800, 8400])),
        reg=S.vehicle_reg(rng, st),
        card=S.alpha_code(rng, 3, 6, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([10, 13, 16])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_battery = Scenario(
    "battery_claim", "A car battery dying inside the replacement period",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_battery,
    [
        L(
            V("{greet}, {name} {g_bol}, बैटरी समय से पहले बैठ गई।",
              "{greet}, {name} {g_bol}, battery samay se pehle baith gayi.",
              "{greet}, this is {name}; the battery has died before its time."),
            V("{greet}, मैं {name} {g_bol} {city} से, कार्ड {card} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, card {card} mera hai.",
              "{greet}, this is {name} from {city}; card {card} is mine."),
            V("{d1} को {shop} से {price} की बैटरी ली थी।",
              "{d1} ko {shop} se {price} ki battery li thi.",
              "On {d1} I bought a battery for {price} from {shop}."),
            V("{name} {g_bol}, {months} महीने में ही गाड़ी स्टार्ट नहीं हो रही।",
              "{name} {g_bol}, {months} maheene mein hi gaadi start nahin ho rahi.",
              "This is {name}; in just {months} months the car will not start."),
        ),
        L(
            V("कार्ड संख्या {card} है और बैटरी {company} की है।",
              "Card sankhya {card} hai aur battery {company} ki hai.",
              "The card number is {card} and the battery is a {company} one."),
            V("गाड़ी {reg} है, {city} में ही चलती है।",
              "Gaadi {reg} hai, {city} mein hi chalti hai.",
              "The vehicle is {reg} and runs only in {city}."),
        ),
        L(
            V("कार्ड पर पहले दो साल बदली मुफ़्त लिखा है।",
              "Card par pehle do saal badli muft likha hai.",
              "The card says free replacement for the first two years."),
            V("{shop} वाले अब आधा पैसा माँग रहे हैं।",
              "{shop} waale ab aadha paisa maang rahe hain.",
              "The people at {shop} are now asking for half the money."),
        ),
        OPT(
            V("गाड़ी रोज़ चलती है, हफ़्तों खड़ी नहीं रहती।",
              "Gaadi roz chalti hai, hafton khadi nahin rehti.",
              "The car runs daily and does not stand idle for weeks."),
            V("इसलिए बैटरी बैठने की कोई वजह नहीं दिखती।",
              "Isliye battery baithne ki koi wajah nahin dikhti.",
              "So I see no reason for the battery to die."),
        ),
        L(
            V("न कोई अतिरिक्त तार जोड़ा, न संगीत का सामान लगवाया।",
              "Na koi atirikt taar joda, na sangeet ka saamaan lagvaaya.",
              "No extra wiring was added, and no music system was fitted."),
            V("{reg} में सब कंपनी का लगा हुआ है।",
              "{reg} mein sab company ka laga hua hai.",
              "Everything in {reg} is factory-fitted."),
        ),
        OPT(
            V("जाँच की मशीन पर एक ख़ाना ख़राब दिखा था।",
              "Jaanch ki machine par ek khaana kharaab dikha tha.",
              "On the tester one cell showed as bad."),
            V("यह आपके ही आदमी ने बताया था।",
              "Yah aapke hi aadmi ne bataaya tha.",
              "This was told to me by your own man."),
        ),
        OPT(
            V("अगर बदली नहीं हो सकती, तो मरम्मत करवा दीजिए।",
              "Agar badli nahin ho sakti, to marammat karvaa dijiye.",
              "If it cannot be replaced, have it repaired."),
            V("पर पूरा पैसा मुझसे मत माँगिए।",
              "Par poora paisa mujhse mat maangiye.",
              "But do not ask me for the full amount."),
        ),
        OPT(
            V("घर में बुज़ुर्ग को अस्पताल ले जाना पड़ता है।",
              "Ghar mein buzurg ko aspataal le jaana padta hai.",
              "An elderly person at home has to be taken to hospital."),
            V("गाड़ी खड़ी रहने से बहुत दिक़्क़त होती है।",
              "Gaadi khadi rehne se bahut diqqat hoti hai.",
              "The car standing idle causes a lot of trouble."),
        ),
        L(
            V("अगर {days} दिन में बदली नहीं हुई, तो मैं उपभोक्ता मंच जा {g_jaunga}।",
              "Agar {days} din mein badli nahin hui, to main upbhokta manch ja {g_jaunga}.",
              "If it is not replaced within {days} days, I will go to the consumer forum."),
            V("अगर {card} के हिसाब से नई मिल जाए, तो मामला ख़त्म।",
              "Agar {card} ke hisaab se nayi mil jaaye, to maamla khatm.",
              "If a new one comes as per {card}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {d2} को आ {g_sakta} या नहीं।",
              "Kripya {phone} par bata dijiye ki {d2} ko aa {g_sakta} ya nahin.",
              "Please tell me on {phone} whether I can come on {d2}."),
            V("{card} पर क्या तय हुआ, {phone} पर भेज दीजिए।",
              "{card} par kya tay hua, {phone} par bhej dijiye.",
              "Send to {phone} what was decided on {card}."),
        ),
    ])


def b_puc(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        fee=rupees(rng.choice([80, 110, 150])),
        fine=rupees(rng.choice([1000, 2000, 5000])),
        reg=S.vehicle_reg(rng, st),
        cert=S.alpha_code(rng, 2, 8, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([2, 3, 4])), **g)


sc_puc = Scenario(
    "emission_certificate", "An emission certificate issued with a wrong number",
    ["organisations", "amounts", "digits", "dates", "negation", "condition"],
    b_puc,
    [
        L(
            V("{greet}, {name} {g_bol}, प्रदूषण प्रमाणपत्र में नंबर ग़लत छपा है।",
              "{greet}, {name} {g_bol}, pradooshan pramaanpatra mein number galat chhapa hai.",
              "{greet}, this is {name}; the vehicle number on the emission certificate is wrong."),
            V("{greet}, मैं {name} {g_bol} {city} से, प्रमाणपत्र {cert} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, pramaanpatra {cert} mera hai.",
              "{greet}, this is {name} from {city}; certificate {cert} is mine."),
            V("{d1} को {locality} वाले केंद्र पर जाँच करवाई थी।",
              "{d1} ko {locality} waale kendra par jaanch karvaayi thi.",
              "On {d1} I had the test done at the centre in {locality}."),
            V("{name} {g_bol}, {fee} दिए, पर गाड़ी का नंबर ग़लत है।",
              "{name} {g_bol}, {fee} diye, par gaadi ka number galat hai.",
              "This is {name}; I paid {fee}, but the vehicle number is wrong."),
        ),
        L(
            V("प्रमाणपत्र संख्या {cert} है और गाड़ी {reg} है।",
              "Pramaanpatra sankhya {cert} hai aur gaadi {reg} hai.",
              "The certificate number is {cert} and the vehicle is {reg}."),
            V("काग़ज़ पर एक अंक अलग छपा है।",
              "Kaagaz par ek ank alag chhapa hai.",
              "One digit is printed differently on the paper."),
        ),
        L(
            V("पुलिस जाँच में इससे {fine} का चालान कट सकता है।",
              "Police jaanch mein isse {fine} ka chaalaan kat sakta hai.",
              "At a police check this could draw a fine of {fine}."),
            V("इसलिए सुधार करवाना ज़रूरी है।",
              "Isliye sudhaar karvaana zaroori hai.",
              "That is why getting it corrected matters."),
        ),
        OPT(
            V("जाँच के समय गाड़ी वहीं खड़ी थी।",
              "Jaanch ke samay gaadi wahin khadi thi.",
              "The vehicle was standing right there at the time of the test."),
            V("कैमरे में तस्वीर भी ली गई थी।",
              "Camera mein tasveer bhi li gayi thi.",
              "A photograph was also taken on the camera."),
        ),
        L(
            V("न मैंने ग़लत नंबर बोला, न काग़ज़ बदला।",
              "Na maine galat number bola, na kaagaz badla.",
              "I neither said the wrong number nor changed the paper."),
            V("{reg} की पंजीकरण पुस्तिका भी साथ थी।",
              "{reg} ki panjeekaran pustika bhi saath thi.",
              "The registration book for {reg} was with me too."),
        ),
        OPT(
            V("ऑनलाइन रिकॉर्ड में भी वही ग़लत नंबर दिख रहा है।",
              "Online record mein bhi wahi galat number dikh raha hai.",
              "The same wrong number shows in the online record as well."),
            V("इसलिए सिर्फ़ छपाई की ग़लती नहीं है।",
              "Isliye sirf chhapaai ki galti nahin hai.",
              "So it is not just a printing mistake."),
        ),
        OPT(
            V("अगर दोबारा जाँच करवानी पड़े, तो करवा {g_lunga}।",
              "Agar dobaara jaanch karvaani pade, to karvaa {g_lunga}.",
              "If the test has to be redone, I will get it redone."),
            V("पर {fee} दोबारा नहीं देना चाहता।",
              "Par {fee} dobaara nahin dena chaahta.",
              "But I do not want to pay {fee} again."),
        ),
        OPT(
            V("{d2} को गाड़ी लेकर बाहर जाना है।",
              "{d2} ko gaadi lekar baahar jaana hai.",
              "On {d2} I have to take the vehicle out of town."),
            V("उससे पहले काग़ज़ ठीक होना चाहिए।",
              "Usse pehle kaagaz theek hona chaahiye.",
              "The paper must be correct before that."),
        ),
        L(
            V("अगर {days} दिन में सुधार नहीं हुआ, तो मैं परिवहन दफ़्तर में बता {g_dunga}।",
              "Agar {days} din mein sudhaar nahin hua, to main parivahan daftar mein bata {g_dunga}.",
              "If it is not corrected within {days} days, I will report it at the transport office."),
            V("अगर {cert} पर {reg} ठीक चढ़ जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {cert} par {reg} theek chadh jaaye, to mujhe koi shikaayat nahin.",
              "If {reg} is entered correctly on {cert}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब आना है।",
              "Kripya {phone} par bata dijiye ki kab aana hai.",
              "Please tell me on {phone} when to come."),
            V("सुधर जाए तो {phone} पर ख़बर कर दीजिए।",
              "Sudhar jaaye to {phone} par khabar kar dijiye.",
              "Once corrected, let me know on {phone}."),
        ),
    ])


def b_cover(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), insurer=S.pick(rng, E.INSURER),
        premium=rupees(rng.choice([4800, 6400, 8200])),
        reg=S.vehicle_reg(rng, st),
        policy=S.alpha_code(rng, 3, 7, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days_lapse=small(rng.choice([4, 6, 9])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_cover = Scenario(
    "cover_lapse", "A motor policy lapsed by a few days and now reloaded at a higher premium",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_cover,
    [
        L(
            V("{greet}, {name} {g_bol}, गाड़ी का बीमा कुछ दिन के लिए छूट गया।",
              "{greet}, {name} {g_bol}, gaadi ka beema kuch din ke liye chhoot gaya.",
              "{greet}, this is {name}; the vehicle insurance lapsed for a few days."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} meri hai.",
              "{greet}, this is {name} from {city}; policy {policy} is mine."),
            V("{d1} को पॉलिसी ख़त्म हुई, {days_lapse} दिन बाद ध्यान आया।",
              "{d1} ko policy khatm hui, {days_lapse} din baad dhyaan aaya.",
              "The policy ended on {d1} and I noticed {days_lapse} days later."),
            V("{name} {g_bol}, अब {premium} माँगा जा रहा है, पहले कम था।",
              "{name} {g_bol}, ab {premium} maanga ja raha hai, pehle kam tha.",
              "This is {name}; now {premium} is being asked, earlier it was less."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और गाड़ी {reg} है।",
              "Policy sankhya {policy} hai aur gaadi {reg} hai.",
              "The policy number is {policy} and the vehicle is {reg}."),
            V("{insurer} के साथ पाँच साल से हूँ।",
              "{insurer} ke saath paanch saal se hoon.",
              "I have been with {insurer} for five years."),
        ),
        L(
            V("इन {days_lapse} दिन में गाड़ी घर पर ही खड़ी रही।",
              "In {days_lapse} din mein gaadi ghar par hi khadi rahi.",
              "In those {days_lapse} days the vehicle stood at home."),
            V("कोई दुर्घटना या दावा नहीं हुआ।",
              "Koi durghatna ya daava nahin hua.",
              "There was no accident and no claim."),
        ),
        OPT(
            V("नवीनीकरण का संदेश मुझे मिला ही नहीं था।",
              "Naveeneekaran ka sandesh mujhe mila hi nahin tha.",
              "I never received the renewal message."),
            V("पहले हर साल फ़ोन आ जाता था।",
              "Pehle har saal phone aa jaata tha.",
              "Earlier a call used to come every year."),
        ),
        L(
            V("न कोई दावा किया, न कोई चालान हुआ।",
              "Na koi daava kiya, na koi chaalaan hua.",
              "I made no claim and got no challan."),
            V("{reg} पर पिछले साल भी कुछ नहीं था।",
              "{reg} par pichhle saal bhi kuch nahin tha.",
              "There was nothing on {reg} last year either."),
        ),
        OPT(
            V("बिना दावे की छूट मेरी जमा हो चुकी थी।",
              "Bina daave ki chhoot meri jama ho chuki thi.",
              "My no-claim discount had already built up."),
            V("वह अब ख़त्म मत कीजिए।",
              "Wah ab khatm mat kijiye.",
              "Please do not wipe that out now."),
        ),
        OPT(
            V("अगर गाड़ी दिखाना ज़रूरी हो, तो दिखा {g_dunga}।",
              "Agar gaadi dikhaana zaroori ho, to dikha {g_dunga}.",
              "If the vehicle has to be inspected, I will show it."),
            V("उस पर कहीं कोई खरोंच नहीं है।",
              "Us par kahin koi kharonch nahin hai.",
              "There is not a scratch on it anywhere."),
        ),
        OPT(
            V("{d2} को गाड़ी निकालनी है, बिना बीमा नहीं निकाल {g_sakta}।",
              "{d2} ko gaadi nikaalni hai, bina beema nahin nikaal {g_sakta}.",
              "I have to take the vehicle out on {d2}, and cannot without insurance."),
            V("इसलिए जल्दी तय करना है।",
              "Isliye jaldi tay karna hai.",
              "So this has to be settled quickly."),
        ),
        L(
            V("अगर {days} दिन में छूट नहीं लौटी, तो मैं दूसरी कंपनी देख {g_lunga}।",
              "Agar {days} din mein chhoot nahin lauti, to main doosri company dekh {g_lunga}.",
              "If the discount is not restored within {days} days, I will look at another company."),
            V("अगर {premium} थोड़ा कम हो जाए, तो मैं आज ही भर {g_dunga}।",
              "Agar {premium} thoda kam ho jaaye, to main aaj hi bhar {g_dunga}.",
              "If {premium} comes down a little, I will pay it today itself."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki {policy} par kya ho sakta hai.",
              "Please tell me on {phone} what can be done on {policy}."),
            V("नया हिसाब {phone} पर भेज दीजिए।",
              "Naya hisaab {phone} par bhej dijiye.",
              "Send the new figure to {phone}."),
        ),
    ])


SCENARIOS = [sc_tyre, sc_battery, sc_puc, sc_cover]
