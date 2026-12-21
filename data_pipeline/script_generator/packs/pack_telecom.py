# Mobile, broadband and landline calls.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, digits, num, small


# --------------------------------------------------------------------------
# A mobile bill far above the plan
# --------------------------------------------------------------------------

def b_mobile_bill(rng):
    name, g, _ = S.gendered(rng)
    plan = rng.choice([399, 499, 599, 699, 799])
    bill = plan * rng.randrange(3, 9) + rng.choice([0, 50, 100])
    d1, d2 = S.two_dates(rng, 5, 20)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        plan=num(plan), bill=num(bill), extra=num(bill - plan),
        d1=d1, d2=d2, phone=S.phone(rng), alt=S.phone(rng),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        days=small(rng.choice([3, 5, 7, 10])),
        gb=small(rng.choice([15, 25, 40, 50])), **g)


sc_mobile_bill = Scenario(
    "mobile_bill", "A mobile bill far above the plan",
    ["telecom", "amounts", "digits", "negation", "condition", "self-correction"],
    b_mobile_bill,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {telecom} के बिल को लेकर शिकायत है।",
              "{greet}, main {name} {g_bol}, {telecom} ke bill ko lekar shikaayat hai.",
              "{greet}, this is {name}; I have a complaint about a bill from {telecom}."),
            V("{greet}, {name} {g_bol} {city} से, मेरा मोबाइल बिल बहुत ज़्यादा आ गया है।",
              "{greet}, {name} {g_bol} {city} se, mera mobile bill bahut zyaada aa gaya hai.",
              "{greet}, this is {name} from {city}; my mobile bill has come in far too high."),
        ),
        L(
            V("मेरा नंबर {phone} है, और प्लान {plan} रुपये महीने का है।",
              "Mera number {phone} hai, aur plan {plan} rupaye mahine ka hai.",
              "My number is {phone}, and the plan is {plan} rupees a month."),
            V("नंबर {phone} पर {plan} वाला प्लान चल रहा है, {gb} जीबी डेटा के साथ।",
              "Number {phone} par {plan} waala plan chal raha hai, {gb} GB data ke saath.",
              "The {plan} plan is running on number {phone}, with {gb} GB of data."),
        ),
        L(
            V("इस बार बिल {bill} का आया है, यानी {extra} ज़्यादा।",
              "Is baar bill {bill} ka aaya hai, yaani {extra} zyaada.",
              "This time the bill has come to {bill}, which is {extra} extra."),
            V("बिल {plan} का होना चाहिए था, सॉरी, {plan} ही बनता है, पर आया {bill}।",
              "Bill {plan} ka hona chaahiye tha, sorry, {plan} hi banta hai, par aaya {bill}.",
              "The bill should have been {plan} — sorry, it works out to {plan} — but {bill} has come."),
        ),
        OPT(
            V("बिल {d1} को जनरेट हुआ है, मैंने ऐप में पूरा देख लिया है।",
              "Bill {d1} ko generate hua hai, maine app mein poora dekh liya hai.",
              "The bill was generated on {d1}; I have looked through it completely in the app."),
            V("{d1} वाले बिल में डेटा चार्ज अलग से जुड़े हैं, जो मेरे प्लान में शामिल हैं।",
              "{d1} waale bill mein data charge alag se jude hain, jo mere plan mein shaamil hain.",
              "In the bill dated {d1}, data charges have been added separately, though they are included in my plan."),
        ),
        L(
            V("मैंने न रोमिंग चालू करवाई, न कोई इंटरनेशनल कॉल की, फिर ये {extra} किस बात के?",
              "Maine na roaming chaalu karvaayi, na koi international call ki, phir ye {extra} kis baat ke?",
              "I neither activated roaming nor made any international call, so what is this {extra} for?"),
            V("न मैंने कोई पैक लिया, न {gb} जीबी से ज़्यादा डेटा चला, फिर {extra} किस बात के?",
              "Na maine koi pack liya, na {gb} GB se zyaada data chala, phir {extra} kis baat ke?",
              "I took no pack and did not use more than {gb} GB of data, so what is the {extra} for?"),
        ),
        OPT(
            V("{d2} को मैंने कस्टमर केयर पर बात की थी, कंप्लेंट नंबर {cno} मिला था।",
              "{d2} ko maine customer care par baat ki thi, complaint number {cno} mila tha.",
              "I spoke to customer care on {d2} and was given complaint number {cno}."),
            V("शिकायत नंबर {cno} पर अभी तक कोई जवाब नहीं आया, {d2} से इंतज़ार कर रहे हैं।",
              "Shikaayat number {cno} par abhi tak koi jawaab nahin aaya, {d2} se intezaar kar rahe hain.",
              "There has been no reply on complaint number {cno}; I have been waiting since {d2}."),
        ),
        OPT(
            V("आपके कॉल सेंटर से बोला गया था कि {extra} माफ़ हो जाएगा, पर हुआ नहीं।",
              "Aapke call centre se bola gaya tha ki {extra} maaf ho jaayega, par hua nahin.",
              "Your call centre said the {extra} would be waived, but that has not happened."),
            V("मेरा दूसरा नंबर {alt} भी इसी अकाउंट में है, उस पर तो बिल ठीक आया है।",
              "Mera doosra number {alt} bhi isi account mein hai, us par to bill theek aaya hai.",
              "My other number, {alt}, is on the same account, and its bill has come correctly."),
        ),
        OPT(
            V("मैं {plan} वाला प्लान ही रखना {g_chahta}, कोई अपग्रेड नहीं चाहिए।",
              "Main {plan} waala plan hi rakhna {g_chahta}, koi upgrade nahin chaahiye.",
              "I want to keep the {plan} plan itself; I do not want any upgrade."),
            V("अगर बिल ठीक नहीं हुआ तो मैं {phone} पोर्ट करवा {g_lunga}।",
              "Agar bill theek nahin hua to main {phone} port karva {g_lunga}.",
              "If the bill is not corrected, I will get {phone} ported out."),
        ),
        L(
            V("अगर {days} दिन में बिल सुधरकर {plan} नहीं हुआ, तो मैं पेमेंट नहीं {g_karunga}।",
              "Agar {days} din mein bill sudharkar {plan} nahin hua, to main payment nahin {g_karunga}.",
              "If the bill is not corrected to {plan} within {days} days, I will not make the payment."),
            V("{days} दिन में {extra} हटाइए, वरना मुझे ट्राई में शिकायत करनी पड़ेगी।",
              "{days} din mein {extra} hataaiye, warna mujhe TRAI mein shikaayat karni padegi.",
              "Please remove the {extra} within {days} days, otherwise I will have to complain to TRAI."),
        ),
        L(
            V("सुधरा हुआ बिल {phone} पर एसएमएस कर दीजिए।",
              "Sudhra hua bill {phone} par SMS kar dijiye.",
              "Please send the corrected bill by SMS to {phone}."),
            V("और प्लीज़ {phone} की आउटगोइंग मत बंद कीजिएगा, मामला सुलझने तक।",
              "Aur please {phone} ki outgoing mat band kijiyega, maamla suljhne tak.",
              "And please do not bar outgoing calls on {phone} until this is sorted out."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A broadband line that has been down for days
# --------------------------------------------------------------------------

def b_broadband(rng):
    name, g, _ = S.gendered(rng)
    plan = rng.choice([699, 799, 999, 1199, 1499])
    down = rng.randrange(3, 16)
    d1, d2 = S.two_dates(rng, 2, 10)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), apt=S.pick(rng, E.APARTMENT),
        plan=num(plan), down=small(down), refund=num(plan * down // 30),
        d1=d1, d2=d2, phone=S.phone(rng),
        cno=S.numeric_code(rng, 9, [3, 3, 3]),
        uid=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        mbps=small(rng.choice([40, 50, 100, 200])),
        tech=S.person(rng, "m"), days=small(rng.choice([2, 3, 5])), **g)


sc_broadband = Scenario(
    "broadband_down", "A broadband connection down for days",
    ["telecom", "dates", "negation", "condition", "self-correction"],
    b_broadband,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {locality} से, मेरा ब्रॉडबैंड बंद पड़ा है।",
              "{greet}, main {name} {g_bol} {locality} se, mera broadband band pada hai.",
              "{greet}, this is {name} from {locality}; my broadband is down."),
            V("{greet}, {name} {g_bol}, {telecom} का कनेक्शन {down} दिन से नहीं चल रहा।",
              "{greet}, {name} {g_bol}, {telecom} ka connection {down} din se nahin chal raha.",
              "{greet}, this is {name}; the {telecom} connection has not been working for {down} days."),
        ),
        L(
            V("यूज़र आईडी {uid} है, और कनेक्शन {apt} में लगा है।",
              "User ID {uid} hai, aur connection {apt} mein laga hai.",
              "The user ID is {uid}, and the connection is installed at {apt}."),
            V("मेरा अकाउंट नंबर {uid} है, पता {apt}, {locality} है।",
              "Mera account number {uid} hai, pata {apt}, {locality} hai.",
              "My account number is {uid}, and the address is {apt}, {locality}."),
        ),
        L(
            V("{d1} से इंटरनेट बिल्कुल नहीं चल रहा, राउटर की लाइट लाल है।",
              "{d1} se internet bilkul nahin chal raha, router ki light laal hai.",
              "The internet has not worked at all since {d1}; the light on the router is red."),
            V("लाइन {d1} को गई थी, नहीं, {d1} की रात से ही बंद है।",
              "Line {d1} ko gayi thi, nahin, {d1} ki raat se hi band hai.",
              "The line went on {d1} — no, it has been down since the night of {d1}."),
        ),
        OPT(
            V("प्लान {plan} महीने का है और {mbps} एमबीपीएस का वादा था।",
              "Plan {plan} mahine ka hai aur {mbps} MBPS ka vaada tha.",
              "The plan is {plan} a month, and {mbps} MBPS was promised."),
            V("मैं {plan} हर महीने भर {g_raha} हूँ, और {down} दिन से स्पीड शून्य है।",
              "Main {plan} har mahine bhar {g_raha} hoon, aur {down} din se speed shoonya hai.",
              "I pay {plan} every month, and for {down} days the speed has been zero."),
        ),
        L(
            V("{d2} को कंप्लेंट दर्ज करवाई थी, नंबर {cno} मिला था।",
              "{d2} ko complaint darj karvaayi thi, number {cno} mila tha.",
              "I registered a complaint on {d2} and was given number {cno}."),
            V("शिकायत नंबर {cno} है, {d2} से खुली पड़ी है।",
              "Shikaayat number {cno} hai, {d2} se khuli padi hai.",
              "The complaint number is {cno}; it has been open since {d2}."),
        ),
        OPT(
            V("टेक्नीशियन {tech} जी एक बार आए थे, पर फ़ाइबर ठीक किए बिना चले गए।",
              "Technician {tech} ji ek baar aaye the, par fibre theek kiye bina chale gaye.",
              "The technician, {tech}, came once, but left without fixing the fibre."),
            V("{tech} जी ने कहा था कि {d2} तक ठीक हो जाएगा, पर कोई दोबारा नहीं आया।",
              "{tech} ji ne kaha tha ki {d2} tak theek ho jaayega, par koi dobaara nahin aaya.",
              "{tech} had said it would be fixed by {d2}, but nobody came back."),
        ),
        OPT(
            V("मैंने राउटर {down} बार बंद करके चालू किया, और केबल भी चेक करवा {g_lunga}।",
              "Maine router {down} baar band karke chaalu kiya, aur cable bhi check karva {g_lunga}.",
              "I have switched the router off and on {down} times, and I will get the cable checked too."),
            V("न बिल बाक़ी है, न कोई पेमेंट रुकी है, {plan} हर बार समय पर जाता है।",
              "Na bill baaki hai, na koi payment ruki hai, {plan} har baar samay par jaata hai.",
              "No bill is pending and no payment is held up; the {plan} goes out on time every time."),
        ),
        OPT(
            V("घर से ऑफ़िस का काम होता है, {down} दिन से सब रुका हुआ है।",
              "Ghar se office ka kaam hota hai, {down} din se sab ruka hua hai.",
              "I work from home, and everything has been held up for {down} days."),
            V("{apt} में और लोगों का भी यही हाल है, पूरी बिल्डिंग परेशान है।",
              "{apt} mein aur logon ka bhi yahi haal hai, poori building pareshaan hai.",
              "Others in {apt} are in the same situation; the whole building is troubled."),
        ),
        L(
            V("अगर {days} दिन में लाइन ठीक नहीं हुई, तो मैं कनेक्शन कटवा {g_dunga}।",
              "Agar {days} din mein line theek nahin hui, to main connection katva {g_dunga}.",
              "If the line is not fixed within {days} days, I will have the connection cancelled."),
            V("{down} दिन का {refund} मेरे बिल से काटिए, और {days} दिन में आदमी भेजिए।",
              "{down} din ka {refund} mere bill se kaatiye, aur {days} din mein aadmi bhejiye.",
              "Deduct {refund} from my bill for the {down} days, and send someone within {days} days."),
        ),
        L(
            V("आदमी भेजने से पहले {phone} पर कॉल करवा दीजिएगा।",
              "Aadmi bhejne se pehle {phone} par call karva dijiyega.",
              "Please have someone call {phone} before sending a technician."),
            V("{cno} पर स्टेटस अपडेट कीजिए और मुझे {phone} पर बता दीजिए।",
              "{cno} par status update kijiye aur mujhe {phone} par bata dijiye.",
              "Please update the status on {cno} and let me know on {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A number port request that keeps getting rejected
# --------------------------------------------------------------------------

def b_port(rng):
    name, g, _ = S.gendered(rng)
    d1, d2 = S.two_dates(rng, 3, 15)
    return dict(
        name=name, old_op=S.pick(rng, E.TELECOM), new_op=S.pick(rng, E.TELECOM),
        city=S.pick(rng, E.CITY), phone=S.phone(rng), alt=S.phone(rng),
        upc=S.alpha_code(rng, 2, 6, [2, 3, 3]), d1=d1, d2=d2,
        due=num(rng.randrange(1, 12) * 100),
        days=small(rng.choice([3, 5, 7])),
        cno=S.numeric_code(rng, 8, [4, 4]),
        shop=S.pick(rng, E.SHOP), **g)


sc_port = Scenario(
    "sim_port", "A mobile number port request that keeps failing",
    ["telecom", "digits", "dates", "negation", "condition", "self-correction"],
    b_port,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, अपना नंबर {old_op} से {new_op} में पोर्ट करवाना है।",
              "{greet}, main {name} {g_bol}, apna number {old_op} se {new_op} mein port karvaana hai.",
              "{greet}, this is {name}; I want to port my number from {old_op} to {new_op}."),
            V("{greet}, {name} {g_bol} {city} से, पोर्ट की रिक्वेस्ट बार-बार रिजेक्ट हो रही है।",
              "{greet}, {name} {g_bol} {city} se, port ki request baar-baar reject ho rahi hai.",
              "{greet}, this is {name} from {city}; my port request keeps getting rejected."),
        ),
        L(
            V("नंबर {phone} है, और यूपीसी कोड {upc} मिला था।",
              "Number {phone} hai, aur UPC code {upc} mila tha.",
              "The number is {phone}, and the UPC code I received was {upc}."),
            V("मेरा नंबर {alt} है, नहीं नहीं, पोर्ट {phone} करवाना है।",
              "Mera number {alt} hai, nahin nahin, port {phone} karvaana hai.",
              "My number is {alt} — no, no, the one to be ported is {phone}."),
        ),
        OPT(
            V("{d1} को मैंने {shop} पर फ़ॉर्म भरा और आधार भी दिया था।",
              "{d1} ko maine {shop} par form bhara aur aadhaar bhi diya tha.",
              "On {d1} I filled in the form at {shop} and gave my Aadhaar as well."),
            V("फ़ॉर्म {d1} को जमा हुआ था, {shop} वालों ने रसीद भी दी थी।",
              "Form {d1} ko jama hua tha, {shop} waalon ne raseed bhi di thi.",
              "The form was submitted on {d1}, and {shop} gave me a receipt too."),
        ),
        L(
            V("{d2} को मैसेज आया कि रिक्वेस्ट रिजेक्ट हो गई, कारण कुछ नहीं लिखा।",
              "{d2} ko message aaya ki request reject ho gayi, kaaran kuch nahin likha.",
              "On {d2} a message came saying the request was rejected, with no reason given."),
            V("दूसरी बार भी {d2} को वही मैसेज आ गया, कोई कारण नहीं बताया।",
              "Doosri baar bhi {d2} ko wahi message aa gaya, koi kaaran nahin bataaya.",
              "The second time too, the same message came on {d2}, with no reason stated."),
        ),
        L(
            V("मेरा कोई बिल बाक़ी नहीं है, पिछला {due} भी {d1} को भर दिया था।",
              "Mera koi bill baaki nahin hai, pichhla {due} bhi {d1} ko bhar diya tha.",
              "I have no bill outstanding; I paid the last {due} on {d1} as well."),
            V("न मेरा नंबर लॉक है, न {due} से ज़्यादा कुछ बकाया है {old_op} में।",
              "Na mera number lock hai, na {due} se zyaada kuch bakaaya hai {old_op} mein.",
              "My number is not locked, and nothing beyond {due} is outstanding with {old_op}."),
        ),
        OPT(
            V("{old_op} वाले कहते हैं कि {new_op} से दिक़्क़त है, और {new_op} आप पर डाल रहे हैं।",
              "{old_op} waale kehte hain ki {new_op} se dikkat hai, aur {new_op} aap par daal rahe hain.",
              "{old_op} says the problem is with {new_op}, and {new_op} puts it on you."),
            V("कंप्लेंट नंबर {cno} भी ले {g_lunga}, पर अभी तक कोई हल नहीं निकला।",
              "Complaint number {cno} bhi le {g_lunga}, par abhi tak koi hal nahin nikla.",
              "I will take complaint number {cno} as well, but so far nothing has been resolved."),
        ),
        OPT(
            V("यूपीसी कोड {upc} की वैलिडिटी निकल जाएगी, फिर दोबारा लेना पड़ेगा।",
              "UPC code {upc} ki validity nikal jaayegi, phir dobaara lena padega.",
              "The validity of UPC code {upc} will expire, and then I will have to get it again."),
            V("ये नंबर {phone} मेरे बैंक और ऑफ़िस दोनों में रजिस्टर्ड है, बदल नहीं {g_sakta}।",
              "Ye number {phone} mere bank aur office dono mein registered hai, badal nahin {g_sakta}.",
              "This number, {phone}, is registered with both my bank and my office, so I cannot change it."),
        ),
        OPT(
            V("{shop} वाले कह रहे हैं कि उनकी तरफ़ से सब ठीक भेजा गया था।",
              "{shop} waale keh rahe hain ki unki taraf se sab theek bheja gaya tha.",
              "{shop} says everything was sent correctly from their side."),
            V("मेरा नाम स्पेलिंग के साथ {name} है, शायद वहीं कुछ ग़लत चढ़ा हो।",
              "Mera naam spelling ke saath {name} hai, shaayad wahin kuch galat chadha ho.",
              "My name with the spelling is {name}; perhaps something was entered wrongly there."),
        ),
        L(
            V("अगर {days} दिन में {upc} पर पोर्ट नहीं हुआ, तो मैं ट्राई में शिकायत {g_karunga}।",
              "Agar {days} din mein {upc} par port nahin hua, to main TRAI mein shikaayat {g_karunga}.",
              "If the port on {upc} does not go through within {days} days, I will complain to TRAI."),
            V("{days} दिन में कारण लिखित में {phone} पर दीजिए, वरना मैं आगे शिकायत करने {g_jaunga}।",
              "{days} din mein kaaran likhit mein {phone} par dijiye, warna main aage shikaayat karne {g_jaunga}.",
              "Please send the reason in writing to {phone} within {days} days, otherwise I will take the complaint further."),
        ),
        L(
            V("कृपया {phone} पर मुझे स्टेटस बता दीजिए, या {alt} पर कॉल कर लीजिए।",
              "Kripya {phone} par mujhe status bata dijiye, ya {alt} par call kar lijiye.",
              "Please tell me the status on {phone}, or call me on {alt}."),
            V("और कृपया {phone} की सर्विस चालू रखिएगा, पोर्ट होने तक।",
              "Aur kripya {phone} ki service chaalu rakhiyega, port hone tak.",
              "And please keep the service on {phone} running until the port goes through."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A recharge that went to the wrong number
# --------------------------------------------------------------------------

def b_recharge(rng):
    name, g, _ = S.gendered(rng)
    amt = rng.choice([199, 239, 299, 399, 479, 599, 719])
    d1 = S.a_date(rng)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        amt=num(amt), phone=S.phone(rng), wrong_no=S.phone(rng),
        d1=d1, time=clock(rng.choice([8, 9, 10, 6, 7]),
                          rng.choice([0, 15, 30]),
                          rng.choice(["subah", "shaam", None])),
        ref=S.numeric_code(rng, 12, [4, 4, 4]),
        bank=S.pick(rng, E.BANK), days=small(rng.choice([2, 3, 5, 7])),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]), **g)


