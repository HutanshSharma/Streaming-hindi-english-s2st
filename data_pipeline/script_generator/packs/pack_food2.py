# Food, second set: delivery complaints, bulk catering, milk booths, water cans.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_delivery(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 12)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), dish=S.pick(rng, E.DISH),
        apartment=S.pick(rng, E.APARTMENT), locality=S.pick(rng, E.LOCALITY),
        total=rupees(rng.choice([420, 680, 950, 1400])),
        missing=rupees(rng.choice([120, 200, 320])),
        items=small(rng.choice([3, 4, 6])),
        order=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([8, 9, 10]), rng.choice([0, 30]), "raat"),
        late=small(rng.choice([40, 55, 70])),
        days=small(rng.choice([2, 3, 5])), **g)


sc_delivery = Scenario(
    "food_delivery", "A food order arriving late, cold and incomplete",
    ["amounts", "times", "numbers", "digits", "negation", "self-correction"],
    b_delivery,
    [
        L(
            V("{greet}, {name} {g_bol}, खाने के ऑर्डर में दिक़्क़त हुई है।",
              "{greet}, {name} {g_bol}, khaane ke order mein dikkat hui hai.",
              "{greet}, this is {name}; there has been a problem with a food order."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, ऑर्डर {order} है।",
              "{greet}, main {name} {g_bol} {apartment} se, order {order} hai.",
              "{greet}, this is {name} from {apartment}; the order is {order}."),
            V("{d1} को {time} का ऑर्डर {late} मिनट देर से आया।",
              "{d1} ko {time} ka order {late} minute der se aaya.",
              "The {time} order on {d1} came {late} minutes late."),
            V("{name} {g_bol}, उसमें से एक चीज़ भी नहीं आई।",
              "{name} {g_bol}, usmein se ek cheez bhi nahin aayi.",
              "This is {name}; one of the items did not come at all."),
        ),
        L(
            V("ऑर्डर संख्या {order} है और कुल {total} का भुगतान हुआ था।",
              "Order sankhya {order} hai aur kul {total} ka bhugtaan hua tha.",
              "The order number is {order} and {total} was paid in all."),
            V("{items} चीज़ें मँगवाई थीं, एक कम आई।",
              "{items} cheezen mangvaai theen, ek kam aayi.",
              "{items} items were ordered, and one came short."),
        ),
        L(
            V("{dish} ठंडा हो चुका था, खाने लायक़ नहीं था।",
              "{dish} thanda ho chuka tha, khaane laayak nahin tha.",
              "The {dish} had gone cold and was not fit to eat."),
            V("{missing} बनता है, नहीं, सॉरी, उससे थोड़ा ज़्यादा बनता है।",
              "{missing} banta hai, nahin, sorry, usse thoda zyaada banta hai.",
              "It comes to {missing} — no, sorry, slightly more than that."),
        ),
        OPT(
            V("ऐप पर समय {time} दिखाया गया था।",
              "App par samay {time} dikhaaya gaya tha.",
              "The app showed the time as {time}."),
            V("डिलीवरी वाले ने भी माना कि देर हो गई।",
              "Delivery waale ne bhi maana ki der ho gayi.",
              "The delivery man also admitted it was late."),
        ),
        L(
            V("पता साफ़ लिखा था, न फ़ोन बंद था।",
              "Pata saaf likha tha, na phone band tha.",
              "The address was clearly written, and the phone was not off."),
            V("{apartment} के गेट पर नाम भी लिखा है।",
              "{apartment} ke gate par naam bhi likha hai.",
              "The name is written at the gate of {apartment} too."),
        ),
        OPT(
            V("ऐप पर शिकायत डाली, जवाब में माफ़ी आ गई।",
              "App par shikaayat daali, jawaab mein maafi aa gayi.",
              "I put a complaint on the app and got an apology in reply."),
            V("पर पैसा वापस करने की कोई बात नहीं हुई।",
              "Par paisa waapas karne ki koi baat nahin hui.",
              "But there was no talk of returning the money."),
        ),
        OPT(
            V("{locality} में {shop} से पहले भी मँगवाता रहा हूँ।",
              "{locality} mein {shop} se pehle bhi mangvaata raha hoon.",
              "I have ordered from {shop} in {locality} before."),
            V("पहले कभी ऐसा नहीं हुआ था।",
              "Pehle kabhi aisa nahin hua tha.",
              "It had never happened like this before."),
        ),
        OPT(
            V("{missing} लौटा दीजिए, बाक़ी की कोई शिकायत नहीं।",
              "{missing} lauta dijiye, baaki ki koi shikaayat nahin.",
              "Return {missing} and I have no complaint about the rest."),
            V("अगली बार समय का ध्यान रखिएगा, इतना काफ़ी है।",
              "Agli baar samay ka dhyaan rakhiyega, itna kaafi hai.",
              "Just mind the timing next time; that is enough."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं लौटा, तो मैं ऐप हटा {g_dunga}।",
              "Agar {days} din mein paisa nahin lauta, to main app hata {g_dunga}.",
              "If the money does not come back within {days} days, I will remove the app."),
            V("अगर {missing} वापस आ जाए, तो बात यहीं ख़त्म हो जाएगी।",
              "Agar {missing} waapas aa jaaye, to baat yahin khatm ho jaayegi.",
              "If {missing} comes back, the matter will end here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {order} पर क्या करेंगे।",
              "Kripya {phone} par bata dijiye ki {order} par kya karenge.",
              "Please tell me on {phone} what you will do about {order}."),
            V("पैसा लौटते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa lautte hi {phone} par khabar kar dijiye.",
              "As soon as the money is returned, let me know on {phone}."),
        ),
    ])


