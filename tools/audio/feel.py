"""How every line of the game is meant: one letter per line. The settings behind the letters were searched with tune.py against the ear (ear.py)."""
_A = dict(sty=1.4, st=4.0, rng=1.12, acc=2.3, acc_len=1.3, acc_n=.21, decl=2.1, loud=.25, press=.9, rough=.27, pit=1.02, rate=1.08, trem=.12, jit=.2)
M = dict(
 A=(dict(_A, fin=-4.5), dict(_A, fin=-2.6, press=.95, rough=.24)),                                                                                                       # furious
 X=(dict(_A, st=4.5, acc=2.8, acc_n=.26, rng=1.0, fin=-4, rough=.2, rate=1.1), dict(_A, st=4.5, acc=2.8, acc_n=.26, rng=1.05, fin=-3, rough=.18, rate=1.1)),               # an order, shouted
 P=(dict(sty=1.4, st=7, rng=1.5, acc=2.6, acc_len=1.3, acc_n=.2, trem=.65, hz=8, press=.75, rough=.16, air=.12, rate=1.22, shake=.15, fin=1.5, loud=.2, jit=.2),) * 2,       # panic
 F=(dict(sty=1.3, st=5.5, rng=1.42, acc=1.8, acc_len=1.1, trem=.74, hz=8.8, press=.42, air=.22, rate=1.2, shake=.2, fin=2, jit=.1),) * 2,                                   # afraid
 B=(dict(sty=1.35, st=4, rng=1.45, acc=1.8, acc_len=1.3, trem=.8, hz=7.4, air=.3, press=.25, rate=1.05, shake=.22, fin=1.2, jit=.15, decl=.6),) * 2,                         # begging
 H=(dict(sty=1.1, st=2.8, rng=2.0, acc=.9, acc_len=1.18, rate=1.15, press=.2, fin=1.2, trem=.2, decl=-.5, pit=1.02, loud=-.15, air=.12, jit=.1), dict(sty=1.5, st=2.8, rng=1.9, acc=1.45, acc_len=1.2, rate=1.13, press=.2, fin=1.2, air=.12, jit=.15, decl=1.0, acc_n=.06, loud=-.2)),   # delighted
 G=(dict(sty=1.05, st=-2, rng=.68, rate=.88, air=.3, trem=.32, loud=-.25, acc_len=1.25, fin=-2, hz=5.5), dict(sty=1.2, st=-2, rng=.62, rate=.85, air=.26, trem=.36, loud=-.25, acc_len=1.28, fin=-2, decl=.8)),      # grief
 K=(dict(sty=1.1, st=-.5, rng=.8, rate=.8, air=.5, trem=.55, hz=6.8, loud=-.3, rough=.22, fin=-3, gap=1.5, shake=.25, acc_len=1.2, jit=.3),) * 2,                            # hurt badly, no strength left
 O=(dict(sty=1.33, st=4.9, rng=1.55, acc=1.8, acc_len=1.4, trem=.34, rough=.34, press=.7, air=.18, shake=.15, fin=-3, rate=1.1, decl=-.3, hz=7.2), dict(sty=1.3, st=5, rng=1.55, acc=2.8, acc_len=1.4, trem=.46, rough=.32, press=.7, air=.2, shake=.15, fin=-3, rate=1.0, decl=-.8, hz=7.3)),   # pain
 U=(dict(sty=1.35, st=3.4, rng=1.5, acc=2.2, acc_len=1.16, acc_n=.14, press=.62, rough=.1, rate=1.2, decl=.5, jit=.15, loud=.12),) * 2,                                       # urgent
 S=(dict(sty=1.35, st=1.6, rng=1.45, acc=2.0, acc_len=1.18, acc_n=.08, press=.42, rough=.1, decl=1.3, fin=-2.4, rate=1.07, loud=.05, jit=.1),) * 2,                           # annoyed, sharp
 C=(dict(sty=1.2, st=-1.6, rng=.9, acc=.7, acc_len=1.12, decl=.8, fin=-2.2, air=.18, press=.15, rough=.14, rate=.9, gap=1.3),) * 2,                                          # quiet threat
 V=(dict(sty=1.3, st=-.8, rng=1.35, acc=1.0, acc_len=1.16, rate=.9, gap=1.25, decl=.6, fin=-1.6, air=.08),) * 2,                                                             # smooth and dangerous
 M=(dict(sty=1.1, st=-1.0, rng=.95, acc=.4, air=.55, loud=-.3, rate=1.0, fin=-1.0, gap=1.1),) * 2,                                                                          # under the breath
 T=(dict(sty=1.35, st=1.0, rng=1.75, acc=1.6, acc_len=1.22, fin=-.8, rate=1.02, press=.12, jit=.12),) * 2,                                                                   # teasing
 D=(dict(sty=1.2, st=-.7, rng=1.25, acc=.8, acc_len=1.1, decl=.7, fin=-1.8, gap=1.2, rate=.99),) * 2,                                                                        # deadpan
 W=(dict(sty=1.25, st=.6, rng=1.5, acc=.9, acc_len=1.12, air=.08, rate=.99, fin=.2, loud=-.08),) * 2,                                                                        # warm
 E=(dict(sty=1.25, st=-.2, rng=1.3, acc=1.2, acc_len=1.14, acc_n=.05, decl=.5, fin=-1.2, rate=.98, press=.1),) * 2,                                                          # serious
 N=(dict(sty=1.25, st=.3, rng=1.42, acc=.9, acc_len=1.08, rate=1.04, jit=.1),) * 2,                                                                                          # lively talk
)
LOUD = set('AXPOU'); QUIET = set('MKCG')
STORY = dict(abena_hit='AS', tully_hit='AU', nadia_hit='A', m1_intro='DDSEGEESEWT', m1_drive='WDT', m1_food='TWW', m1_back='FUU', m1_fight='TACT', m1_end='DEEG', m2_intro='HDHDT', m2_see='W', m2_hooked='HD', m2_chase='USU', m2_lost='H', m2_end='EENECSC', m3_intro='SDESEEGGC', m3_drive='E', m3_in='M', m3_p1='M', m3_p2='M', m3_p3='M', m3_alarm='A', m3_out='U', m3_end='HET',
 m4_call='V', m4_intro='VCVV', m4_a='CV', m4_b='AV', m4_out='C', m4_tail='NET', m4_near='U', m4_far='U', m4_stop='M', m4_take='ENG', m4_end='GSEWWT', m5_intro='HDHDDT', m5_start='T', m5_mid='U', m5_last='U', m5_win='SHNE', m6_intro='EUWE', m6_w1='E', m6_w2='E', m6_w3='G', m6_crow='A', m6_end='HEE',
 m7_intro='DDEEEENC', m7_go='S', m7_in='M', m7_top='NAT', m7_police='U', m7_end='GEE', m8_call='FP', m8_race='P', m8_in='PP', m8_out='U', m8_after='GAEGCC', m8_docks='D', m8_one='C', m8_half='C', m8_all='C', m8_end='CCC', m9_intro='DDDUCW', m9_gate='A', m9_deck='U', m9_crow='C', m9_crowx='K', m9_pell='VCVAC', m9_a='CD', m9_b='DVC', m9_boom='HDD', m9_enda='WHH', m9_endb='HD', m9_last='WT',
 call_m2='H', call_m3='E', call_m5='T', call_m6='E', call_m7='M', call_m9='E', job_taxi='H', job_tow='NNT', job_done='HHH', job_parcel='T', job_race='U', job_fail='DT', float_1='W', float_n='WWH', float_all='W', owned='W', broke='D', wake='KD', lead_ok='NNU', lead_hurt='OO', lead_steal='NTN', lead_kill='CC', lead_cops='SU',
 abena_talk='TGTW', tully_talk='HTD', sib_talk='WDW', nadia_talk='TE', intro='WDW', race_ready='H', taxi_quit='T', deliver='TT', haran_help='C', shake='CT')