sc_recharge = Scenario(
    "wrong_recharge", "A recharge that went to the wrong number",
    ["telecom", "digits", "amounts", "negation", "condition", "self-correction"],
    b_recharge,
    [
        L(
            V("{greet}, मैं {name} {g_bol} {city} से, रिचार्ज ग़लत नंबर पर चला गया है।",
              "{greet}, main {name} {g_bol} {city} se, recharge galat number par chala gaya hai.",
              "{greet}, this is {name} from {city}; a recharge has gone to the wrong number."),
            V("{greet}, {name} {g_bol}, {telecom} के रिचार्ज में गड़बड़ हो गई है।",
              "{greet}, {name} {g_bol}, {telecom} ke recharge mein gadbad ho gayi hai.",
              "{greet}, this is {name}; something has gone wrong with a {telecom} recharge."),
        ),
        L(
            V("{d1} को {time} मैंने {amt} का रिचार्ज किया था।",
              "{d1} ko {time} maine {amt} ka recharge kiya tha.",
              "On {d1} at {time} I did a recharge of {amt}."),
            V("रिचार्ज {amt} का था और {d1} को {bank} के ऐप से किया था।",
              "Recharge {amt} ka tha aur {d1} ko {bank} ke app se kiya tha.",
              "The recharge was for {amt} and I did it on {d1} through the {bank} app."),
        ),
        L(
            V("पैसा {wrong_no} पर चला गया, जबकि करना {phone} पर था।",
              "Paisa {wrong_no} par chala gaya, jabki karna {phone} par tha.",
              "The money went to {wrong_no}, whereas it was meant for {phone}."),
            V("मैंने नंबर {wrong_no} डाल दिया, सॉरी, रिचार्ज {phone} पर होना था।",
              "Maine number {wrong_no} daal diya, sorry, recharge {phone} par hona tha.",
              "I entered the number {wrong_no} — sorry, the recharge was supposed to go to {phone}."),
        ),
        OPT(
            V("ट्रांज़ैक्शन नंबर {ref} है, मैसेज अभी भी मेरे फ़ोन में है।",
              "Transaction number {ref} hai, message abhi bhi mere phone mein hai.",
              "The transaction number is {ref}; the message is still on my phone."),
            V("रेफ़रेंस {ref} है और {bank} के स्टेटमेंट में भी {amt} कटा दिख रहा है।",
              "Reference {ref} hai aur {bank} ke statement mein bhi {amt} kata dikh raha hai.",
              "The reference is {ref}, and the {bank} statement also shows {amt} deducted."),
        ),
        L(
            V("{wrong_no} मेरा नंबर नहीं है, और न ही किसी जान-पहचान वाले का।",
              "{wrong_no} mera number nahin hai, aur na hi kisi jaan-pehchaan waale ka.",
              "{wrong_no} is not my number, nor does it belong to anyone I know."),
            V("न मैंने दोबारा रिचार्ज किया, न {phone} पर कोई पैक चालू हुआ।",
              "Na maine dobaara recharge kiya, na {phone} par koi pack chaalu hua.",
              "I did not recharge again, and no pack was activated on {phone} either."),
        ),
        OPT(
            V("{phone} पर आउटगोइंग बंद हो गई है, इसलिए मुझे जल्दी है।",
              "{phone} par outgoing band ho gayi hai, isliye mujhe jaldi hai.",
              "Outgoing calls on {phone} have been barred, which is why I am in a hurry."),
            V("मैंने {d1} को ही कस्टमर केयर पर बता दिया था, नंबर {cno} मिला था।",
              "Maine {d1} ko hi customer care par bata diya tha, number {cno} mila tha.",
              "I told customer care on {d1} itself, and was given number {cno}."),
        ),
        OPT(
            V("आप {amt} या तो वापस कीजिए, या सीधे {phone} पर डाल दीजिए।",
              "Aap {amt} ya to waapas kijiye, ya seedhe {phone} par daal dijiye.",
              "Please either return the {amt} or put it directly on {phone}."),
            V("{wrong_no} वाले ने भी शायद पैक इस्तेमाल नहीं किया होगा अभी तक।",
              "{wrong_no} waale ne bhi shaayad pack istemaal nahin kiya hoga abhi tak.",
              "The person on {wrong_no} has probably not used the pack yet either."),
        ),
        OPT(
            V("ऐप में हिस्ट्री खुली है, {ref} वहाँ साफ़ दिख रहा है।",
              "App mein history khuli hai, {ref} wahaan saaf dikh raha hai.",
              "The history is open in the app, and {ref} shows there clearly."),
            V("पैसा {bank} से गया है, तो कन्फ़र्मेशन भी वहीं से मिल जाएगा।",
              "Paisa {bank} se gaya hai, to confirmation bhi wahin se mil jaayega.",
              "The money went from {bank}, so the confirmation can be obtained from there too."),
        ),
        L(
            V("अगर {days} दिन में {amt} वापस नहीं आए, तो मैं लिखित शिकायत {g_karunga}।",
              "Agar {days} din mein {amt} waapas nahin aaye, to main likhit shikaayat {g_karunga}.",
              "If the {amt} does not come back within {days} days, I will file a written complaint."),
            V("{days} दिन में ठीक कर दीजिए और {phone} पर मैसेज भेज दीजिए।",
              "{days} din mein theek kar dijiye aur {phone} par message bhej dijiye.",
              "Please sort it out within {days} days and send a message to {phone}."),
        ),
    ],
)


