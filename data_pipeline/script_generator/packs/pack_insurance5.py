# Insurance, fifth set: mobile cover, livestock policy, group cover, shop fire cover.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_mobileins(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 3, 16)
    return dict(
        name=name, city=S.pick(rng, E.CITY), insurer=S.pick(rng, E.INSURER),
        gadget=S.pick(rng, E.GADGET), shop=S.pick(rng, E.SHOP),
        price=rupees(rng.choice([18000, 26000, 34000])),
        premium=rupees(rng.choice([1200, 1800, 2400])),
        policy=S.alpha_code(rng, 3, 7, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([3, 5, 7])), **g)


sc_mobileins = Scenario(
    "gadget_cover", "A gadget screen claim refused on a technicality",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_mobileins,
    [
        L(
            V("{greet}, {name} {g_bol}, परदे का दावा मना कर दिया गया।",
              "{greet}, {name} {g_bol}, parde ka daava mana kar diya gaya.",
              "{greet}, this is {name}; the screen claim has been refused."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} meri hai.",
              "{greet}, this is {name} from {city}; policy {policy} is mine."),
            V("{d1} को {gadget} हाथ से गिर गया था।",
              "{d1} ko {gadget} haath se gir gaya tha.",
              "On {d1} the {gadget} slipped out of my hand."),
            V("{name} {g_bol}, {premium} का बीमा लिया था, फिर भी मना।",
              "{name} {g_bol}, {premium} ka beema liya tha, phir bhi mana.",
              "This is {name}; I had bought cover for {premium} and still it is refused."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और {insurer} की है।",
              "Policy sankhya {policy} hai aur {insurer} ki hai.",
              "The policy number is {policy} and it is from {insurer}."),
            V("{gadget} {shop} से {price} में लिया था।",
              "{gadget} {shop} se {price} mein liya tha.",
              "I bought the {gadget} from {shop} for {price}."),
        ),
        L(
            V("कारण लिखा है कि देर से सूचना दी।",
              "Kaaran likha hai ki der se soochna di.",
              "The reason given is that the intimation was late."),
            V("जबकि उसी दिन ऐप पर दर्ज किया था।",
              "Jabki usi din app par darj kiya tha.",
              "Whereas I logged it on the app that very day."),
        ),
        OPT(
            V("ऐप का स्क्रीनशॉट मेरे पास है।",
              "App ka screenshot mere paas hai.",
              "I have the screenshot from the app."),
            V("उस पर {d1} की तारीख़ दिखती है।",
              "Us par {d1} ki taareekh dikhti hai.",
              "It shows the date {d1}."),
        ),
        L(
            V("न पानी लगा, न जान-बूझकर गिराया।",
              "Na paani laga, na jaan-boojhkar giraaya.",
              "It did not get wet, and it was not dropped on purpose."),
            V("{policy} में परदा टूटना शामिल है।",
              "{policy} mein parda tootna shaamil hai.",
              "A broken screen is included in {policy}."),
        ),
        OPT(
            V("मरम्मत का हिसाब भी भेज दिया था।",
              "Marammat ka hisaab bhi bhej diya tha.",
              "I had also sent the repair estimate."),
            V("उस पर कोई जवाब नहीं आया।",
              "Us par koi jawaab nahin aaya.",
              "No reply came on that."),
        ),
        OPT(
            V("अगर पूरा पैसा न मिले, तो आधा दे दीजिए।",
              "Agar poora paisa na mile, to aadha de dijiye.",
              "If the full amount cannot come, give half."),
            V("बाक़ी मैं ख़ुद भर {g_dunga}।",
              "Baaki main khud bhar {g_dunga}.",
              "I will cover the rest myself."),
        ),
        OPT(
            V("काम के लिए वही फ़ोन इस्तेमाल {g_karta} हूँ।",
              "Kaam ke liye wahi phone istemaal {g_karta} hoon.",
              "I use that very phone for work."),
            V("टूटे परदे से काम नहीं चलता।",
              "Toote parde se kaam nahin chalta.",
              "A broken screen does not serve."),
        ),
        L(
            V("अगर {days} दिन में दावा नहीं खुला, तो मैं लोकपाल जा {g_jaunga}।",
              "Agar {days} din mein daava nahin khula, to main lokpaal ja {g_jaunga}.",
              "If the claim is not reopened within {days} days, I will go to the ombudsman."),
            V("अगर {policy} पर दोबारा जाँच हो जाए, तो बात साफ़ हो जाएगी।",
              "Agar {policy} par dobaara jaanch ho jaaye, to baat saaf ho jaayegi.",
              "If {policy} is looked at again, the matter will be clear."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि क्या काग़ज़ चाहिए।",
              "Kripya {phone} par bata dijiye ki kya kaagaz chaahiye.",
              "Please tell me on {phone} what papers are needed."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_cattleins(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 20)
    return dict(
        name=name, village=S.pick(rng, E.VILLAGE), city=S.pick(rng, E.CITY),
        insurer=S.pick(rng, E.INSURER), bank=S.pick(rng, E.BANK),
        sum_assured=rupees(rng.choice([25000, 40000, 60000])),
        premium=rupees(rng.choice([900, 1400, 2000])),
        policy=S.alpha_code(rng, 2, 8, style=st),
        tag=S.numeric_code(rng, 8, [4, 4], style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        months=small(rng.choice([2, 3, 4])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_cattleins = Scenario(
    "livestock_claim", "A livestock insurance claim pending after a loss",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_cattleins,
    [
        L(
            V("{greet}, {name} {g_bol}, पशु बीमा का दावा अब तक नहीं निपटा।",
              "{greet}, {name} {g_bol}, pashu beema ka daava ab tak nahin nipta.",
              "{greet}, this is {name}; the livestock insurance claim is still not settled."),
            V("{greet}, मैं {name} {g_bol} {village} से, पॉलिसी {policy} मेरी है।",
              "{greet}, main {name} {g_bol} {village} se, policy {policy} meri hai.",
              "{greet}, this is {name} from {village}; policy {policy} is mine."),
            V("{d1} को भैंस मर गई थी, उसी दिन सूचना दी थी।",
              "{d1} ko bhains mar gayi thi, usi din soochna di thi.",
              "The buffalo died on {d1} and I gave intimation the same day."),
            V("{name} {g_bol}, {months} महीने हो गए, पैसा नहीं आया।",
              "{name} {g_bol}, {months} maheene ho gaye, paisa nahin aaya.",
              "This is {name}; {months} months have passed and no money has come."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और बीमा रक़म {sum_assured} है।",
              "Policy sankhya {policy} hai aur beema rakam {sum_assured} hai.",
              "The policy number is {policy} and the sum assured is {sum_assured}."),
            V("कान का टैग {tag} है, वह भी जमा कर दिया था।",
              "Kaan ka tag {tag} hai, wah bhi jama kar diya tha.",
              "The ear tag is {tag} and I handed that in too."),
        ),
        L(
            V("पशु चिकित्सक की रिपोर्ट भी लगा दी थी।",
              "Pashu chikitsak ki report bhi laga di thi.",
              "I had also attached the veterinary report."),
            V("{premium} का प्रीमियम हर साल समय पर भरा था।",
              "{premium} ka premium har saal samay par bhara tha.",
              "I had paid the premium of {premium} on time every year."),
        ),
        OPT(
            V("{bank} से क़र्ज़ लेकर भैंस ख़रीदी थी।",
              "{bank} se karz lekar bhains khareedi thi.",
              "I had bought the buffalo with a loan from {bank}."),
            V("किस्त अब भी जा रही है।",
              "Kist ab bhi ja rahi hai.",
              "The instalment is still going out."),
        ),
        L(
            V("न टैग गुम हुआ, न कोई काग़ज़ छूटा।",
              "Na tag gum hua, na koi kaagaz chhoota.",
              "The tag was not lost and no paper was missed."),
            V("{policy} पर सब जमा दिख रहा है।",
              "{policy} par sab jama dikh raha hai.",
              "Everything shows as submitted on {policy}."),
        ),
        OPT(
            V("दूध से घर का ख़र्च चलता था।",
              "Doodh se ghar ka kharch chalta tha.",
              "The household ran on the milk."),
            V("अब वह आमदनी बंद हो गई है।",
              "Ab wah aamdani band ho gayi hai.",
              "Now that income has stopped."),
        ),
        OPT(
            V("अगर कोई जाँच करने आना चाहे, तो आ जाए।",
              "Agar koi jaanch karne aana chaahe, to aa jaaye.",
              "If somebody wants to come and investigate, let them come."),
            V("गाँव में सब लोग गवाह हैं।",
              "Gaanv mein sab log gawaah hain.",
              "Everybody in the village is a witness."),
        ),
        OPT(
            V("{sum_assured} से दूसरी भैंस लेनी है।",
              "{sum_assured} se doosri bhains leni hai.",
              "Another buffalo has to be bought with {sum_assured}."),
            V("बिना उसके काम नहीं चलेगा।",
              "Bina uske kaam nahin chalega.",
              "Without it we cannot manage."),
        ),
        L(
            V("अगर {days} दिन में पैसा नहीं आया, तो मुझे {bank} में बताना पड़ेगा।",
              "Agar {days} din mein paisa nahin aaya, to mujhe {bank} mein bataana padega.",
              "If the money does not come within {days} days, I will have to tell {bank}."),
            V("अगर {d2} तक दावा निपट जाए, तो बहुत राहत होगी।",
              "Agar {d2} tak daava nipat jaaye, to bahut raahat hogi.",
              "If the claim is settled by {d2}, it will be a great relief."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} कहाँ रुका है।",
              "Kripya {phone} par bata dijiye ki {policy} kahaan ruka hai.",
              "Please tell me on {phone} where {policy} is held up."),
            V("पैसा जाते ही {phone} पर ख़बर कर दीजिए।",
              "Paisa jaate hi {phone} par khabar kar dijiye.",
              "As soon as the money goes out, let me know on {phone}."),
        ),
    ])


def b_groupcover(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), company=S.pick(rng, E.COMPANY),
        insurer=S.pick(rng, E.INSURER), hospital=S.pick(rng, E.HOSPITAL),
        cover=S.lakh_amount(rng, 2, 6)[0],
        bill=rupees(rng.choice([42000, 68000, 95000])),
        policy=S.alpha_code(rng, 3, 7, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        days=small(rng.choice([3, 5, 7])), **g)


sc_groupcover = Scenario(
    "group_cover", "A workplace group cover not accepted at the hospital desk",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_groupcover,
    [
        L(
            V("{greet}, {name} {g_bol}, दफ़्तर का समूह बीमा अस्पताल ने नहीं माना।",
              "{greet}, {name} {g_bol}, daftar ka samooh beema aspataal ne nahin maana.",
              "{greet}, this is {name}; the hospital did not accept my workplace group cover."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} meri hai.",
              "{greet}, this is {name} from {city}; policy {policy} is mine."),
            V("{d1} को {hospital} में भर्ती होना था।",
              "{d1} ko {hospital} mein bharti hona tha.",
              "On {d1} I had to be admitted at {hospital}."),
            V("{name} {g_bol}, {company} में काम {g_karta} हूँ, कार्ड दिखाया था।",
              "{name} {g_bol}, {company} mein kaam {g_karta} hoon, card dikhaaya tha.",
              "This is {name}; I work at {company} and showed the card."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और {insurer} की है।",
              "Policy sankhya {policy} hai aur {insurer} ki hai.",
              "The policy number is {policy} and it is from {insurer}."),
            V("बीमा {cover} तक का है।",
              "Beema {cover} tak ka hai.",
              "The cover goes up to {cover}."),
        ),
        L(
            V("अस्पताल ने {bill} का बिल नक़द माँगा।",
              "Aspataal ne {bill} ka bill nakad maanga.",
              "The hospital asked for the {bill} bill in cash."),
            V("कहा कि मंज़ूरी नहीं आई।",
              "Kaha ki manzoori nahin aayi.",
              "They said no approval had come through."),
        ),
        OPT(
            V("दफ़्तर से भी फ़ोन करवाया था।",
              "Daftar se bhi phone karvaaya tha.",
              "I even had the office ring up."),
            V("फिर भी बात नहीं बनी।",
              "Phir bhi baat nahin bani.",
              "Still nothing came of it."),
        ),
        L(
            V("न मेरा नाम सूची से हटा है, न प्रीमियम बाक़ी है।",
              "Na mera naam soochi se hata hai, na premium baaki hai.",
              "My name has not been removed from the list, and no premium is pending."),
            V("वेतन से हर महीने कटता है।",
              "Vetan se har maheene katta hai.",
              "It is deducted from my salary every month."),
        ),
        OPT(
            V("उधार लेकर पैसा जमा करना पड़ा।",
              "Udhaar lekar paisa jama karna pada.",
              "I had to borrow money to pay it."),
            V("अब वह लौटाना है।",
              "Ab wah lautaana hai.",
              "Now that has to be repaid."),
        ),
        OPT(
            V("अगर नक़द वापसी का रास्ता हो, तो बता दीजिए।",
              "Agar nakad waapsi ka raasta ho, to bata dijiye.",
              "If there is a route for reimbursement, do tell me."),
            V("बिल और पर्चियाँ सब मेरे पास हैं।",
              "Bill aur parchiyaan sab mere paas hain.",
              "I have all the bills and slips."),
        ),
        OPT(
            V("{company} के और लोगों के साथ भी यही हुआ है।",
              "{company} ke aur logon ke saath bhi yahi hua hai.",
              "The same thing has happened to others at {company}."),
            V("इसलिए दिक़्क़त मेरी अकेली नहीं है।",
              "Isliye diqqat meri akeli nahin hai.",
              "So the problem is not mine alone."),
        ),
        L(
            V("अगर {days} दिन में वापसी शुरू नहीं हुई, तो मैं नियामक को लिख {g_dunga}।",
              "Agar {days} din mein waapsi shuru nahin hui, to main niyaamak ko likh {g_dunga}.",
              "If the reimbursement does not start within {days} days, I will write to the regulator."),
            V("अगर {policy} पर {bill} लौट जाए, तो मुझे कोई शिकायत नहीं।",
              "Agar {policy} par {bill} laut jaaye, to mujhe koi shikaayat nahin.",
              "If {bill} is reimbursed under {policy}, I have no complaint."),
        ),
        L(
            V("कृपया {phone} पर काग़ज़ों की सूची भेज दीजिए।",
              "Kripya {phone} par kaagazon ki soochi bhej dijiye.",
              "Please send the list of papers to {phone}."),
            V("{d2} तक {phone} पर जवाब दे दीजिए।",
              "{d2} tak {phone} par jawaab de dijiye.",
              "Reply on {phone} by {d2}."),
        ),
    ])


def b_shopfire(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 4, 22)
    return dict(
        name=name, city=S.pick(rng, E.CITY), insurer=S.pick(rng, E.INSURER),
        shop=S.pick(rng, E.SHOP), locality=S.pick(rng, E.LOCALITY),
        cover=S.lakh_amount(rng, 3, 9)[0],
        loss=S.lakh_amount(rng, 1, 5)[0],
        premium=rupees(rng.choice([4800, 7200, 9600])),
        policy=S.alpha_code(rng, 2, 8, style=st),
        phone=S.phone(rng, st), d1=d1, d2=d2,
        weeks=small(rng.choice([3, 5, 7])),
        days=small(rng.choice([7, 10, 15])), **g)


sc_shopfire = Scenario(
    "shop_fire_claim", "A shop fire claim with the surveyor not yet appointed",
    ["organisations", "amounts", "dates", "digits", "negation", "condition"],
    b_shopfire,
    [
        L(
            V("{greet}, {name} {g_bol}, दुकान में आग का दावा अटका है।",
              "{greet}, {name} {g_bol}, dukaan mein aag ka daava atka hai.",
              "{greet}, this is {name}; the claim for the fire in my shop is stuck."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} मेरी है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} meri hai.",
              "{greet}, this is {name} from {city}; policy {policy} is mine."),
            V("{d1} को रात में शॉर्ट सर्किट से आग लगी थी।",
              "{d1} ko raat mein short circuit se aag lagi thi.",
              "On the night of {d1} a short circuit started a fire."),
            V("{name} {g_bol}, {weeks} हफ़्ते हो गए, सर्वेयर नहीं आया।",
              "{name} {g_bol}, {weeks} hafte ho gaye, surveyor nahin aaya.",
              "This is {name}; {weeks} weeks have passed and no surveyor has come."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और बीमा {cover} तक का है।",
              "Policy sankhya {policy} hai aur beema {cover} tak ka hai.",
              "The policy number is {policy} and the cover goes up to {cover}."),
            V("दुकान {locality} में है, {shop} के नाम से चलती है।",
              "Dukaan {locality} mein hai, {shop} ke naam se chalti hai.",
              "The shop is in {locality} and runs under the name {shop}."),
        ),
        L(
            V("नुक़सान क़रीब {loss} का हुआ है।",
              "Nuqsaan kareeb {loss} ka hua hai.",
              "The loss is about {loss}."),
            V("अग्निशमन विभाग की रिपोर्ट भी जमा कर दी थी।",
              "Agnishaman vibhaag ki report bhi jama kar di thi.",
              "I had also submitted the fire brigade report."),
        ),
        OPT(
            V("जला हुआ सामान वैसा ही पड़ा है।",
              "Jala hua saamaan waisa hi pada hai.",
              "The burnt stock is lying just as it was."),
            V("हटाने से मना किया गया था।",
              "Hataane se mana kiya gaya tha.",
              "I had been told not to move it."),
        ),
        L(
            V("न प्रीमियम बाक़ी था, न पॉलिसी निकली थी।",
              "Na premium baaki tha, na policy nikli thi.",
              "No premium was pending, and the policy had not lapsed."),
            V("{premium} हर साल समय पर भरा था।",
              "{premium} har saal samay par bhara tha.",
              "I had paid {premium} on time every year."),
        ),
        OPT(
            V("दुकान बंद है, कोई आमदनी नहीं है।",
              "Dukaan band hai, koi aamdani nahin hai.",
              "The shop is shut and there is no income."),
            V("किराया फिर भी देना पड़ रहा है।",
              "Kiraaya phir bhi dena pad raha hai.",
              "The rent still has to be paid."),
        ),
        OPT(
            V("अगर पूरा दावा तय न हो सके, तो कुछ अग्रिम दे दीजिए।",
              "Agar poora daava tay na ho sake, to kuch agrim de dijiye.",
              "If the full claim cannot be settled, release something on account."),
            V("उससे सफ़ाई का काम शुरू कर {g_dunga}।",
              "Usse safaai ka kaam shuru kar {g_dunga}.",
              "With that I will start the clearing work."),
        ),
        OPT(
            V("बिजली का सामान मैंने कंपनी से ही लगवाया था।",
              "Bijli ka saamaan maine company se hi lagvaaya tha.",
              "The electrical fittings had been installed by the company itself."),
            V("उसके बिल भी मेरे पास हैं।",
              "Uske bill bhi mere paas hain.",
              "I have those bills too."),
        ),
        L(
            V("अगर {days} दिन में सर्वेयर नहीं आया, तो मैं शिकायत ऊपर भेज {g_dunga}।",
              "Agar {days} din mein surveyor nahin aaya, to main shikaayat oopar bhej {g_dunga}.",
              "If the surveyor does not come within {days} days, I will send the complaint higher up."),
            V("अगर {d2} तक जाँच हो जाए, तो मैं दुकान खोल {g_paunga}।",
              "Agar {d2} tak jaanch ho jaaye, to main dukaan khol {g_paunga}.",
              "If the survey happens by {d2}, I will be able to reopen the shop."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि सर्वेयर कब आएगा।",
              "Kripya {phone} par bata dijiye ki surveyor kab aayega.",
              "Please tell me on {phone} when the surveyor will come."),
            V("तारीख़ तय हो जाए तो {phone} पर भेज दीजिए।",
              "Taareekh tay ho jaaye to {phone} par bhej dijiye.",
              "Once a date is fixed, send it to {phone}."),
        ),
    ])


SCENARIOS = [sc_mobileins, sc_cattleins, sc_groupcover, sc_shopfire]
