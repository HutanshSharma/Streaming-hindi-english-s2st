# Insurance, fourth set: agent changes, riders, two-wheeler cover, claim status.

import entities as E
import slots as S
from engine import L, OPT, Scenario, V
from hindi_num import clock, num, percent, rupees, small


def b_agent(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), agent=S.person(rng),
        city=S.pick(rng, E.CITY), locality=S.pick(rng, E.LOCALITY),
        premium=rupees(rng.choice([9000, 15000, 24000, 36000])),
        policy=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        years=small(rng.randrange(3, 14)),
        months=small(rng.randrange(2, 11)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_agent = Scenario(
    "agent_change", "An agent who has stopped responding before a renewal",
    ["organisations", "names", "amounts", "digits", "negation", "condition"],
    b_agent,
    [
        L(
            V("{greet}, {name} {g_bol}, अपना एजेंट बदलवाना है।",
              "{greet}, {name} {g_bol}, apna agent badalvaana hai.",
              "{greet}, this is {name}; I want my agent changed."),
            V("{greet}, मैं {name} {g_bol} {locality} से, पॉलिसी {policy} है।",
              "{greet}, main {name} {g_bol} {locality} se, policy {policy} hai.",
              "{greet}, this is {name} from {locality}; the policy is {policy}."),
            V("{agent} साहब {months} महीने से फ़ोन नहीं उठा रहे।",
              "{agent} saahab {months} mahine se phone nahin utha rahe.",
              "{agent} has not answered the phone for {months} months."),
            V("{name} {g_bol}, {d1} को नवीनीकरण है, कोई बताने वाला नहीं।",
              "{name} {g_bol}, {d1} ko naveeneekaran hai, koi bataane waala nahin.",
              "This is {name}; renewal is on {d1} and there is nobody to advise me."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और प्रीमियम {premium} सालाना है।",
              "Policy sankhya {policy} hai aur premium {premium} saalaana hai.",
              "The policy number is {policy} and the premium is {premium} a year."),
            V("{years} साल से यही पॉलिसी चल रही है, कभी नागा नहीं हुआ।",
              "{years} saal se yahi policy chal rahi hai, kabhi naaga nahin hua.",
              "This policy has run for {years} years without a single lapse."),
        ),
        L(
            V("{agent} के ज़रिए ही हर साल {g_bharta} आ {g_raha} हूँ।",
              "{agent} ke zariye hi har saal {g_bharta} aa {g_raha} hoon.",
              "I have been paying through {agent} every year."),
            V("अब न वे मिलते हैं, न कोई काग़ज़ भेजते हैं।",
              "Ab na we milte hain, na koi kaagaz bhejte hain.",
              "Now he neither meets me nor sends any papers."),
        ),
        OPT(
            V("{d2} तक प्रीमियम न गया, तो पॉलिसी बंद हो जाएगी।",
              "{d2} tak premium na gaya, to policy band ho jaayegi.",
              "If the premium does not go by {d2}, the policy will lapse."),
            V("{years} साल की बचत इसी में फँसी है।",
              "{years} saal ki bachat isi mein phansi hai.",
              "{years} years of savings are tied up in it."),
        ),
        L(
            V("{policy} पर कभी कोई दावा नहीं किया, न कोई विवाद है।",
              "{policy} par kabhi koi daava nahin kiya, na koi vivaad hai.",
              "No claim has ever been made on {policy}, and there is no dispute."),
            V("न मुझे {agent} से कोई शिकायत है, बस संपर्क नहीं हो रहा।",
              "Na mujhe {agent} se koi shikaayat hai, bas sampark nahin ho raha.",
              "I have no complaint against {agent}; there is simply no contact."),
        ),
        OPT(
            V("{city} के दफ़्तर में भी पूछ {g_chuka} हूँ।",
              "{city} ke daftar mein bhi poochh {g_chuka} hoon.",
              "I have asked at the office in {city} as well."),
            V("वहाँ कहा गया कि एजेंट से ही बात करनी होगी।",
              "Wahaan kaha gaya ki agent se hi baat karni hogi.",
              "There I was told it has to go through the agent."),
        ),
        OPT(
            V("अगर सीधे भरा जा सकता है, तो वही बता दीजिए।",
              "Agar seedha bhara ja sakta hai, to wahi bata dijiye.",
              "If it can be paid directly, just tell me that."),
            V("मुझे किसी एजेंट की ज़रूरत भी नहीं है।",
              "Mujhe kisi agent ki zaroorat bhi nahin hai.",
              "I do not even need an agent."),
        ),
        OPT(
            V("{premium} मैं आज ही भरने को तैयार हूँ।",
              "{premium} main aaj hi bharne ko taiyaar hoon.",
              "I am ready to pay {premium} today."),
            V("बस रसीद और काग़ज़ समय पर मिल जाएँ।",
              "Bas raseed aur kaagaz samay par mil jaayen.",
              "I only want the receipt and papers on time."),
        ),
        L(
            V("अगर {days} दिन में कुछ तय नहीं हुआ, तो पॉलिसी चली जाएगी।",
              "Agar {days} din mein kuch tay nahin hua, to policy chali jaayegi.",
              "If nothing is settled within {days} days, the policy will be lost."),
            V("अगर नया एजेंट लग जाए, तो मैं {d1} से पहले भर {g_dunga}।",
              "Agar naya agent lag jaaye, to main {d1} se pehle bhar {g_dunga}.",
              "If a new agent is assigned, I will pay before {d1}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर क्या करना है।",
              "Kripya {phone} par bata dijiye ki {policy} par kya karna hai.",
              "Please tell me on {phone} what is to be done on {policy}."),
            V("तय होते ही {phone} पर ख़बर कर दीजिए।",
              "Tay hote hi {phone} par khabar kar dijiye.",
              "As soon as it is settled, let me know on {phone}."),
        ),
    ])


def b_twowheeler(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 5, 30)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        shop=S.pick(rng, E.SHOP), reg=S.vehicle_reg(rng, st),
        claim=rupees(rng.choice([8000, 14000, 22000, 32000])),
        approved=rupees(rng.choice([3000, 6000, 11000])),
        policy=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        weeks=small(rng.randrange(2, 9)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_twowheeler = Scenario(
    "two_wheeler_claim", "A scooter repair claim settled far below the bill",
    ["amounts", "organisations", "digits", "numbers", "negation", "self-correction"],
    b_twowheeler,
    [
        L(
            V("{greet}, {name} {g_bol}, गाड़ी के दावे की बात है।",
              "{greet}, {name} {g_bol}, gaadi ke daave ki baat hai.",
              "{greet}, this is {name}; this is about a vehicle claim."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} hai.",
              "{greet}, this is {name} from {city}; the policy is {policy}."),
            V("{d1} को गाड़ी {reg} का हादसा हुआ था।",
              "{d1} ko gaadi {reg} ka haadsa hua tha.",
              "On {d1} the vehicle {reg} had an accident."),
            V("{name} {g_bol}, मरम्मत का बिल {claim} का बना था।",
              "{name} {g_bol}, marammat ka bill {claim} ka bana tha.",
              "This is {name}; the repair bill came to {claim}."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और गाड़ी {reg} है।",
              "Policy sankhya {policy} hai aur gaadi {reg} hai.",
              "The policy number is {policy} and the vehicle is {reg}."),
            V("{shop} में मरम्मत हुई थी, बिल वहीं का है।",
              "{shop} mein marammat hui thi, bill wahin ka hai.",
              "The repair was done at {shop}, and the bill is from there."),
        ),
        L(
            V("{claim} का बिल था, पर सिर्फ़ {approved} मंज़ूर हुआ।",
              "{claim} ka bill tha, par sirf {approved} manzoor hua.",
              "The bill was {claim}, and only {approved} was approved."),
            V("{approved} आया, नहीं, सॉरी, उससे भी कुछ कम आया था।",
              "{approved} aaya, nahin, sorry, usse bhi kuch kam aaya tha.",
              "{approved} came — no, sorry, even less than that had come."),
        ),
        OPT(
            V("हादसे की सूचना {d1} को ही दे दी थी।",
              "Haadse ki soochna {d1} ko hi de di thi.",
              "I reported the accident on {d1} itself."),
            V("सर्वेयर भी उसी हफ़्ते आकर देख गए थे।",
              "Surveyor bhi usi hafte aakar dekh gaye the.",
              "The surveyor also came and inspected it that same week."),
        ),
        L(
            V("{reg} पर न कोई पुराना दावा है, न कोई चालान।",
              "{reg} par na koi puraana daava hai, na koi chaalaan.",
              "There is no old claim on {reg}, and no challan."),
            V("न मैंने बिल बढ़ाकर भेजा, न कोई पुर्ज़ा अलग से डलवाया।",
              "Na maine bill badhaakar bheja, na koi purza alag se dalvaaya.",
              "I did not inflate the bill, nor have any extra part fitted."),
        ),
        OPT(
            V("{shop} वाले भी कहते हैं कि बिल सही बना था।",
              "{shop} waale bhi kehte hain ki bill sahi bana tha.",
              "The people at {shop} also say the bill was correctly made."),
            V("हर पुर्ज़े की रसीद अलग से लगी हुई है।",
              "Har purze ki raseed alag se lagi hui hai.",
              "A receipt for every part is attached separately."),
        ),
        OPT(
            V("{weeks} हफ़्ते से इसी के लिए फ़ोन कर {g_raha} हूँ।",
              "{weeks} hafte se isi ke liye phone kar {g_raha} hoon.",
              "I have been ringing about this for {weeks} weeks."),
            V("हर बार कहा जाता है कि फ़ाइल देखी जा रही है।",
              "Har baar kaha jaata hai ki file dekhi ja rahi hai.",
              "Every time I am told the file is being looked at."),
        ),
        OPT(
            V("अगर कटौती जायज़ है, तो काग़ज़ पर दिखा दीजिए।",
              "Agar katauti jaayaz hai, to kaagaz par dikha dijiye.",
              "If the deduction is legitimate, show it on paper."),
            V("दिख जाए तो मैं कुछ नहीं कहूँगा।",
              "Dikh jaaye to main kuch nahin kahoonga.",
              "If it is shown, I will say nothing more."),
        ),
        L(
            V("अगर {days} दिन में बाक़ी नहीं मिला, तो मैं लोकपाल जा {g_jaunga}।",
              "Agar {days} din mein baaki nahin mila, to main lokpaal ja {g_jaunga}.",
              "If the rest does not come within {days} days, I will go to the ombudsman."),
            V("अगर {claim} के हिसाब से बन जाए, तो बात यहीं ख़त्म।",
              "Agar {claim} ke hisaab se ban jaaye, to baat yahin khatm.",
              "If it is worked out against {claim}, the matter ends here."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर क्या हिसाब बना।",
              "Kripya {phone} par bata dijiye ki {policy} par kya hisaab bana.",
              "Please tell me on {phone} what account has been worked out on {policy}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


def b_rider(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 7, 35)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), city=S.pick(rng, E.CITY),
        relation=S.pick(rng, E.RELATION_F), hospital=S.pick(rng, E.HOSPITAL),
        cover=S.lakh_amount(rng, 3, 15)[0],
        extra=rupees(rng.choice([2000, 3500, 5500, 8000])),
        policy=S.alpha_code(rng, 2, 9, [2, 4, 5], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        age=small(rng.randrange(55, 76)),
        days=small(rng.choice([7, 10, 15])), **g)


sc_rider = Scenario(
    "policy_rider", "Adding an elderly parent to a family health policy",
    ["organisations", "amounts", "numbers", "digits", "negation", "condition"],
    b_rider,
    [
        L(
            V("{greet}, {name} {g_bol}, पॉलिसी में एक नाम जुड़वाना है।",
              "{greet}, {name} {g_bol}, policy mein ek naam judvaana hai.",
              "{greet}, this is {name}; I want a name added to a policy."),
            V("{greet}, मैं {name} {g_bol} {city} से, पॉलिसी {policy} है।",
              "{greet}, main {name} {g_bol} {city} se, policy {policy} hai.",
              "{greet}, this is {name} from {city}; the policy is {policy}."),
            V("मेरी {relation} की उम्र {age} साल है, उन्हें जोड़ना है।",
              "Meri {relation} ki umar {age} saal hai, unhen jodna hai.",
              "My {relation} is {age} years old, and I want her added."),
            V("{name} {g_bol}, {d1} को नवीनीकरण है, तभी जुड़वाना है।",
              "{name} {g_bol}, {d1} ko naveeneekaran hai, tabhi judvaana hai.",
              "This is {name}; renewal is on {d1}, and I want it done then."),
        ),
        L(
            V("पॉलिसी संख्या {policy} है और कवर {cover} का है।",
              "Policy sankhya {policy} hai aur cover {cover} ka hai.",
              "The policy number is {policy} and the cover is {cover}."),
            V("उनके जुड़ने पर {extra} और लगेगा, ऐसा सुना है।",
              "Unke judne par {extra} aur lagega, aisa suna hai.",
              "I hear {extra} more will be charged when she is added."),
        ),
        L(
            V("{relation} को शुगर है, और कोई बीमारी नहीं है।",
              "{relation} ko sugar hai, aur koi beemaari nahin hai.",
              "My {relation} has diabetes, and no other illness."),
            V("दवा चलती है, पर कभी भर्ती नहीं होना पड़ा।",
              "Dawa chalti hai, par kabhi bharti nahin hona pada.",
              "She takes medicine, but has never had to be admitted."),
        ),
        OPT(
            V("{hospital} में हर छह महीने जाँच करवाते हैं।",
              "{hospital} mein har chhah mahine jaanch karvaate hain.",
              "We get tests done at {hospital} every six months."),
            V("सारी रिपोर्ट मेरे पास हैं, भेज {g_sakta}।",
              "Saari report mere paas hain, bhej {g_sakta}.",
              "I have all the reports and can send them."),
        ),
        L(
            V("{policy} पर कभी कोई दावा नहीं किया, न कोई किस्त छूटी।",
              "{policy} par kabhi koi daava nahin kiya, na koi kist chhooti.",
              "No claim has ever been made on {policy}, and no instalment missed."),
            V("न कोई जानकारी छिपाई, न कुछ ग़लत भरा।",
              "Na koi jaankaari chhupaai, na kuch galat bhara.",
              "No information was concealed, and nothing filled wrongly."),
        ),
        OPT(
            V("अगर इंतज़ार काल लगेगा, तो वह भी बता दीजिए।",
              "Agar intazaar kaal lagega, to wah bhi bata dijiye.",
              "If a waiting period will apply, do tell me that as well."),
            V("पहले से चली बीमारी पर क्या नियम है, यह जानना है।",
              "Pehle se chali beemaari par kya niyam hai, yah jaanna hai.",
              "I want to know what the rule is on a pre-existing illness."),
        ),
        OPT(
            V("{extra} देने में कोई आपत्ति नहीं है।",
              "{extra} dene mein koi aapatti nahin hai.",
              "I have no objection to paying {extra}."),
            V("बस काग़ज़ पर साफ़ लिख दीजिए कि क्या-क्या शामिल है।",
              "Bas kaagaz par saaf likh dijiye ki kya-kya shaamil hai.",
              "Just write clearly on paper what is covered."),
        ),
        OPT(
            V("अगर जाँच करवानी हो, तो {d2} को करवा {g_sakta}।",
              "Agar jaanch karvaani ho, to {d2} ko karva {g_sakta}.",
              "If a medical is needed, I can have it done on {d2}."),
            V("{city} में आपका केंद्र कहाँ है, वह भी बता दीजिए।",
              "{city} mein aapka kendra kahaan hai, wah bhi bata dijiye.",
              "Do tell me where your centre in {city} is too."),
        ),
        L(
            V("अगर {days} दिन में काग़ज़ तैयार न हुआ, तो {d1} निकल जाएगी।",
              "Agar {days} din mein kaagaz taiyaar na hua, to {d1} nikal jaayegi.",
              "If the papers are not ready within {days} days, {d1} will go past."),
            V("अगर {extra} में जुड़ जाएँ, तो मैं उसी दिन भर {g_dunga}।",
              "Agar {extra} mein jud jaayen, to main usi din bhar {g_dunga}.",
              "If she can be added for {extra}, I will pay that very day."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {policy} पर क्या लगेगा।",
              "Kripya {phone} par bata dijiye ki {policy} par kya lagega.",
              "Please tell me on {phone} what it will cost on {policy}."),
            V("हिसाब बन जाए तो {phone} पर भिजवा दीजिए।",
              "Hisaab ban jaaye to {phone} par bhijva dijiye.",
              "Once the figures are ready, send them to {phone}."),
        ),
    ])


def b_claimstatus(rng):
    name, g, _ = S.gendered(rng)
    st = S.code_style(rng)
    d1, d2 = S.two_dates(rng, 10, 50)
    return dict(
        name=name, insurer=S.pick(rng, E.INSURER), hospital=S.pick(rng, E.HOSPITAL),
        city=S.pick(rng, E.CITY), relation=S.pick(rng, E.RELATION_M),
        claim=S.lakh_amount(rng, 1, 6)[0],
        spent=rupees(rng.choice([45000, 72000, 110000])),
        ref=S.alpha_code(rng, 2, 8, [2, 4, 4], style=st),
        d1=d1, d2=d2, phone=S.phone(rng, st),
        months=small(rng.randrange(2, 10)),
        days=small(rng.choice([10, 15, 21])), **g)


sc_claimstatus = Scenario(
    "claim_status", "A reimbursement claim returned again and again for papers",
    ["organisations", "amounts", "digits", "numbers", "negation", "condition"],
    b_claimstatus,
    [
        L(
            V("{greet}, {name} {g_bol}, एक दावे की स्थिति पूछनी है।",
              "{greet}, {name} {g_bol}, ek daave ki sthiti poochhni hai.",
              "{greet}, this is {name}; I want to ask about a claim's status."),
            V("{greet}, मैं {name} {g_bol} {city} से, दावा {ref} है।",
              "{greet}, main {name} {g_bol} {city} se, daava {ref} hai.",
              "{greet}, this is {name} from {city}; the claim is {ref}."),
            V("{d1} को काग़ज़ भेजे थे, {months} महीने हो गए।",
              "{d1} ko kaagaz bheje the, {months} mahine ho gaye.",
              "I sent the papers on {d1}, and {months} months have passed."),
            V("{name} {g_bol}, हर बार कोई नया काग़ज़ माँगा जाता है।",
              "{name} {g_bol}, har baar koi naya kaagaz maanga jaata hai.",
              "This is {name}; every time some new paper is asked for."),
        ),
        L(
            V("दावा संख्या {ref} है और रक़म {claim} की है।",
              "Daava sankhya {ref} hai aur rakam {claim} ki hai.",
              "The claim number is {ref} and the amount is {claim}."),
            V("{hospital} में {spent} ख़र्च हुआ था, सब बिल भेजे था।",
              "{hospital} mein {spent} kharch hua tha, sab bill bheje the.",
              "{spent} was spent at {hospital}, and all the bills were sent."),
        ),
        L(
            V("मेरे {relation} का इलाज था, वे अब ठीक हैं।",
              "Mere {relation} ka ilaaj tha, we ab theek hain.",
              "It was my {relation}'s treatment, and he is well now."),
            V("तीन बार काग़ज़ दोबारा भेज {g_chuka} हूँ।",
              "Teen baar kaagaz dobaara bhej {g_chuka} hoon.",
              "I have sent the papers again three times."),
        ),
        OPT(
            V("हर बार एक ही काग़ज़ की कमी बताई जाती है।",
              "Har baar ek hi kaagaz ki kami bataai jaati hai.",
              "Every time the same one paper is said to be missing."),
            V("पर वह काग़ज़ मैं पहली बार में ही भेज {g_chuka} था।",
              "Par wah kaagaz main pehli baar mein hi bhej {g_chuka} tha.",
              "But I had sent that paper with the very first lot."),
        ),
        L(
            V("{ref} में कुछ भी ग़लत नहीं भरा, न कुछ छिपाया।",
              "{ref} mein kuch bhi galat nahin bhara, na kuch chhupaaya.",
              "Nothing was wrongly filled on {ref}, and nothing concealed."),
            V("सारे बिल मूल रूप में भेजे थे, नक़ल नहीं।",
              "Saare bill mool roop mein bheje the, nakal nahin.",
              "All the bills were sent in original, not as copies."),
        ),
        OPT(
            V("{spent} मैंने उधार लेकर चुकाया था।",
              "{spent} maine udhaar lekar chukaaya tha.",
              "I paid the {spent} by borrowing."),
            V("अब वह उधार भी लौटाना है, दबाव बढ़ रहा है।",
              "Ab wah udhaar bhi lautaana hai, dabaav badh raha hai.",
              "Now that loan has to be repaid, and the pressure is building."),
        ),
        OPT(
            V("{insurer} के दफ़्तर में भी जा {g_chuka} हूँ।",
              "{insurer} ke daftar mein bhi ja {g_chuka} hoon.",
              "I have been to the {insurer} office as well."),
            V("वहाँ से ऑनलाइन देखने को कह दिया जाता है।",
              "Wahaan se online dekhne ko kah diya jaata hai.",
              "There I am told to look online."),
        ),
        OPT(
            V("अगर कोई काग़ज़ सच में कम है, तो सूची भेज दीजिए।",
              "Agar koi kaagaz sach mein kam hai, to soochi bhej dijiye.",
              "If any paper really is missing, send me a list."),
            V("एक बार में सब बता दीजिए, मैं एक साथ भेज {g_dunga}।",
              "Ek baar mein sab bata dijiye, main ek saath bhej {g_dunga}.",
              "Tell me everything at once and I will send it together."),
        ),
        L(
            V("अगर {days} दिन में फ़ैसला नहीं हुआ, तो मैं शिकायत कर {g_dunga}।",
              "Agar {days} din mein faisla nahin hua, to main shikaayat kar {g_dunga}.",
              "If no decision comes within {days} days, I will complain."),
            V("अगर {claim} मंज़ूर हो जाए, तो {d2} तक उधार चुका {g_dunga}।",
              "Agar {claim} manzoor ho jaaye, to {d2} tak udhaar chuka {g_dunga}.",
              "If {claim} is approved, I will repay the loan by {d2}."),
        ),
        L(
            V("कृपया {phone} पर बता दीजिए कि {ref} पर क्या कमी है।",
              "Kripya {phone} par bata dijiye ki {ref} par kya kami hai.",
              "Please tell me on {phone} what is lacking on {ref}."),
            V("फ़ैसला होते ही {phone} पर ख़बर कर दीजिए।",
              "Faisla hote hi {phone} par khabar kar dijiye.",
              "As soon as a decision is made, let me know on {phone}."),
        ),
    ])


SCENARIOS = [sc_agent, sc_twowheeler, sc_rider, sc_claimstatus]
