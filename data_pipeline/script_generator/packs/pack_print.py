# Printing and photo work: visiting cards, binding, framing, banner proofs.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, rupees, small


def b_cards(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        job=S.pick(rng, E.JOB_TITLE),
        price=rupees(rng.choice([700, 1100, 1600])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        number=S.phone(rng, st), phone=S.phone(rng, st), d1=d1, d2=d2,
        cards=num(rng.choice([500, 1000, 2000])),
        days=small(rng.choice([2, 3, 4])), **g)


sc_cards = Scenario(
    "visiting_cards", "Visiting cards printed with a wrong phone number",
    ["amounts", "numbers", "organisations", "digits", "negation", "self-correction"],
    b_cards,
    [
        L(
            V("{greet}, {name} {g_bol}, विज़िटिंग कार्ड में नंबर ग़लत छपा है।",
              "{greet}, {name} {g_bol}, visiting card mein number galat chhapa hai.",
              "{greet}, this is {name}; the number on the visiting cards is printed wrong."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, order {ref} mera hai.",
              "{greet}, this is {name} from {city}; order {ref} is mine."),
            V("{d1} को {shop} पर {cards} कार्ड का ऑर्डर दिया था।",
              "{d1} ko {shop} par {cards} card ka order diya tha.",
              "On {d1} I placed an order at {shop} for {cards} cards."),
            V("{name} {g_bol}, मेरा नंबर {number} है, वह ग़लत छपा है।",
              "{name} {g_bol}, mera number {number} hai, wah galat chhapa hai.",
              "This is {name}; my number is {number} and it is printed wrong."),
        ),
        L(
            V("ऑर्डर संख्या {ref} है और दाम {price} था।",
              "Order sankhya {ref} hai aur daam {price} tha.",
              "The order number is {ref} and the price was {price}."),
            V("मैं {job} का काम {g_karta} हूँ, कार्ड उसी के लिए थे।",
              "Main {job} ka kaam {g_karta} hoon, card usi ke liye the.",
              "I work as a {job} and the cards were for that."),
        ),
        L(
            V("मैंने नंबर लिखकर दिया था, बोलकर नहीं।",
              "Maine number likhkar diya tha, bolkar nahin.",
              "I had given the number in writing, not by speaking."),
            V("नहीं, सॉरी, लिखकर भी दिया और संदेश पर भी भेजा था।",
              "Nahin, sorry, likhkar bhi diya aur sandesh par bhi bheja tha.",
              "No, sorry, I both gave it in writing and sent it on a message."),
        ),
        OPT(
            V("पता भी एक जगह अलग छपा है।",
              "Pata bhi ek jagah alag chhapa hai.",
              "The address is also printed differently in one place."),
            V("बाक़ी सब ठीक है।",
              "Baaki sab theek hai.",
              "Everything else is fine."),
        ),
        L(
            V("न मैंने नमूना मंज़ूर किया, न कुछ बदलवाया।",
              "Na maine namoona manzoor kiya, na kuch badalvaaya.",
              "I neither approved a proof nor had anything changed."),
            V("{ref} पर मेरा लिखा हुआ पड़ा होगा।",
              "{ref} par mera likha hua pada hoga.",
              "What I wrote will be on file with {ref}."),
        ),
        OPT(
            V("ग़लत नंबर से ग्राहक किसी और को फ़ोन कर देंगे।",
              "Galat number se graahak kisi aur ko phone kar denge.",
              "With the wrong number customers will ring someone else."),
            V("इससे काम का नुक़सान होगा।",
              "Isse kaam ka nuqsaan hoga.",
              "That will cost me business."),
        ),
        OPT(
            V("अगर पूरे {cards} दोबारा छापने हों, तो छाप दीजिए।",
              "Agar poore {cards} dobaara chhaapne hon, to chhaap dijiye.",
              "If all {cards} have to be reprinted, print them."),
            V("पर मुझसे {price} दोबारा मत माँगिए।",
              "Par mujhse {price} dobaara mat maangiye.",
              "But do not ask me for {price} again."),
        ),
        OPT(
            V("{d2} को एक बैठक में जाना है।",
              "{d2} ko ek baithak mein jaana hai.",
              "On {d2} I have to attend a meeting."),
            V("वहाँ कार्ड बाँटने थे।",
              "Wahaan card baantne the.",
              "The cards were to be handed out there."),
        ),
        L(
            V("अगर {days} दिन में नए नहीं मिले, तो मैं पैसा वापस माँग {g_lunga}।",
              "Agar {days} din mein naye nahin mile, to main paisa waapas maang {g_lunga}.",
              "If new ones do not come within {days} days, I will ask for my money back."),
            V("अगर {number} ठीक छप जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {number} theek chhap jaaye, to mujhe koi shikaayat nahin.",
              "If {number} is printed correctly, I have no complaint."),
        ),
        L(
            V("कृपया छापने से पहले नमूना {phone} पर भेज दीजिए।",
              "Kripya chhaapne se pehle namoona {phone} par bhej dijiye.",
              "Please send the proof to {phone} before printing."),
            V("{phone} पर बता दीजिए कि कब तैयार होंगे।",
              "{phone} par bata dijiye ki kab taiyaar honge.",
              "Tell me on {phone} when they will be ready."),
        ),
    ])


def b_binding(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        school=S.pick(rng, E.SCHOOL),
        price=rupees(rng.choice([250, 400, 600])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        pages=num(rng.choice([80, 120, 160])),
        copies=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([2, 3, 4])), **g)


sc_binding = Scenario(
    "thesis_binding", "A bound project report with pages out of order",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_binding,
    [
        L(
            V("{greet}, {name} {g_bol}, जिल्द में पन्ने उलट-पुलट हो गए।",
              "{greet}, {name} {g_bol}, jild mein panne ulat-pulat ho gaye.",
              "{greet}, this is {name}; the pages in the binding have come out of order."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {shop} पर {copies} प्रतियाँ बँधवाने दी थीं।",
              "{d1} ko {shop} par {copies} pratiyaan bandhvaane di theen.",
              "On {d1} I gave {copies} copies to be bound at {shop}."),
            V("{name} {g_bol}, {pages} पन्ने की रिपोर्ट थी।",
              "{name} {g_bol}, {pages} panne ki report thi.",
              "This is {name}; it was a {pages}-page report."),
        ),
        L(
            V("पर्ची संख्या {ref} है और दाम {price} था।",
              "Parchi sankhya {ref} hai aur daam {price} tha.",
              "The slip number is {ref} and the price was {price}."),
            V("{school} में जमा करनी है, इसलिए साफ़ चाहिए।",
              "{school} mein jama karni hai, isliye saaf chaahiye.",
              "It has to be submitted at {school}, so it must be clean."),
        ),
        L(
            V("एक प्रति में बीच के दस पन्ने आगे लग गए हैं।",
              "Ek prati mein beech ke das panne aage lag gaye hain.",
              "In one copy ten middle pages have been bound at the front."),
            V("दूसरी में एक अध्याय दो बार लगा है।",
              "Doosri mein ek adhyaay do baar laga hai.",
              "In another a chapter appears twice."),
        ),
        OPT(
            V("मैंने क्रम में लगाकर ही दिए थे।",
              "Maine kram mein lagaakar hi diye the.",
              "I had given them already arranged in order."),
            V("नंबर हर पन्ने पर छपा है।",
              "Number har panne par chhapa hai.",
              "The number is printed on every page."),
        ),
        L(
            V("न पन्ने गुम हुए, न फटे।",
              "Na panne gum hue, na phate.",
              "No pages are missing and none are torn."),
            V("सिर्फ़ क्रम ग़लत हो गया है।",
              "Sirf kram galat ho gaya hai.",
              "Only the order has gone wrong."),
        ),
        OPT(
            V("{school} में {d2} आख़िरी तारीख़ है।",
              "{school} mein {d2} aakhiri taareekh hai.",
              "At {school} the last date is {d2}."),
            V("उसके बाद अंक कट जाएँगे।",
              "Uske baad ank kat jaayenge.",
              "After that marks will be cut."),
        ),
        OPT(
            V("अगर जिल्द खोलकर दोबारा बाँधनी पड़े, तो बाँध दीजिए।",
              "Agar jild kholkar dobaara baandhni pade, to baandh dijiye.",
              "If the binding has to be opened and redone, redo it."),
            V("ऊपर का कवर भी नया लगा दीजिए।",
              "Oopar ka cover bhi naya laga dijiye.",
              "Put a new cover on top as well."),
        ),
        OPT(
            V("दुकान पर काम बहुत था उस दिन।",
              "Dukaan par kaam bahut tha us din.",
              "There was a lot of work at the shop that day."),
            V("इसलिए जल्दी में हो गया होगा।",
              "Isliye jaldi mein ho gaya hoga.",
              "So it must have happened in the rush."),
        ),
        L(
            V("अगर {days} दिन में ठीक नहीं हुआ, तो मैं कहीं और बँधवा {g_lunga}।",
              "Agar {days} din mein theek nahin hua, to main kahin aur bandhvaa {g_lunga}.",
              "If it is not corrected within {days} days, I will get it bound elsewhere."),
            V("अगर {price} में ही सुधर जाए, तो मामला ख़त्म।",
              "Agar {price} mein hi sudhar jaaye, to maamla khatm.",
              "If it is corrected within {price}, the matter ends."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि कब ले जा {g_sakta}।",
              "Kripya {phone} par bata dijiye ki kab le ja {g_sakta}.",
              "Please tell me on {phone} when I can collect them."),
            V("तैयार हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Taiyaar ho jaaye to {phone} par khabar kar dijiye.",
              "Once it is ready, let me know on {phone}."),
        ),
    ])


def b_frame(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        relation=S.pick(rng, E.RELATION_M),
        price=rupees(rng.choice([800, 1200, 1800])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        inches=small(rng.choice([12, 16, 20])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_frame = Scenario(
    "photo_framing", "An old photograph damaged while being framed",
    ["amounts", "numbers", "organisations", "digits", "negation", "condition"],
    b_frame,
    [
        L(
            V("{greet}, {name} {g_bol}, फ़्रेम करवाते समय तस्वीर ख़राब हो गई।",
              "{greet}, {name} {g_bol}, frame karvaate samay tasveer kharaab ho gayi.",
              "{greet}, this is {name}; the photograph was damaged while being framed."),
            V("{greet}, मैं {name} {g_bol} {city} से, पर्ची {ref} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, parchi {ref} meri hai.",
              "{greet}, this is {name} from {city}; slip {ref} is mine."),
            V("{d1} को {shop} पर {inches} इंच का फ़्रेम करवाने दिया था।",
              "{d1} ko {shop} par {inches} inch ka frame karvaane diya tha.",
              "On {d1} I left it at {shop} for a {inches}-inch frame."),
            V("{name} {g_bol}, वह मेरे {relation} की पुरानी तस्वीर है।",
              "{name} {g_bol}, wah mere {relation} ki puraani tasveer hai.",
              "This is {name}; it is an old photograph of my {relation}."),
        ),
        L(
            V("पर्ची संख्या {ref} है और दाम {price} तय था।",
              "Parchi sankhya {ref} hai aur daam {price} tay tha.",
              "The slip number is {ref} and the price agreed was {price}."),
            V("तस्वीर एक ही है, दूसरी नहीं है।",
              "Tasveer ek hi hai, doosri nahin hai.",
              "There is only one such photograph; there is no other."),
        ),
        L(
            V("कोने पर गोंद लग गया और कागज़ उठ गया है।",
              "Kone par gond lag gaya aur kaagaz uth gaya hai.",
              "Glue has got on a corner and the paper has lifted."),
            V("चेहरे के पास भी धब्बा पड़ गया है।",
              "Chehre ke paas bhi dhabba pad gaya hai.",
              "A stain has also come near the face."),
        ),
        OPT(
            V("देने से पहले तस्वीर ठीक हालत में थी।",
              "Dene se pehle tasveer theek haalat mein thi.",
              "Before I handed it over the photograph was in good condition."),
            V("मैंने अपने फ़ोन में तस्वीर ले ली थी।",
              "Maine apne phone mein tasveer le li thi.",
              "I had taken a picture of it on my phone."),
        ),
        L(
            V("न मैंने उसे मोड़ा, न धूप में रखा।",
              "Na maine use moda, na dhoop mein rakha.",
              "I neither folded it nor left it in the sun."),
            V("{ref} पर मैंने कहा था कि सँभालकर काम करें।",
              "{ref} par maine kaha tha ki sanbhaalkar kaam karen.",
              "On {ref} I had said the work should be done carefully."),
        ),
        OPT(
            V("घर में सब उसे बहुत मानते हैं।",
              "Ghar mein sab use bahut maante hain.",
              "Everyone at home holds it very dear."),
            V("पैसे से उसकी भरपाई नहीं होगी।",
              "Paise se uski bharpaai nahin hogi.",
              "Money will not make up for it."),
        ),
        OPT(
            V("अगर कोई ठीक कर सकता हो, तो बता दीजिए।",
              "Agar koi theek kar sakta ho, to bata dijiye.",
              "If somebody can repair it, do tell me."),
            V("ख़र्च मैं दे {g_dunga}।",
              "Kharch main de {g_dunga}.",
              "I will pay the cost."),
        ),
        OPT(
            V("{d2} को घर में एक कार्यक्रम है।",
              "{d2} ko ghar mein ek kaaryakram hai.",
              "There is a function at home on {d2}."),
            V("वहाँ वही तस्वीर लगानी थी।",
              "Wahaan wahi tasveer lagaani thi.",
              "That very photograph was to be put up there."),
        ),
        L(
            V("अगर {days} दिन में कुछ नहीं हुआ, तो मुझे बहुत दुख रहेगा।",
              "Agar {days} din mein kuch nahin hua, to mujhe bahut dukh rahega.",
              "If nothing is done within {days} days, I will be very sorry about it."),
            V("अगर उसे सुधारा जा सके, तो मैं {price} भी दे {g_dunga}।",
              "Agar use sudhaara ja sake, to main {price} bhi de {g_dunga}.",
              "If it can be restored, I will even pay {price}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या हो सकता है।",
              "Kripya {phone} par bata dijiye ki kya ho sakta hai.",
              "Please tell me on {phone} what can be done."),
            V("किसी को जानते हों तो {phone} पर नंबर भेज दीजिए।",
              "Kisi ko jaante hon to {phone} par number bhej dijiye.",
              "If you know somebody, send the number to {phone}."),
        ),
    ])


def b_banner(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 14)
    return dict(
        name=name, city=S.pick(rng, E.CITY), shop=S.pick(rng, E.SHOP),
        locality=S.pick(rng, E.LOCALITY),
        rate=rupees(rng.choice([14, 18, 24])),
        total=rupees(rng.choice([1600, 2400, 3200])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        feet=small(rng.choice([10, 15, 20])),
        time=clock(rng.choice([10, 11]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3])), **g)


sc_banner = Scenario(
    "banner_proof", "A banner printed before the proof was approved",
    ["amounts", "numbers", "times", "digits", "negation", "condition"],
    b_banner,
    [
        L(
            V("{greet}, {name} {g_bol}, बैनर नमूना मंज़ूर होने से पहले छप गया।",
              "{greet}, {name} {g_bol}, banner namoona manzoor hone se pehle chhap gaya.",
              "{greet}, this is {name}; the banner was printed before the proof was approved."),
            V("{greet}, मैं {name} {g_bol} {city} से, ऑर्डर {ref} मेरा है।",
              "{greet}, main {name} {g_bol} {city} se, order {ref} mera hai.",
              "{greet}, this is {name} from {city}; order {ref} is mine."),
            V("{d1} को {shop} पर {feet} फ़ुट का बैनर कहा था।",
              "{d1} ko {shop} par {feet} foot ka banner kaha tha.",
              "On {d1} I asked {shop} for a {feet}-foot banner."),
            V("{name} {g_bol}, मैंने कहा था कि पहले नमूना दिखाइए।",
              "{name} {g_bol}, maine kaha tha ki pehle namoona dikhaaiye.",
              "This is {name}; I had said to show the proof first."),
        ),
        L(
            V("ऑर्डर संख्या {ref} है और भाव {rate} प्रति फ़ुट था।",
              "Order sankhya {ref} hai aur bhaav {rate} prati foot tha.",
              "The order number is {ref} and the rate was {rate} a foot."),
            V("कुल {total} बनता है।",
              "Kul {total} banta hai.",
              "The total comes to {total}."),
        ),
        L(
            V("तारीख़ और जगह दोनों ग़लत छपी हैं।",
              "Taareekh aur jagah donon galat chhapi hain.",
              "Both the date and the venue are printed wrong."),
            V("कार्यक्रम {locality} में है, कहीं और नहीं।",
              "Kaaryakram {locality} mein hai, kahin aur nahin.",
              "The function is in {locality}, not anywhere else."),
        ),
        OPT(
            V("नमूना मुझे कभी भेजा ही नहीं गया।",
              "Namoona mujhe kabhi bheja hi nahin gaya.",
              "The proof was never sent to me at all."),
            V("फ़ोन पर भी कुछ नहीं पूछा गया।",
              "Phone par bhi kuch nahin poochha gaya.",
              "Nothing was asked on the phone either."),
        ),
        L(
            V("न मैंने जल्दी करने को कहा, न अग्रिम पूरा दिया।",
              "Na maine jaldi karne ko kaha, na agrim poora diya.",
              "I neither asked for haste nor paid the full advance."),
            V("{ref} पर यह लिखा होगा।",
              "{ref} par yah likha hoga.",
              "This will be written on {ref}."),
        ),
        OPT(
            V("{d2} को सुबह {time} पर बैनर लगाना है।",
              "{d2} ko subah {time} par banner lagaana hai.",
              "The banner has to go up at {time} on the morning of {d2}."),
            V("उससे पहले नया चाहिए।",
              "Usse pehle naya chaahiye.",
              "A new one is needed before that."),
        ),
        OPT(
            V("अगर नया छापना पड़े, तो छाप दीजिए।",
              "Agar naya chhaapna pade, to chhaap dijiye.",
              "If a new one has to be printed, print it."),
            V("पुराना मैं नहीं लूँगा।",
              "Puraana main nahin loonga.",
              "I will not take the old one."),
        ),
        OPT(
            V("कपड़ा और छपाई अच्छी है, इसमें शिकायत नहीं।",
              "Kapda aur chhapaai achchhi hai, ismein shikaayat nahin.",
              "The material and the printing are good; no complaint there."),
            V("बस लिखाई ठीक होनी चाहिए।",
              "Bas likhaai theek honi chaahiye.",
              "Only the wording must be right."),
        ),
        L(
            V("अगर {days} दिन में नया नहीं मिला, तो मैं पैसा नहीं दे {g_paunga}।",
              "Agar {days} din mein naya nahin mila, to main paisa nahin de {g_paunga}.",
              "If a new one does not come within {days} days, I will not be able to pay."),
            V("अगर {total} में ही नया बन जाए, तो मैं पूरा चुका {g_dunga}।",
              "Agar {total} mein hi naya ban jaaye, to main poora chuka {g_dunga}.",
              "If a new one is made within {total}, I will pay in full."),
        ),
        L(
            V("कृपया छापने से पहले नमूना {phone} पर भेज दीजिए।",
              "Kripya chhaapne se pehle namoona {phone} par bhej dijiye.",
              "Please send the proof to {phone} before printing."),
            V("{phone} पर पुष्टि लेकर ही आगे बढ़िए।",
              "{phone} par pushti lekar hi aage badhiye.",
              "Go ahead only after taking confirmation on {phone}."),
        ),
    ])


SCENARIOS = [sc_cards, sc_binding, sc_frame, sc_banner]
