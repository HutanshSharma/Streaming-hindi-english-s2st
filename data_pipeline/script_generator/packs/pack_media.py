# Print and publicity: flex boards, albums, newspaper notices, video, visiting cards.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_flex(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY),
        rate=rupees(rng.choice([22, 28, 35, 45])),
        total=rupees(rng.choice([3200, 5400, 8800])),
        feet=small(rng.choice([80, 120, 180, 250])),
        boards=small(rng.choice([3, 5, 8])),
        order=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([2, 3, 5])), **g)


sc_flex = Scenario(
    "flex_printing", "Shop boards printed with the wrong phone number",
    ["amounts", "numbers", "places", "digits", "negation", "self-correction"],
    b_flex,
    [
        L(
            V("{greet}, {name} {g_bol}, छपे हुए बोर्ड में ग़लती निकली है।",
              "{greet}, {name} {g_bol}, chhape hue board mein galti nikli hai.",
              "{greet}, this is {name}; a mistake has turned up in the printed boards."),
            V("{greet}, मैं {name} {g_bol} {shop} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {shop} se, order {order} hai.",
              "{greet}, this is {name} from {shop}; the order is {order}."),
            V("{d1} को {boards} बोर्ड छपने को दिए थे।",
              "{d1} ko {boards} board chhapne ko diye the.",
              "On {d1} I gave {boards} boards for printing."),
            V("{name} {g_bol}, उन पर फ़ोन नंबर ग़लत छपा है।",
              "{name} {g_bol}, un par phone number galat chhapa hai.",
              "This is {name}; the phone number on them is printed wrongly."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और {feet} वर्ग फ़ुट का काम था।",
              "Order sankhya {order} hai aur {feet} varg foot ka kaam tha.",
              "The order number is {order} and it was {feet} square feet of work."),
            V("भाव {rate} प्रति फ़ुट था, कुल {total} बने था।",
              "Bhaav {rate} prati foot tha, kul {total} bane the.",
              "The rate was {rate} a foot, coming to {total} in all."),
        ),
        L(
            V("नंबर {phone} होना चाहिए था, एक अंक अलग छप गया।",
              "Number {phone} hona chaahiye tha, ek ank alag chhap gaya.",
              "The number should have been {phone}; one digit has printed differently."),
            V("{boards} में से सब पर यही ग़लती है, एक भी ठीक नहीं।",
              "{boards} mein se sab par yahi galti hai, ek bhi theek nahin.",
              "All {boards} carry the same mistake; not one is right."),
        ),
        OPT(
            V("{locality} में दुकान {d2} को खुलनी है।",
              "{locality} mein dukaan {d2} ko khulni hai.",
              "The shop in {locality} is to open on {d2}."),
            V("बिना बोर्ड के ग्राहक को पता ही नहीं चलेगा।",
              "Bina board ke graahak ko pata hi nahin chalega.",
              "Without the boards customers will not even know."),
        ),
        L(
            V("मैंने नंबर लिखकर दिया था, ज़ुबानी कुछ नहीं कहा।",
              "Maine number likhkar diya tha, zubaani kuch nahin kaha.",
              "I gave the number in writing and said nothing by word of mouth."),
            V("{order} के साथ वह पर्ची अब भी लगी हुई है।",
              "{order} ke saath wah parchi ab bhi lagi hui hai.",
              "That slip is still attached to {order}."),
        ),
        OPT(
            V("नमूना भी नहीं दिखाया गया था, सीधे छाप दिया गया।",
              "Namoona bhi nahin dikhaaya gaya tha, seedha chhaap diya gaya.",
              "No proof was shown either; it was printed straight away."),
            V("अगर दिखा देते, तो वहीं पकड़ में आ जाती।",
              "Agar dikha dete, to wahin pakad mein aa jaati.",
              "Had it been shown, it would have been caught right there."),
        ),
        OPT(
            V("{city} में इतनी जल्दी दूसरा छापाख़ाना मिलना मुश्किल है।",
              "{city} mein itni jaldi doosra chhaapaakhaana milna mushkil hai.",
              "Finding another press this quickly in {city} would be hard."),
            V("इसीलिए आपसे ही ठीक करवाना {g_chahta}।",
              "Isiliye aapse hi theek karvaana {g_chahta}.",
              "That is why I want it put right by you."),
        ),
        OPT(
            V("{total} का आधा भी दे {g_dunga}, अगर दोबारा छाप दीजिए।",
              "{total} ka aadha bhi de {g_dunga}, agar dobaara chhaap dijiye.",
              "I will even pay half of {total} again if you reprint them."),
            V("पर पूरा पैसा दोबारा देना ठीक नहीं लगता।",
              "Par poora paisa dobaara dena theek nahin lagta.",
              "But paying the whole amount again does not seem right."),
        ),
        L(
            V("अगर {days} दिन में दोबारा नहीं छपे, तो {d2} की तारीख़ निकल जाएगी।",
              "Agar {days} din mein dobaara nahin chhape, to {d2} ki taareekh nikal jaayegi.",
              "If they are not reprinted within {days} days, the date of {d2} will go past."),
            V("अगर {boards} ठीक छप जाएँ, तो मैं बाक़ी पैसा दे {g_dunga}।",
              "Agar {boards} theek chhap jaayen, to main baaki paisa de {g_dunga}.",
              "If the {boards} are printed correctly, I will pay the rest."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} कब तक ठीक होगा।",
              "Kripya {phone} par bata dijiye ki {order} kab tak theek hoga.",
              "Please tell me on {phone} by when {order} will be put right."),
            V("छपते ही {phone} पर ख़बर कर दीजिए, मैं आ {g_jaunga}।",
              "Chhapte hi {phone} par khabar kar dijiye, main aa {g_jaunga}.",
              "As soon as they are printed, let me know on {phone} and I will come."),
        ),
    ])