KIND = dict(civ=dict(bump='S', nearmiss='A', scream='P', help='P', pain='O', angry='A', die='K', carjack='A', hello='W', hello_night='W', hello_rain='D', where='W', gossip='N', insult='S', insult_fight='A', praise='H', rob='F', rob_no='A', bye='W', busy='S', witness='F', horn='A', gunseen='F', crash='A', idle='N', taxi_in='N', taxi_fast='P', taxi_hit='A', taxi_ok='H', taxi_bad='S', thanks='H', beg='B', moan='K', robbed='P', shot='O', heir='E', again='A', again_f='F', body='P'),
 cop=dict(freeze='X', chase='X', shoot='X', arrest='X', lost='U', road='A', pain='O', die='K', hello='E', bump='S', angry='A', beg='B', moan='K', shot='O'), gang=dict(taunt='C', angry='A', shoot='X', pain='O', die='K', bump='C', hello='C', lost='U', beg='B', moan='K', shot='O'),
 ally=dict(ok='N', wait='N', angry='U', pain='O', die='K', car='T', hello='W', shot='O'), shop=dict(food='W', clothes='W', weapons='D', paint='N', pawn='T', bank='W', dealer='T', clinic='D', garage='T', market='N', bye='W', broke='D'), hero=dict(fight='S', kill='C', jack='X', hurt='O'))