def b_bulkcater(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), dish=S.pick(rng, E.DISH),
        sweet=S.pick(rng, E.SWEET), locality=S.pick(rng, E.LOCALITY),
        guests=small(rng.choice([120, 200, 350, 500])),
        rate=rupees(rng.choice([280, 380, 520, 700])),
        total=rupees(rng.choice([56000, 84000, 140000])),
        advance=rupees(rng.choice([10000, 18000, 30000])),
        ref=S.numeric_code(rng, 6, [3, 3], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([7, 8, 9]), rng.choice([0, 30]), "raat"),
        days=small(rng.choice([5, 7, 10])), **g)


sc_bulkcater = Scenario(
    "catering_order", "Settling a catering order for a function",
    ["amounts", "numbers", "times", "products", "negation", "condition"],
    b_bulkcater,
    [
        L(
            V("{greet}, {name} {g_bol}, एक समारोह का खाना तय करना है।",
              "{greet}, {name} {g_bol}, ek samaaroh ka khaana tay karna hai.",
              "{greet}, this is {name}; I need to arrange catering for a function."),
            V("{greet}, मैं {name} {g_bol} {locality} से, {d1} को कार्यक्रम है।",
              "{greet}, main {name} {g_bol} {locality} se, {d1} ko kaaryakram hai.",
              "{greet}, this is {name} from {locality}; the function is on {d1}."),
            V("क़रीब {guests} मेहमान आएँगे, उसी हिसाब से चाहिए।",
              "Kareeb {guests} mehmaan aayenge, usi hisaab se chaahiye.",
              "About {guests} guests will come, and it should be sized for that."),
            V("{name} {g_bol}, {rate} प्रति थाली सुना है।",
              "{name} {g_bol}, {rate} prati thaali suna hai.",
              "This is {name}; I hear it is {rate} a plate."),
        ),
        L(
            V("{guests} लोगों का खाना चाहिए, {d1} को {time} से।",
              "{guests} logon ka khaana chaahiye, {d1} ko {time} se.",
              "Food is needed for {guests} people, from {time} on {d1}."),
            V("{rate} के हिसाब से कुल {total} बनेगा, यही सही है?",
              "{rate} ke hisaab se kul {total} banega, yahi sahi hai?",
              "At {rate} the total will be {total}; is that right?"),
        ),
        L(
            V("खाने में {dish} और मिठाई में {sweet} ज़रूर रखिएगा।",
              "Khaane mein {dish} aur mithaai mein {sweet} zaroor rakhiyega.",
              "Do keep {dish} in the meal and {sweet} among the sweets."),
            V("बाक़ी मेन्यू आप जैसा ठीक समझें, वैसा रख लीजिए।",
              "Baaki menu aap jaisa theek samjhen, waisa rakh lijiye.",
              "For the rest of the menu, arrange it as you think best."),
        ),
        OPT(
            V("{locality} में ही जगह है, गली थोड़ी सँकरी है।",
              "{locality} mein hi jagah hai, gali thodi sankri hai.",
              "The venue is in {locality}, and the lane is a little narrow."),
            V("सामान एक दिन पहले आ जाए तो अच्छा रहेगा।",
              "Saamaan ek din pehle aa jaaye to achchha rahega.",
              "It would be good if the material came a day earlier."),
        ),
        L(
            V("{guests} से ज़्यादा लोग नहीं होंगे, यह पक्का है।",
              "{guests} se zyaada log nahin honge, yah pakka hai.",
              "There will not be more than {guests} people; that is certain."),
            V("न कोई नॉनवेज चाहिए, न कोई अलग रसोई।",
              "Na koi nonveg chaahiye, na koi alag rasoi.",
              "No non-vegetarian is wanted, and no separate kitchen."),
        ),
        OPT(
            V("{advance} अभी दे {g_dunga}, बाक़ी काम के बाद।",
              "{advance} abhi de {g_dunga}, baaki kaam ke baad.",
              "I will pay {advance} now and the rest after the work."),
            V("बर्तन और परोसने वाले आपके ही रहेंगे न?",
              "Bartan aur parosne waale aapke hi rahenge na?",
              "The utensils and servers will be yours, will they not?"),
        ),
        OPT(
            V("पानी और गैस का इंतज़ाम घर से हो जाएगा।",
              "Paani aur gas ka intazaam ghar se ho jaayega.",
              "Water and gas will be arranged from the house."),
            V("बिजली भी वहीं मिल जाएगी, दिक़्क़त नहीं होगी।",
              "Bijli bhi wahin mil jaayegi, dikkat nahin hogi.",
              "Electricity is available there too; there will be no trouble."),
        ),
        OPT(
            V("अगर मेहमान बढ़ गए, तो {d2} तक बता {g_dunga}।",
              "Agar mehmaan badh gaye, to {d2} tak bata {g_dunga}.",
              "If the guests increase, I will tell you by {d2}."),
            V("उसके बाद बदलना मुश्किल होगा, यह मैं {g_samajhta} हूँ।",
              "Uske baad badalna mushkil hoga, yah main {g_samajhta} hoon.",
              "After that changing it would be hard; I understand that."),
        ),
        L(
            V("अगर {days} दिन में तय नहीं हुआ, तो मुझे कहीं और देखना पड़ेगा।",
              "Agar {days} din mein tay nahin hua, to mujhe kahin aur dekhna padega.",
              "If it is not settled within {days} days, I will have to look elsewhere."),
            V("अगर {total} में सब आ जाए, तो मैं आज ही {advance} दे {g_dunga}।",
              "Agar {total} mein sab aa jaaye, to main aaj hi {advance} de {g_dunga}.",
              "If everything is covered within {total}, I will pay {advance} today."),
        ),
        L(
            V("कृपया {phone} पर मेन्यू और हिसाब {ref} भिजवा दीजिए।",
              "Kripya {phone} par menu aur hisaab {ref} bhijva dijiye.",
              "Please send the menu and the estimate {ref} to {phone}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


def b_milkbooth(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 18)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        city=S.pick(rng, E.CITY),
        rate=rupees(rng.choice([56, 62, 70, 78])),
        packets=small(rng.choice([2, 3, 4])),
        short=rupees(rng.choice([80, 140, 220])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([6, 7]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([3, 5, 7])),
        missed=small(rng.choice([4, 6, 9])), **g)


sc_milkbooth = Scenario(
    "milk_booth", "A milk booth opening late and running out",
    ["times", "amounts", "numbers", "places", "negation", "condition"],
    b_milkbooth,
    [
        L(
            V("{greet}, {name} {g_bol} {locality} से, दूध बूथ की शिकायत है।",
              "{greet}, {name} {g_bol} {locality} se, doodh booth ki shikaayat hai.",
              "{greet}, this is {name} from {locality}; I have a complaint about the milk booth."),
            V("{greet}, मैं {name} {g_bol}, रोज़ {packets} पैकेट {g_leta} हूँ।",
              "{greet}, main {name} {g_bol}, roz {packets} packet {g_leta} hoon.",
              "{greet}, this is {name}; I take {packets} packets daily."),
            V("बूथ {time} पर खुलना चाहिए, पर देर से खुलता है।",
              "Booth {time} par khulna chaahiye, par der se khulta hai.",
              "The booth should open at {time}, but it opens late."),
            V("{name} {g_bol}, {missed} दिन तो दूध मिला ही नहीं।",
              "{name} {g_bol}, {missed} din to doodh mila hi nahin.",
              "This is {name}; on {missed} days there was no milk at all."),
        ),
        L(
            V("कार्ड संख्या {ref} है और रोज़ {packets} पैकेट तय हैं।",
              "Card sankhya {ref} hai aur roz {packets} packet tay hain.",
              "The card number is {ref} and {packets} packets a day are fixed."),
            V("भाव {rate} प्रति पैकेट है, पहले ही भर {g_chuka} हूँ।",
              "Bhaav {rate} prati packet hai, pehle hi bhar {g_chuka} hoon.",
              "The rate is {rate} a packet, and I have paid in advance."),
        ),
        L(
            V("{missed} दिन का हिसाब लगाएँ, तो क़रीब {short} बनता है।",
              "{missed} din ka hisaab lagaayen, to kareeb {short} banta hai.",
              "Counting {missed} days, it comes to about {short}."),
            V("वह रक़म अगले महीने में जुड़नी चाहिए।",
              "Wah rakam agle mahine mein judni chaahiye.",
              "That amount should be adjusted into next month."),
        ),
        OPT(
            V("घर में बच्चे हैं, सुबह दूध चाहिए ही होता है।",
              "Ghar mein bachche hain, subah doodh chaahiye hi hota hai.",
              "There are children at home, and milk is needed in the morning."),
            V("न मिलने पर बाज़ार से महँगा लेना पड़ता है।",
              "Na milne par baazaar se mehnga lena padta hai.",
              "When it is not available, it has to be bought dearer in the market."),
        ),
        L(
            V("मैंने न कभी देर से पैसा दिया, न कोई शिकायत की।",
              "Maine na kabhi der se paisa diya, na koi shikaayat ki.",
              "I have never paid late, nor complained before."),
            V("{ref} पर पिछले महीनों का हिसाब साफ़ रहा है।",
              "{ref} par pichhle maheenon ka hisaab saaf raha hai.",
              "The account on {ref} has been clear in past months."),
        ),
        OPT(
            V("{locality} में और लोगों का भी यही कहना है।",
              "{locality} mein aur logon ka bhi yahi kehna hai.",
              "Others in {locality} say the same thing."),
            V("सबने मिलकर {d1} को लिखित में दिया था।",
              "Sabne milkar {d1} ko likhit mein diya tha.",
              "We all gave it in writing together on {d1}."),
        ),
        OPT(
            V("{shop} से पूछा तो कहा गया कि गाड़ी देर से आती है।",
              "{shop} se poochha to kaha gaya ki gaadi der se aati hai.",
              "When I asked at {shop}, I was told the van comes late."),
            V("पर {city} में बाक़ी बूथ समय पर खुलते हैं।",
              "Par {city} mein baaki booth samay par khulte hain.",
              "But the other booths in {city} open on time."),
        ),
        OPT(
            V("अगर पैकेट कम आते हैं, तो पहले बता दिया जाए।",
              "Agar packet kam aate hain, to pehle bata diya jaaye.",
              "If fewer packets are coming, let it be said in advance."),
            V("तब हम दूसरा इंतज़ाम कर {g_lunga}।",
              "Tab hum doosra intazaam kar {g_lunga}.",
              "Then I will make another arrangement."),
        ),
        L(
            V("अगर {days} दिन में समय ठीक नहीं हुआ, तो मैं कार्ड बंद करवा {g_dunga}।",
              "Agar {days} din mein samay theek nahin hua, to main card band karva {g_dunga}.",
              "If the timing is not fixed within {days} days, I will close the card."),
            V("अगर {short} अगले महीने में जुड़ जाए, तो बात यहीं ख़त्म।",
              "Agar {short} agle mahine mein jud jaaye, to baat yahin khatm.",
              "If {short} is adjusted into next month, the matter ends here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या किया जाएगा।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kiya jaayega.",
              "Please tell me on {phone} what will be done about {ref}."),
            V("कुछ तय हो जाए तो {phone} पर ख़बर कर दीजिए।",
              "Kuch tay ho jaaye to {phone} par khabar kar dijiye.",
              "Once something is settled, let me know on {phone}."),
        ),
    ])


def b_watercan(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 2, 15)
    return dict(
        name=name, shop=S.pick(rng, E.SHOP), apartment=S.pick(rng, E.APARTMENT),
        locality=S.pick(rng, E.LOCALITY), company=S.pick(rng, E.COMPANY),
        rate=rupees(rng.choice([40, 55, 70, 90])),
        deposit=rupees(rng.choice([300, 500, 800])),
        cans=small(rng.choice([3, 5, 8])),
        ref=S.numeric_code(rng, 5, [5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        time=clock(rng.choice([10, 11, 12]), rng.choice([0, 30]), "subah"),
        days=small(rng.choice([2, 3, 5])), **g)


sc_watercan = Scenario(
    "water_cans", "Drinking-water cans delivered dirty and short",
    ["amounts", "numbers", "times", "products", "negation", "self-correction"],
    b_watercan,
    [
        L(
            V("{greet}, {name} {g_bol}, पानी के कैन में दिक़्क़त है।",
              "{greet}, {name} {g_bol}, paani ke can mein dikkat hai.",
              "{greet}, this is {name}; there is a problem with the water cans."),
            V("{greet}, मैं {name} {g_bol} {apartment} से, खाता {ref} है।",
              "{greet}, main {name} {g_bol} {apartment} se, khaata {ref} hai.",
              "{greet}, this is {name} from {apartment}; the account is {ref}."),
            V("{d1} को {cans} कैन मँगवाए थे, दो गंदे निकले।",
              "{d1} ko {cans} can mangvaae the, do gande nikle.",
              "I ordered {cans} cans on {d1}, and two came out dirty."),
            V("{name} {g_bol}, मुहर भी टूटी हुई थी।",
              "{name} {g_bol}, muhar bhi tooti hui thi.",
              "This is {name}; the seal was broken as well."),
        ),
        L(
            V("खाता {ref} है और एक कैन {rate} का पड़ता है।",
              "Khaata {ref} hai aur ek can {rate} ka padta hai.",
              "The account is {ref} and each can costs {rate}."),
            V("{deposit} जमानत के तौर पर पहले से जमा है।",
              "{deposit} zamaanat ke taur par pehle se jama hai.",
              "{deposit} is already lying as a deposit."),
        ),
        L(
            V("पानी में तलछट दिख रही थी, पीने लायक़ नहीं था।",
              "Paani mein talchhat dikh rahi thi, peene laayak nahin tha.",
              "There was sediment visible in the water; it was not fit to drink."),
            V("दो गंदे थी, नहीं, सॉरी, एक और में भी वही दिक़्क़त थी।",
              "Do gande the, nahin, sorry, ek aur mein bhi wahi dikkat thi.",
              "Two were dirty — no, sorry, one more had the same problem."),
        ),
        OPT(
            V("घर में बच्चे और बुज़ुर्ग दोनों हैं।",
              "Ghar mein bachche aur buzurg donon hain.",
              "There are both children and elderly people at home."),
            V("ऐसा पानी देने से तबीयत बिगड़ सकती है।",
              "Aisa paani dene se tabiyat bigad sakti hai.",
              "Giving such water could make somebody ill."),
        ),
        L(
            V("कैन मैंने अपने सामने ही उतरवाए थे।",
              "Can maine apne saamne hi utarvaae the.",
              "I had the cans unloaded in front of me."),
            V("न किसी ने खोला, न कहीं रास्ते में रखा।",
              "Na kisi ne khola, na kahin raaste mein rakha.",
              "Nobody opened them, and they were not left anywhere on the way."),
        ),
        OPT(
            V("{company} का नाम कैन पर छपा है।",
              "{company} ka naam can par chhapa hai.",
              "{company}'s name is printed on the can."),
            V("फिर भी गुणवत्ता ऐसी हो, यह ठीक नहीं।",
              "Phir bhi gunvatta aisi ho, yah theek nahin.",
              "That the quality is still like this is not right."),
        ),
        OPT(
            V("{locality} में बाक़ी घरों में भी यही शिकायत है।",
              "{locality} mein baaki gharon mein bhi yahi shikaayat hai.",
              "The other houses in {locality} have the same complaint."),
            V("{shop} से कहा तो बदलने का वादा किया था।",
              "{shop} se kaha to badalne ka waada kiya tha.",
              "When I told {shop}, they promised to replace them."),
        ),
        OPT(
            V("{time} तक कोई बदलने नहीं आया।",
              "{time} tak koi badalne nahin aaya.",
              "Nobody came to replace them by {time}."),
            V("पैसा वापस नहीं चाहिए, बस साफ़ पानी मिले।",
              "Paisa waapas nahin chaahiye, bas saaf paani mile.",
              "I do not want the money back; I just want clean water."),
        ),
        L(
            V("अगर {days} दिन में कैन नहीं बदले, तो मैं सप्लाई बंद करवा {g_dunga}।",
              "Agar {days} din mein can nahin badle, to main supply band karva {g_dunga}.",
              "If the cans are not replaced within {days} days, I will stop the supply."),
            V("अगर {cans} साफ़ मिल जाएँ, तो कोई शिकायत नहीं रहेगी।",
              "Agar {cans} saaf mil jaayen, to koi shikaayat nahin rahegi.",
              "If I get {cans} clean ones, there will be no complaint."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर कब आएँगे।",
              "Kripya {phone} par bata dijiye ki {ref} par kab aayenge.",
              "Please tell me on {phone} when you will come for {ref}."),
            V("आदमी चलते ही {phone} पर कॉल कर दीजिए।",
              "Aadmi chalte hi {phone} par call kar dijiye.",
              "As soon as the man sets off, call me on {phone}."),
        ),
    ])


SCENARIOS = [sc_delivery, sc_bulkcater, sc_milkbooth, sc_watercan]