def b_album(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 60)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), relation=S.pick(rng, E.RELATION_F),
        city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        total=rupees(rng.choice([22000, 35000, 52000])),
        paid=rupees(rng.choice([12000, 20000, 30000])),
        pages=small(rng.choice([40, 60, 80])),
        order=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 12)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_album = Scenario(
    "wedding_album", "A wedding album not delivered months after the wedding",
    ["amounts", "numbers", "names", "digits", "negation", "condition"],
    b_album,
    [
        L(
            V("{greet}, {name} {g_bol}, शादी की एल्बम अब तक नहीं मिली।",
              "{greet}, {name} {g_bol}, shaadi ki album ab tak nahin mili.",
              "{greet}, this is {name}; the wedding album has still not come."),
            V("{greet}, मैं {name} {g_bol} {locality} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {locality} se, order {order} hai.",
              "{greet}, this is {name} from {locality}; the order is {order}."),
            V("{d1} को शादी थी, {months} महीने हो गए।",
              "{d1} ko shaadi thi, {months} mahine ho gaye.",
              "The wedding was on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, {paid} दे {g_chuka} हूँ, कुछ नहीं मिला।",
              "{name} {g_bol}, {paid} de {g_chuka} hoon, kuch nahin mila.",
              "This is {name}; I have paid {paid} and received nothing."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और कुल {total} तय हुआ था।",
              "Order sankhya {order} hai aur kul {total} tay hua tha.",
              "The order number is {order} and the total settled was {total}."),
            V("{paid} मैं {d1} से पहले ही दे {g_chuka} था।",
              "{paid} main {d1} se pehle hi de {g_chuka} tha.",
              "I had paid {paid} even before {d1}."),
        ),
        L(
            V("{pages} पन्नों की एल्बम बननी थी, नमूना भी दिखाया गया था।",
              "{pages} pannon ki album banni thi, namoona bhi dikhaaya gaya tha.",
              "An album of {pages} pages was to be made, and a sample was shown."),
            V("मेरी {relation} की शादी की तस्वीरें हैं, दोबारा नहीं बन सकतीं।",
              "Meri {relation} ki shaadi ki tasveeren hain, dobaara nahin ban saktin.",
              "These are my {relation}'s wedding photographs; they cannot be taken again."),
        ),
        OPT(
            V("{months} महीने में हर बार नई तारीख़ दी जाती है।",
              "{months} mahine mein har baar nayi taareekh di jaati hai.",
              "In {months} months a new date is given every time."),
            V("अब फ़ोन भी उठाना बंद कर दिया गया है।",
              "Ab phone bhi uthaana band kar diya gaya hai.",
              "Now even the phone has stopped being answered."),
        ),
        L(
            V("मैंने न तस्वीरें बदलवाईं, न कोई नई माँग रखी।",
              "Maine na tasveeren badalvaain, na koi nayi maang rakhi.",
              "I did not have the photographs changed, nor make any new demand."),
            V("{order} पर जो तय हुआ था, मैं उसी पर खड़ा हूँ।",
              "{order} par jo tay hua tha, main usi par khada hoon.",
              "Whatever was settled on {order}, I stand by it."),
        ),
        OPT(
            V("कम से कम कच्ची तस्वीरें ही दे दीजिए।",
              "Kam se kam kachchi tasveeren hi de dijiye.",
              "At the very least give me the raw photographs."),
            V("एल्बम मैं {city} में कहीं और बनवा {g_lunga}।",
              "Album main {city} mein kahin aur banva {g_lunga}.",
              "I will have the album made somewhere else in {city}."),
        ),
        OPT(
            V("{d2} को घर में एक और कार्यक्रम है।",
              "{d2} ko ghar mein ek aur kaaryakram hai.",
              "There is another function at home on {d2}."),
            V("तब तक एल्बम आ जाती, तो सबको दिखा देते।",
              "Tab tak album aa jaati, to sabko dikha dete.",
              "If the album came by then, we could show everyone."),
        ),
        OPT(
            V("{total} में से बाक़ी रक़म देने को मैं तैयार हूँ।",
              "{total} mein se baaki rakam dene ko main taiyaar hoon.",
              "I am ready to pay the rest of {total}."),
            V("पर पहले काम तो दिखाइए, फिर पैसा लीजिए।",
              "Par pehle kaam to dikhaaiye, phir paisa lijiye.",
              "But show me the work first, and then take the money."),
        ),
        L(
            V("अगर {days} दिन में एल्बम नहीं मिली, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein album nahin mili, to main shikaayat kar {g_dunga}.",
              "If the album does not come within {days} days, I will complain."),
            V("अगर तस्वीरें ही मिल जाएँ, तो मैं और कुछ नहीं कहूँगा।",
              "Agar tasveeren hi mil jaayen, to main aur kuch nahin kahoonga.",
              "If I just get the photographs, I will say nothing more."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} कब तक मिलेगा।",
              "Kripya {phone} par bata dijiye ki {order} kab tak milega.",
              "Please tell me on {phone} by when {order} will be ready."),
            V("तैयार होते ही {phone} पर ख़बर कर दीजिए।",
              "Taiyaar hote hi {phone} par khabar kar dijiye.",
              "As soon as it is ready, let me know on {phone}."),
        ),
    ])