# --------------------------------------------------------------------------
# A new fibre connection paid for but never installed
# --------------------------------------------------------------------------

def b_new_conn(rng):
    name, g, _ = S.gendered(rng)
    paid = rng.choice([1000, 1500, 2000, 2500, 3000])
    d1, d2 = S.two_dates(rng, 5, 25)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        locality=S.pick(rng, E.LOCALITY), apt=S.pick(rng, E.APARTMENT),
        paid=num(paid), plan=num(rng.choice([599, 799, 999])),
        d1=d1, d2=d2, phone=S.phone(rng),
        order=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        agent=S.person(rng, "m"), days=small(rng.choice([3, 5, 7, 10])),
        flat=S.numeric_code(rng, 3), **g)


sc_new_conn = Scenario(
    "new_connection", "A new connection paid for but never installed",
    ["telecom", "amounts", "dates", "negation", "condition", "self-correction"],
    b_new_conn,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, {telecom} का नया कनेक्शन लेना था।",
              "{greet}, main {name} {g_bol}, {telecom} ka naya connection lena tha.",
              "{greet}, this is {name}; I was taking a new connection from {telecom}."),
            V("{greet}, {name} {g_bol} {city} से, पैसा भर दिया पर कनेक्शन अब तक नहीं लगा।",
              "{greet}, {name} {g_bol} {city} se, paisa bhar diya par connection ab tak nahin laga.",
              "{greet}, this is {name} from {city}; I have paid, but the connection has still not been installed."),
        ),
        L(
            V("{d1} को मैंने {paid} इंस्टॉलेशन के जमा किए थे।",
              "{d1} ko maine {paid} installation ke jama kiye the.",
              "On {d1} I deposited {paid} for the installation."),
            V("{paid} मैंने {d1} को ऑनलाइन भेजे थे, ऑर्डर नंबर {order} मिला था।",
              "{paid} maine {d1} ko online bheje the, order number {order} mila tha.",
              "I sent {paid} online on {d1} and got order number {order}."),
        ),
        L(
            V("पता है {apt}, फ़्लैट नंबर {flat}, {locality}।",
              "Pata hai {apt}, flat number {flat}, {locality}.",
              "The address is {apt}, flat number {flat}, {locality}."),
            V("घर {locality} में है, {apt} में, फ़्लैट {flat} पर।",
              "Ghar {locality} mein hai, {apt} mein, flat {flat} par.",
              "The house is in {locality}, in {apt}, flat {flat}."),
        ),
        L(
            V("आपके एजेंट {agent} जी ने कहा था कि {d2} तक लग जाएगा।",
              "Aapke agent {agent} ji ne kaha tha ki {d2} tak lag jaayega.",
              "Your agent, {agent}, had said it would be installed by {d2}."),
            V("{agent} जी ने {d2} की तारीख़ दी थी, पर उसके बाद फ़ोन भी नहीं उठाते।",
              "{agent} ji ne {d2} ki taareekh di thi, par uske baad phone bhi nahin uthaate.",
              "{agent} had given the date of {d2}, but since then he does not even pick up the phone."),
        ),
        L(
            V("ऑर्डर नंबर {order} है, नहीं नहीं, रेफ़रेंस {order} ही है।",
              "Order number {order} hai, nahin nahin, reference {order} hi hai.",
              "The order number is {order} — no, no, the reference is {order} itself."),
            V("प्लान {plan} वाला चुना था, और ऑर्डर {order} पर कन्फ़र्म भी हो गया था।",
              "Plan {plan} waala chuna tha, aur order {order} par confirm bhi ho gaya tha.",
              "I had chosen the {plan} plan, and it was confirmed under order {order}."),
        ),
        OPT(
            V("न कोई केबल आई, न कोई टेक्नीशियन, {d2} को भी कोई नहीं आया।",
              "Na koi cable aayi, na koi technician, {d2} ko bhi koi nahin aaya.",
              "No cable came and no technician came; nobody turned up on {d2} either."),
            V("मैंने दोबारा पैसा नहीं भेजा, {paid} एक ही बार गए हैं।",
              "Maine dobaara paisa nahin bheja, {paid} ek hi baar gaye hain.",
              "I have not sent money again; the {paid} went only once."),
        ),
        OPT(
            V("{apt} में आपकी लाइन पहले से है, नीचे बॉक्स भी लगा हुआ है।",
              "{apt} mein aapki line pehle se hai, neeche box bhi laga hua hai.",
              "Your line is already in {apt}; the box is installed downstairs as well."),
            V("बाक़ी फ़्लैट वालों का कनेक्शन {d2} से पहले ही लग चुका था।",
              "Baaki flat waalon ka connection {d2} se pehle hi lag chuka tha.",
              "The other flats had their connections installed before {d2} itself."),
        ),
        OPT(
            V("या तो {days} दिन में लगा दीजिए, या {paid} वापस कर दीजिए।",
              "Ya to {days} din mein laga dijiye, ya {paid} waapas kar dijiye.",
              "Either install it within {days} days, or return the {paid}."),
            V("मुझे {plan} वाला प्लान ही चाहिए, महँगा वाला नहीं।",
              "Mujhe {plan} waala plan hi chaahiye, mehnga waala nahin.",
              "I want the {plan} plan only, not the expensive one."),
        ),
        L(
            V("अगर {days} दिन में काम नहीं हुआ, तो मैं रिफ़ंड के लिए शिकायत {g_karunga}।",
              "Agar {days} din mein kaam nahin hua, to main refund ke liye shikaayat {g_karunga}.",
              "If the work is not done within {days} days, I will complain and ask for a refund."),
            V("{days} दिन में जवाब दीजिए, {phone} पर कॉल करके बता दीजिए।",
              "{days} din mein jawaab dijiye, {phone} par call karke bata dijiye.",
              "Please reply within {days} days; call {phone} and let me know."),
        ),
    ],
)