# single lines that are meant differently from the rest of their kind (part of the text: letter)
LINE = [("Just don't hurt me", 'F'), ("Is everybody alright", 'F'), ("Did you see that?", 'F'), ("going to cost them", 'S'), ("Sorry. Bad day", 'N'), ("I need this more than", 'S'), ("Don't be a hero", 'C'), ("Come back here with that", 'A'), ("Yeah, yeah, I heard", 'S'), ("Alright, alright! I'm moving", 'S'), ("Get up. Go on", 'C'), ("Stay down.", 'C'), ("Damn it!", 'A'), ("pissed off", 'C'), ("You'll pay for that", 'A'), ("Over my dead body", 'A'), ("Not today, sunshine", 'S'), ("You want my wallet", 'S'), ("The Tallymen collect. Always", 'C'), ("Look who's lost", 'T'), ("You're fucking with the wrong", 'A'), ("I'm calling this in", 'U'), ("I used to box", 'S'), ("You picked the wrong day", 'S')]
RADIO = dict(moss='H', barge='W', bea='W', ilva='M', ad1='H', ad2='H', ad3='H', ad4='T', ad5='V', nadia='W')
RKIND = dict(news_in='N', wx_rain='D', wx_fog='E', wx_clear='W', after='E', news='N', undertow_id='W', undertow_chat='D', slip_chat='D')
def street(g, k, i, t):
    for a, m in LINE:
        if a in t: return m
    return KIND[g][k]
def story(k, i): return STORY[k][i]
def radio(k, v): return RKIND.get(k, RADIO.get(v, 'N'))
# what the ear should hear in the line
WANT = dict(A=dict(angry=1, disgust=.4, neutral=-1, happy=-.6), X=dict(angry=1, neutral=-1, happy=-.5, sad=-.3), P=dict(fear=1, surprise=.7, sad=.4, angry=.1, neutral=-1, happy=-.5), F=dict(fear=1, surprise=.6, sad=.6, neutral=-1, angry=-.3, happy=-.4), B=dict(sad=1, fear=1, surprise=.3, neutral=-1, angry=-.3, happy=-.5),
 H=dict(happy=1, surprise=.35, neutral=-.7, angry=-.5, sad=-.5), G=dict(sad=1, fear=.4, neutral=-.4, angry=-.5, happy=-.8), K=dict(sad=1, fear=.6, neutral=-.5, angry=-.3, happy=-.8), O=dict(fear=1, sad=.6, surprise=.5, angry=.4, neutral=-1, happy=-.8), U=dict(angry=.4, surprise=.6, fear=.5, neutral=-.8, sad=-.4, happy=0), S=dict(angry=1, disgust=.8, neutral=-.5, happy=-.3, sad=-.3),
 C=dict(angry=.6, disgust=.6, neutral=.2, happy=-1, surprise=-.5), V=dict(neutral=.2, happy=.2, disgust=.3, sad=-.5, fear=-.5), M=dict(neutral=.3, sad=.1, fear=.3, happy=-.5, angry=-.5), T=dict(happy=.8, disgust=.4, neutral=-.3, sad=-.6), D=dict(neutral=.2, disgust=.4, happy=-.1, fear=-.4), W=dict(happy=.8, neutral=0, sad=-.5, angry=-.6, fear=-.4), E=dict(neutral=.2, sad=.2, angry=.1, happy=-.3), N=dict(happy=.4, surprise=.3, neutral=-.2, sad=-.5))