def b_notice(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 20)
    return dict(
        name=name, city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        relation=S.pick(rng, E.RELATION_M),
        charge=rupees(rng.choice([2400, 3800, 6000])),
        words=small(rng.choice([40, 60, 80])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        days=small(rng.choice([2, 3, 5])),
        papers=small(rng.choice([2, 3])), **g)


sc_notice = Scenario(
    "newspaper_notice", "Placing a public notice for lost documents",
    ["amounts", "numbers", "places", "digits", "negation", "condition"],
    b_notice,
    [
        L(
            V("{greet}, {name} {g_bol}, अख़बार में एक सूचना छपवानी है।",
              "{greet}, {name} {g_bol}, akhbaar mein ek soochna chhapvaani hai.",
              "{greet}, this is {name}; I need a notice printed in the newspaper."),
            V("{greet}, मैं {name} {g_bol} {locality} से, काग़ज़ खो गए हैं।",
              "{greet}, main {name} {g_bol} {locality} se, kaagaz kho gaye hain.",
              "{greet}, this is {name} from {locality}; some papers have been lost."),
            V("{d1} को ज़मीन के काग़ज़ कहीं गिर गए थे।",
              "{d1} ko zameen ke kaagaz kahin gir gaye the.",
              "On {d1} the land papers were dropped somewhere."),
            V("{name} {g_bol}, {papers} अख़बारों में देनी है।",
              "{name} {g_bol}, {papers} akhbaaron mein deni hai.",
              "This is {name}; it has to go in {papers} newspapers."),
        ),
        L(
            V("सूचना क़रीब {words} शब्दों की रहेगी, और कुछ नहीं।",
              "Soochna kareeb {words} shabdon ki rahegi, aur kuch nahin.",
              "The notice will be about {words} words, nothing more."),
            V("{charge} का भाव सुना है, {papers} अख़बारों के लिए।",
              "{charge} ka bhaav suna hai, {papers} akhbaaron ke liye.",
              "I hear the charge is {charge} for {papers} newspapers."),
        ),
        L(
            V("मेरे {relation} के नाम की ज़मीन है, उसी के काग़ज़ हैं।",
              "Mere {relation} ke naam ki zameen hai, usi ke kaagaz hain.",
              "The land is in my {relation}'s name, and these are its papers."),
            V("{d2} को रजिस्ट्री होनी है, उससे पहले छपनी चाहिए।",
              "{d2} ko registry honi hai, usse pehle chhapni chaahiye.",
              "The registry is on {d2}, so it should be printed before that."),
        ),
        OPT(
            V("थाने में रिपोर्ट भी दर्ज करवा {g_chuka} हूँ।",
              "Thaane mein report bhi darj karva {g_chuka} hoon.",
              "I have also had a report registered at the police station."),
            V("उसकी नक़ल साथ भेज {g_dunga}, अगर चाहिए हो।",
              "Uski nakal saath bhej {g_dunga}, agar chaahiye ho.",
              "I will send a copy of it along, if it is needed."),
        ),
        L(
            V("न काग़ज़ किसी को दिए, न कहीं गिरवी रखे।",
              "Na kaagaz kisi ko diye, na kahin girvi rakhe.",
              "The papers were not given to anybody, nor pledged anywhere."),
            V("{locality} में ही कहीं गिरे होंगे, यही लगता है।",
              "{locality} mein hi kahin gire honge, yahi lagta hai.",
              "They must have been dropped somewhere in {locality}."),
        ),
        OPT(
            V("सूचना का मसौदा मैं {phone} पर भेज {g_dunga}।",
              "Soochna ka masauda main {phone} par bhej {g_dunga}.",
              "I will send the draft of the notice to {phone}."),
            V("अगर कुछ बदलना हो, तो बता दीजिए।",
              "Agar kuch badalna ho, to bata dijiye.",
              "If anything needs changing, tell me."),
        ),
        OPT(
            V("{city} के अख़बार में ज़्यादा लोग देखते हैं।",
              "{city} ke akhbaar mein zyaada log dekhte hain.",
              "More people see the {city} newspaper."),
            V("इसलिए एक उसी में देनी है, दूसरी स्थानीय में।",
              "Isliye ek usi mein deni hai, doosri sthaaniya mein.",
              "So one should go in that, and the other in a local one."),
        ),
        OPT(
            V("{words} से कम शब्दों में हो जाए, तो {charge} कम होगा क्या?",
              "{words} se kam shabdon mein ho jaaye, to {charge} kam hoga kya?",
              "If it is done in fewer than {words} words, will {charge} come down?"),
            V("ज़रूरी बातें ही रखनी हैं, बाक़ी हटा {g_sakta}।",
              "Zaroori baaten hi rakhni hain, baaki hata {g_sakta}.",
              "Only the necessary matter has to stay; I can cut the rest."),
        ),
        L(
            V("अगर {days} दिन में नहीं छपी, तो {d2} की रजिस्ट्री रुक जाएगी।",
              "Agar {days} din mein nahin chhapi, to {d2} ki registry ruk jaayegi.",
              "If it is not printed within {days} days, the registry on {d2} will be held up."),
            V("अगर {charge} में दोनों हो जाएँ, तो मैं आज ही पैसा भेज {g_dunga}।",
              "Agar {charge} mein donon ho jaayen, to main aaj hi paisa bhej {g_dunga}.",
              "If both can be done within {charge}, I will send the money today."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि किस दिन छपेगी।",
              "Kripya {phone} par bata dijiye ki kis din chhapegi.",
              "Please tell me on {phone} which day it will be printed."),
            V("छपने के बाद {phone} पर कतरन भिजवा दीजिए।",
              "Chhapne ke baad {phone} par katran bhijva dijiye.",
              "After it is printed, send the cutting to {phone}."),
        ),
    ])


def b_video(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), company=S.pick(rng, E.COMPANY),
        city=S.pick(rng, E.CITY),
        quote=rupees(rng.choice([8000, 14000, 22000, 35000])),
        advance=rupees(rng.choice([3000, 5000, 9000])),
        mins=small(rng.choice([2, 3, 5])),
        order=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 8)),
        days=small(rng.choice([5, 7, 10])), **g)