# --------------------------------------------------------------------------
# Value-added services charged without consent
# --------------------------------------------------------------------------

def b_vas(rng):
    name, g, _ = S.gendered(rng)
    per_day = rng.choice([2, 3, 5])
    days_n = rng.randrange(20, 90)
    return dict(
        name=name, telecom=S.pick(rng, E.TELECOM), city=S.pick(rng, E.CITY),
        per_day=num(per_day), total=num(per_day * days_n),
        dayss=small(days_n), phone=S.phone(rng), alt=S.phone(rng),
        d1=S.a_date(rng), d2=S.a_date(rng),
        cno=S.alpha_code(rng, 2, 6, [2, 3, 3]),
        days=small(rng.choice([2, 3, 5, 7])),
        bal=num(rng.randrange(1, 40) * 10), **g)


sc_vas = Scenario(
    "extra_charges", "Value-added services charged without consent",
    ["telecom", "amounts", "negation", "condition", "self-correction"],
    b_vas,
    [
        L(
            V("{greet}, मैं {name} {g_bol}, मेरे नंबर से रोज़ पैसे कट रहे हैं।",
              "{greet}, main {name} {g_bol}, mere number se roz paise kat rahe hain.",
              "{greet}, this is {name}; money is being deducted from my number every day."),
            V("{greet}, {name} {g_bol} {city} से, {telecom} मेरे बैलेंस से चार्ज काट रहा है।",
              "{greet}, {name} {g_bol} {city} se, {telecom} mere balance se charge kaat raha hai.",
              "{greet}, this is {name} from {city}; {telecom} is deducting charges from my balance."),
        ),
        L(
            V("मेरा नंबर {phone} है, और रोज़ {per_day} रुपये कट जाते हैं।",
              "Mera number {phone} hai, aur roz {per_day} rupaye kat jaate hain.",
              "My number is {phone}, and {per_day} rupees is deducted every day."),
            V("{phone} से हर दिन {per_day} जा रहे हैं, कोई मैसेज भी नहीं आता।",
              "{phone} se har din {per_day} ja rahe hain, koi message bhi nahin aata.",
              "{per_day} goes from {phone} every day, and not even a message comes."),
        ),
        L(
            V("{d1} से अब तक {dayss} दिन में {total} कट चुके हैं।",
              "{d1} se ab tak {dayss} din mein {total} kat chuke hain.",
              "Since {d1}, {total} has been deducted over {dayss} days."),
            V("{dayss} दिन का हिसाब लगाया तो {total} बनता है, ये सीधे वापस चाहिए।",
              "{dayss} din ka hisaab lagaaya to {total} banta hai, ye seedhe waapas chaahiye.",
              "Working it out over {dayss} days it comes to {total}, and I want that back directly."),
        ),
        L(
            V("मैंने {phone} पर कोई सर्विस चालू नहीं करवाई, न ही किसी लिंक पर क्लिक किया।",
              "Maine {phone} par koi service chaalu nahin karvaayi, na hi kisi link par click kiya.",
              "I did not activate any service on {phone}, nor did I click on any link."),
            V("न मैंने कोई पैक लिया, न {phone} पर कोई सब्सक्रिप्शन माँगी थी।",
              "Na maine koi pack liya, na {phone} par koi subscription maangi thi.",
              "I took no pack, and I never asked for any subscription on {phone}."),
        ),
        L(
            V("अभी बैलेंस सिर्फ़ {bal} बचा है, इसलिए कॉल भी नहीं लग रही।",
              "Abhi balance sirf {bal} bacha hai, isliye call bhi nahin lag rahi.",
              "Only {bal} is left in the balance now, so calls are not going through either."),
            V("बैलेंस {bal} रह गया है, और {per_day} आज भी कट गए।",
              "Balance {bal} reh gaya hai, aur {per_day} aaj bhi kat gaye.",
              "The balance is down to {bal}, and {per_day} was deducted again today."),
        ),
        OPT(
            V("{d2} को कस्टमर केयर पर बात की थी, कंप्लेंट नंबर {cno} मिला था।",
              "{d2} ko customer care par baat ki thi, complaint number {cno} mila tha.",
              "I spoke to customer care on {d2} and got complaint number {cno}."),
            V("उन्होंने {d2} को बोला था कि सर्विस बंद हो गई, पर कटना बंद नहीं हुआ।",
              "Unhone {d2} ko bola tha ki service band ho gayi, par katna band nahin hua.",
              "On {d2} they said the service had been stopped, but the deductions did not stop."),
        ),
        OPT(
            V("मेरा दूसरा नंबर {alt} भी इसी नाम पर है, उस पर ऐसा कुछ नहीं हो रहा।",
              "Mera doosra number {alt} bhi isi naam par hai, us par aisa kuch nahin ho raha.",
              "My other number, {alt}, is in the same name, and nothing like this is happening on it."),
            V("मुझे {total} का पूरा ब्यौरा चाहिए कि किस सर्विस के नाम पर कटे।",
              "Mujhe {total} ka poora byora chaahiye ki kis service ke naam par kate.",
              "I want a full breakdown of the {total}, showing which service it was taken for."),
        ),
        OPT(
            V("मेरे फ़ोन में कोई ऐप नहीं है जो {per_day} रोज़ काटे।",
              "Mere phone mein koi app nahin hai jo {per_day} roz kaate.",
              "There is no app on my phone that would take {per_day} every day."),
            V("ये सब {d1} के बाद शुरू हुआ, उससे पहले कभी नहीं हुआ।",
              "Ye sab {d1} ke baad shuru hua, usse pehle kabhi nahin hua.",
              "All this started after {d1}; it had never happened before that."),
        ),
        L(
            V("अगर {days} दिन में {total} वापस नहीं आए, तो मैं ट्राई में शिकायत {g_karunga}।",
              "Agar {days} din mein {total} waapas nahin aaye, to main TRAI mein shikaayat {g_karunga}.",
              "If the {total} is not refunded within {days} days, I will complain to TRAI."),
            V("पहले सर्विस बंद कीजिए, फिर {days} दिन में {total} वापस डालिए।",
              "Pehle service band kijiye, phir {days} din mein {total} waapas daaliye.",
              "First stop the service, then put the {total} back within {days} days."),
        ),
    ],
)