sc_video = Scenario(
    "promo_video", "A promotional video that keeps missing its deadline",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_video,
    [
        L(
            V("{greet}, {name} {g_bol}, एक वीडियो का काम दिया था।",
              "{greet}, {name} {g_bol}, ek video ka kaam diya tha.",
              "{greet}, this is {name}; I had given out some video work."),
            V("{greet}, मैं {name} {g_bol} {shop} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {shop} se, order {order} hai.",
              "{greet}, this is {name} from {shop}; the order is {order}."),
            V("{d1} को शूटिंग हो गई थी, {weeks} हफ़्ते हो गए।",
              "{d1} ko shooting ho gayi thi, {weeks} hafte ho gaye.",
              "The shooting was done on {d1}, and {weeks} weeks have passed."),
            V("{name} {g_bol}, {advance} दे {g_chuka} हूँ, कुछ नहीं मिला।",
              "{name} {g_bol}, {advance} de {g_chuka} hoon, kuch nahin mila.",
              "This is {name}; I have paid {advance} and received nothing."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और कुल {quote} तय हुआ था।",
              "Order sankhya {order} hai aur kul {quote} tay hua tha.",
              "The order number is {order} and the total settled was {quote}."),
            V("{mins} मिनट का वीडियो बनना था, यही बात हुई थी।",
              "{mins} minute ka video banna tha, yahi baat hui thi.",
              "A {mins} minute video was to be made; that is what was agreed."),
        ),
        L(
            V("{company} को {d2} तक भेजना है, वे इंतज़ार कर रहे हैं।",
              "{company} ko {d2} tak bhejna hai, we intazaar kar rahe hain.",
              "It has to go to {company} by {d2}, and they are waiting."),
            V("उसके बाद इस वीडियो का कोई मतलब नहीं रहेगा।",
              "Uske baad is video ka koi matlab nahin rahega.",
              "After that the video will serve no purpose."),
        ),
        OPT(
            V("शूटिंग के दिन सब कुछ तैयार था, कोई देर नहीं हुई थी।",
              "Shooting ke din sab kuch taiyaar tha, koi der nahin hui thi.",
              "On the day of the shoot everything was ready; there was no delay."),
            V("आपके आदमी भी समय पर आ गए थे।",
              "Aapke aadmi bhi samay par aa gaye the.",
              "Your men also came on time."),
        ),
        L(
            V("मैंने न कुछ बदलवाया, न कोई नई माँग रखी।",
              "Maine na kuch badalvaaya, na koi nayi maang rakhi.",
              "I did not have anything changed, nor make any new demand."),
            V("{order} पर जो तय हुआ था, वही चाहिए।",
              "{order} par jo tay hua tha, wahi chaahiye.",
              "I want exactly what was settled on {order}."),
        ),
        OPT(
            V("हर बार कहा जाता है कि संपादन चल रहा है।",
              "Har baar kaha jaata hai ki sampaadan chal raha hai.",
              "Every time I am told the editing is going on."),
            V("एक झलक ही दिखा दीजिए, तो भरोसा हो जाए।",
              "Ek jhalak hi dikha dijiye, to bharosa ho jaaye.",
              "Just show me a glimpse and I will be reassured."),
        ),
        OPT(
            V("{city} में और लोग भी यही काम करते हैं।",
              "{city} mein aur log bhi yahi kaam karte hain.",
              "Others in {city} do this work too."),
            V("पर आपका काम देखकर ही मैंने दिया था।",
              "Par aapka kaam dekhkar hi maine diya tha.",
              "But I gave it to you only after seeing your work."),
        ),
        OPT(
            V("{quote} का बाक़ी पैसा मैं तैयार रखे हुए हूँ।",
              "{quote} ka baaki paisa main taiyaar rakhe hue hoon.",
              "I have the rest of {quote} ready."),
            V("काम मिलते ही उसी दिन दे {g_dunga}।",
              "Kaam milte hi usi din de {g_dunga}.",
              "The day I get the work, I will pay it."),
        ),
        L(
            V("अगर {days} दिन में वीडियो नहीं मिला, तो मैं ऑर्डर रद्द कर {g_dunga}।",
              "Agar {days} din mein video nahin mila, to main order radd kar {g_dunga}.",
              "If the video does not come within {days} days, I will cancel the order."),
            V("अगर {d2} से पहले मिल जाए, तो मैं पूरा {quote} दे {g_dunga}।",
              "Agar {d2} se pehle mil jaaye, to main poora {quote} de {g_dunga}.",
              "If it comes before {d2}, I will pay the whole {quote}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} कब तक बनेगा।",
              "Kripya {phone} par bata dijiye ki {order} kab tak banega.",
              "Please tell me on {phone} by when {order} will be ready."),
            V("तैयार होते ही {phone} पर भिजवा दीजिए।",
              "Taiyaar hote hi {phone} par bhijva dijiye.",
              "As soon as it is ready, send it to {phone}."),
        ),
    ])


SCENARIOS = [sc_flex, sc_album, sc_notice, sc_video]