SCENARIOS = [sc_mobile_bill, sc_broadband, sc_port, sc_recharge,
             sc_new_conn, sc_vas]


# Openers that do not begin with a greeting.
sc_mobile_bill.lines[0].variants += [
    V("इस महीने का मोबाइल बिल {bill} आया है, जो प्लान से कई गुना ज़्यादा है।",
      "Is mahine ka mobile bill {bill} aaya hai, jo plan se kai guna zyaada hai.",
      "This month the mobile bill has come to {bill}, several times what the plan is."),
    V("{name} {g_bol}, नंबर {phone} के बिल में बड़ी गड़बड़ है।",
      "{name} {g_bol}, number {phone} ke bill mein badi gadbad hai.",
      "This is {name}; there is a serious error in the bill for number {phone}."),
]

sc_broadband.lines[0].variants += [
    V("{d1} से मेरा ब्रॉडबैंड बिल्कुल नहीं चल रहा, और कोई सुनने को तैयार नहीं।",
      "{d1} se mera broadband bilkul nahin chal raha, aur koi sunne ko taiyaar nahin.",
      "My broadband has not worked at all since {d1}, and nobody is willing to listen."),
    V("यूज़र आईडी {uid} पर कनेक्शन {down} दिन से बंद पड़ा है।",
      "User ID {uid} par connection {down} din se band pada hai.",
      "The connection on user ID {uid} has been dead for {down} days."),
]

sc_port.lines[0].variants += [
    V("नंबर {phone} पोर्ट करवाना है, पर रिक्वेस्ट बार-बार रिजेक्ट हो रही है।",
      "Number {phone} port karvaana hai, par request baar-baar reject ho rahi hai.",
      "I want number {phone} ported, but the request keeps getting rejected."),
    V("{name} {g_bol}, {old_op} से नंबर निकलवाने में दिक़्क़त आ रही है।",
      "{name} {g_bol}, {old_op} se number nikalvaane mein dikkat aa rahi hai.",
      "This is {name}; I am having trouble getting my number out of {old_op}."),
]

sc_recharge.lines[0].variants += [
    V("{d1} को किया हुआ {amt} का रिचार्ज ग़लत नंबर पर चला गया है।",
      "{d1} ko kiya hua {amt} ka recharge galat number par chala gaya hai.",
      "A recharge of {amt} that I did on {d1} has gone to the wrong number."),
    V("{name} {g_bol} {city} से, एक रिचार्ज का पैसा वापस करवाना है।",
      "{name} {g_bol} {city} se, ek recharge ka paisa waapas karvaana hai.",
      "This is {name} from {city}; I need the money for a recharge returned."),
]

sc_new_conn.lines[0].variants += [
    V("{d1} को {paid} जमा किए थे, और कनेक्शन आज तक नहीं लगा।",
      "{d1} ko {paid} jama kiye the, aur connection aaj tak nahin laga.",
      "I deposited {paid} on {d1}, and the connection has not been installed to this day."),
    V("ऑर्डर नंबर {order} पर नया कनेक्शन लेना था, वो अटका पड़ा है।",
      "Order number {order} par naya connection lena tha, wo atka pada hai.",
      "I was taking a new connection under order number {order}, and it is stuck."),
]

sc_vas.lines[0].variants += [
    V("नंबर {phone} से रोज़ {per_day} कट रहे हैं, और कोई मैसेज तक नहीं आता।",
      "Number {phone} se roz {per_day} kat rahe hain, aur koi message tak nahin aata.",
      "{per_day} is being deducted from number {phone} every day, without even a message."),
    V("{name} {g_bol}, मेरे बैलेंस से बिना बताए {total} कट चुके हैं।",
      "{name} {g_bol}, mere balance se bina bataaye {total} kat chuke hain.",
      "This is {name}; {total} has gone from my balance without anyone telling me."),
]
